"""The agent's language model: a LOCAL Ollama server (default) or Claude through Anthropic's API.

Pick with CROP_PILOT_LLM_PROVIDER=ollama|anthropic. Both return the same Ollama-shaped reply, so the agent loop,
the guards and the telemetry do not change. With Ollama no tokens leave the machine; with Claude the scrubbed
evidence view the agent sees is sent to Anthropic (no names or phone numbers are in it).
"""
from __future__ import annotations

import json
import time
import uuid

import httpx

from crop_pilot import config


class LLMUnavailable(RuntimeError):
    pass


def model_name() -> str:
    return config.ANTHROPIC_MODEL if config.LLM_PROVIDER == "anthropic" else config.OLLAMA_MODEL


async def is_available() -> bool:
    if config.DISABLE_LLM:
        return False
    if config.LLM_PROVIDER == "anthropic":
        return _anthropic_client() is not None
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            r = await client.get(f"{config.OLLAMA_HOST}/api/tags")
            names = {m.get("name") for m in r.json().get("models", [])}
            return r.status_code == 200 and config.OLLAMA_MODEL in names
    except (httpx.HTTPError, ValueError):
        return False


async def chat(messages: list[dict], tools: list[dict] | None = None, json_mode: bool = False,
               temperature: float = 0.3) -> dict:
    """Return {"message": {...}, "tokens": int, "latency_ms": float}."""
    if config.DISABLE_LLM:
        raise LLMUnavailable("LLM disabled by CROP_PILOT_DISABLE_LLM")
    if config.LLM_PROVIDER == "anthropic":
        return await _anthropic_chat(messages, tools, json_mode)
    payload: dict = {"model": config.OLLAMA_MODEL, "messages": _ollama_messages(messages), "stream": False,
                     "keep_alive": config.LLM_KEEP_ALIVE,
                     "options": {"temperature": temperature, "num_ctx": config.LLM_NUM_CTX}}
    if tools:
        payload["tools"] = tools
    if json_mode:
        payload["format"] = "json"
    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=config.LLM_TIMEOUT_S) as client:
            r = await client.post(f"{config.OLLAMA_HOST}/api/chat", json=payload)
            r.raise_for_status()
            data = r.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise LLMUnavailable(f"{type(exc).__name__}: {exc}") from exc
    return {
        "message": data.get("message", {}),
        "tokens": int(data.get("prompt_eval_count", 0)) + int(data.get("eval_count", 0)),
        "latency_ms": (time.perf_counter() - started) * 1000,
    }


def _ollama_messages(messages: list[dict]) -> list[dict]:
    """Drop the Claude-only fields (raw reply blocks, tool call ids) before they reach Ollama."""
    out = []
    for m in messages:
        m = {k: v for k, v in m.items() if k != "raw"}
        if m.get("tool_calls"):
            m["tool_calls"] = [{"function": c.get("function", {})} for c in m["tool_calls"]]
        out.append(m)
    return out


# --- Claude ---------------------------------------------------------------------------------------------------------
_client = None


def _anthropic_client():
    """One shared client. Credentials: ANTHROPIC_API_KEY, or an `ant auth login` profile on this machine."""
    global _client
    if _client is None:
        try:
            import anthropic
            _client = anthropic.AsyncAnthropic(timeout=config.LLM_TIMEOUT_S, max_retries=2)
        except Exception:  # noqa: BLE001 - SDK missing or no credentials: the agent falls back to its fixed rules
            return None
    return _client


def _anthropic_messages(messages: list[dict]) -> tuple[str, list[dict]]:
    """Ollama-shaped history -> (system prompt, Claude messages).

    A tool result in the Ollama shape carries only the tool's name, so results are matched to the assistant's
    tool calls in order; consecutive results go back together in one user message, as Claude expects."""
    system, out, pending = [], [], []
    for m in messages:
        role = m.get("role")
        if role == "system":
            system.append(m.get("content") or "")
        elif role == "assistant":
            if m.get("raw"):
                blocks = m["raw"]                      # Claude's own reply, unchanged (keeps its thinking blocks)
            else:
                blocks = [{"type": "text", "text": m["content"]}] if m.get("content") else []
                blocks += [{"type": "tool_use", "id": c.get("id") or f"toolu_{uuid.uuid4().hex[:24]}",
                            "name": c["function"]["name"], "input": _args(c["function"].get("arguments"))}
                           for c in m.get("tool_calls") or []]
            pending = [b["id"] for b in blocks if b.get("type") == "tool_use"]
            out.append({"role": "assistant", "content": blocks})
        elif role == "tool":
            block = {"type": "tool_result", "tool_use_id": pending.pop(0) if pending else "unknown",
                     "content": m.get("content") or ""}
            if out and out[-1]["role"] == "user" and isinstance(out[-1]["content"], list) \
                    and out[-1]["content"] and out[-1]["content"][0].get("type") == "tool_result":
                out[-1]["content"].append(block)
            else:
                out.append({"role": "user", "content": [block]})
        else:
            out.append({"role": "user", "content": m.get("content") or ""})
    return "\n\n".join(system), out


def _args(a) -> dict:
    if isinstance(a, str):
        try:
            return json.loads(a)
        except ValueError:
            return {}
    return a or {}


async def _anthropic_chat(messages: list[dict], tools: list[dict] | None, json_mode: bool) -> dict:
    import anthropic

    client = _anthropic_client()
    if client is None:
        raise LLMUnavailable("Claude is not set up: install the anthropic package and sign in or set ANTHROPIC_API_KEY")
    system, msgs = _anthropic_messages(messages)
    if json_mode:
        system += "\n\nReply with the JSON object only: no other text, no code fences."
    params: dict = {"model": config.ANTHROPIC_MODEL, "max_tokens": 4096, "messages": msgs,
                    "output_config": {"effort": config.ANTHROPIC_EFFORT}}
    if system:
        params["system"] = system
    if tools:
        params["tools"] = [{"name": t["function"]["name"], "description": t["function"].get("description", ""),
                            "input_schema": t["function"].get("parameters") or {"type": "object", "properties": {}}}
                           for t in tools]
    started = time.perf_counter()
    try:
        resp = await client.messages.create(**params)
    except anthropic.APIError as exc:
        raise LLMUnavailable(f"{type(exc).__name__}: {exc}") from exc
    if resp.stop_reason == "refusal":
        raise LLMUnavailable("Claude declined this request (refusal)")
    text = "".join(b.text for b in resp.content if b.type == "text")
    calls = [{"id": b.id, "function": {"name": b.name, "arguments": b.input}}
             for b in resp.content if b.type == "tool_use"]
    u = resp.usage
    tokens = (u.input_tokens + u.output_tokens + (u.cache_read_input_tokens or 0)
              + (u.cache_creation_input_tokens or 0))
    return {
        "message": {"role": "assistant", "content": text, "tool_calls": calls,
                    "raw": [b.model_dump(exclude_none=True) for b in resp.content]},
        "tokens": tokens,
        "latency_ms": (time.perf_counter() - started) * 1000,
        "usage": {"input": u.input_tokens, "output": u.output_tokens},
    }
