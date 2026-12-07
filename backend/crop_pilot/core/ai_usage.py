"""How much AI each piece of work used, counted from the audit log (tool_calls, server='ollama').

One place for every screen that shows AI output: advice drafts, Kiswahili translation, photo checks and voice-call
scripts. Tokens are the model's own count (Ollama's prompt_eval_count + eval_count). A call the model never answered
(server down, timeout) counts as FAILED with 0 tokens, never as an AI call with a guessed count.
"""
from __future__ import annotations

import json
from collections import defaultdict

from crop_pilot import config
from crop_pilot.database.db import connect

AI_SERVER = "ollama"
# A photo check asks the vision model one description + its fixed questions (fieldscan.service; a test keeps it equal).
PHOTO_CHECK_CALLS = 6
FEATURES = ["Advice agent", "Kiswahili translation", "Photo check", "Voice call script"]


def feature(tool: str) -> str:
    if tool.startswith("vision:"):
        return "Photo check"
    if tool.endswith(":voice_draft"):
        return "Voice call script"
    if tool == "chat:translate_sw":
        return "Kiswahili translation"
    return "Advice agent"


def model_of(tool: str) -> str:
    return tool.split(":", 1)[1] if tool.startswith("vision:") else config.OLLAMA_MODEL


def _answered(r) -> bool:
    """The model replied. Older logs gave an unanswered call a guessed token count with 0 ms: not an answer."""
    return bool(r["token_estimate"]) and not (r["status"] != "ok" and not r["latency_ms"])


def _unknown(r) -> bool:
    """Voice-script entries logged before the model's own count was kept carry only a guess: leave them out."""
    return r["tool"].endswith(":voice_draft") and '"model_tokens"' not in (r["output_json"] or "")


def _calls_in(r) -> int:
    """A photo check is logged once but asks the vision model several questions; the log says how many."""
    if r["tool"].startswith("vision:"):
        try:
            n = json.loads(r["output_json"] or "{}").get("model_calls")
        except (ValueError, TypeError, AttributeError):
            n = None
        if n:
            return int(n)
        return PHOTO_CHECK_CALLS        # logged before the count was stored
    return 1


def _empty() -> dict:
    return {"tokens": 0, "calls": 0, "failed": 0, "model_seconds": 0.0, "models": [], "features": []}


def summarise(rows) -> dict:
    out, models, feats = _empty(), set(), []
    for r in rows:
        if _unknown(r):
            continue
        if _answered(r):
            out["tokens"] += int(r["token_estimate"] or 0)
            out["calls"] += _calls_in(r)
            out["model_seconds"] += (r["latency_ms"] or 0) / 1000
            models.add(model_of(r["tool"]))
        if r["status"] != "ok":
            out["failed"] += 1
        f = feature(r["tool"])
        if f not in feats:
            feats.append(f)
    out["model_seconds"] = round(out["model_seconds"], 1)
    out["models"], out["features"] = sorted(models), feats
    return out


_COLS = "run_id, tool, status, token_estimate, latency_ms, output_json"


def for_runs(run_ids: list[str]) -> dict[str, dict]:
    """{run_id: usage} for each id (an id with no AI calls gets zeros)."""
    ids = [r for r in dict.fromkeys(run_ids) if r]
    if not ids:
        return {}
    grouped: dict[str, list] = defaultdict(list)
    with connect() as conn:
        for i in range(0, len(ids), 500):
            chunk = ids[i:i + 500]
            for r in conn.execute(f"SELECT {_COLS} FROM tool_calls WHERE server = ? AND run_id IN "
                                  f"({','.join('?' * len(chunk))}) ORDER BY id", (AI_SERVER, *chunk)):
                grouped[r["run_id"]].append(r)
    return {rid: summarise(grouped.get(rid, [])) for rid in ids}


def for_run(run_id: str) -> dict:
    return for_runs([run_id]).get(run_id, _empty())


def by_feature() -> list[dict]:
    """Every AI use on this server, by feature: calls, failures, tokens (total, average and max per piece of work)."""
    per: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    with connect() as conn:
        for r in conn.execute(f"SELECT {_COLS} FROM tool_calls WHERE server = ? ORDER BY id", (AI_SERVER,)):
            per[feature(r["tool"])][r["run_id"]].append(r)
    out = []
    for f in FEATURES + sorted(set(per) - set(FEATURES)):
        runs = [u for u in (summarise(rows) for rows in per.get(f, {}).values()) if u["calls"] or u["failed"]]
        used = [u for u in runs if u["calls"]]
        out.append({
            "feature": f, "runs": len(runs), "calls": sum(u["calls"] for u in runs),
            "failed": sum(u["failed"] for u in runs), "tokens": sum(u["tokens"] for u in runs),
            "avg_tokens": round(sum(u["tokens"] for u in used) / len(used)) if used else 0,
            "max_tokens": max((u["tokens"] for u in used), default=0),
            "model_seconds": round(sum(u["model_seconds"] for u in runs), 1),
            "models": sorted({m for u in runs for m in u["models"]}),
        })
    return out
