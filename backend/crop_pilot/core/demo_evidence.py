"""Evidence for the judges' questions, shown on the AI assurance page.

* integration_map(): what is connected right now. Runs the same one-harmless-call-per-system check as
  `make check-integrations` (LIVE / SANDBOX / SIMULATED / FAILED), plus the systems that are only planned.
* receipt(run_id): the cost of one completed advisory, with the working shown: tokens, model and tool calls and
  time from tool_calls; SMS cost from Africa's Talking's own figure (sms_deliveries); server time priced at
  SERVER_USD_PER_HOUR. Assumptions are labelled as such.
* recoveries(): the latest failures the agent recovered from (recovery_log).
"""
from __future__ import annotations

import re
import threading
import time
from datetime import datetime

from crop_pilot import config
from crop_pilot.database.db import connect

PLANNED = [
    {"name": "USSD menu", "purpose": "Farmers on any phone, no SMS cost", "state": "PLANNED",
     "detail": "same command set as SMS; needs a shared short code from an aggregator"},
    {"name": "Airtel Money", "purpose": "Institution payments", "state": "PLANNED",
     "detail": "same pattern as M-Pesa (request + verified callback)"},
    {"name": "County farmer registry (KIAMIS)", "purpose": "Farmer lists", "state": "PLANNED",
     "detail": "import into one table plus one MCP read tool"},
]
_CACHE: dict = {"at": 0.0, "rows": None, "busy": False}
_LOCK = threading.Lock()
CACHE_S = 120


def _check_now() -> None:
    from crop_pilot import integrations_check
    rows = integrations_check.run()
    with _LOCK:
        _CACHE["rows"], _CACHE["at"], _CACHE["busy"] = rows, time.time(), False


def _check_in_background() -> None:
    """Start a re-check unless one is already running; failures leave the last result in place."""
    with _LOCK:
        if _CACHE.get("busy"):
            return
        _CACHE["busy"] = True

    def go():
        try:
            _check_now()
        except Exception:  # noqa: BLE001
            with _LOCK:
                _CACHE["busy"] = False
    threading.Thread(target=go, name="integration-check", daemon=True).start()


def warm() -> None:
    """Called at API start-up so the first visit to the AI assurance page does not wait for the checks."""
    _check_in_background()


def integration_map(refresh: bool = False) -> dict:
    """The page never waits for outside systems unless asked ('Check again') or nothing was ever checked:
    an older result is shown at once while a fresh check runs in the background."""
    with _LOCK:
        rows, at = _CACHE["rows"], _CACHE["at"]
    if refresh or rows is None:
        _check_now()
    elif time.time() - at > CACHE_S:
        _check_in_background()
    with _LOCK:
        rows, at = _CACHE["rows"], _CACHE["at"]
    return {"checked_at": datetime.fromtimestamp(at).astimezone().isoformat(timespec="seconds"),
            "systems": [dict(r) for r in rows] + PLANNED}


def _seconds(a: str | None, b: str | None) -> float:
    try:
        return max(0.0, (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds())
    except (TypeError, ValueError):
        return 0.0


def _kes(cost: str | None) -> float | None:
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)", cost or "")
    return float(m.group(1)) if m else None


def recent_runs(limit: int = 8) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT p.run_id, p.household_id, p.status, p.verdict, p.created_at FROM pending_advisories p "
            "WHERE EXISTS (SELECT 1 FROM tool_calls t WHERE t.run_id = p.run_id AND t.server = 'ollama' "
            "AND t.token_estimate > 0) "
            "ORDER BY p.id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


def receipt(run_id: str | None = None) -> dict | None:
    if not run_id:
        runs = recent_runs(1)
        if not runs:
            return None
        run_id = runs[0]["run_id"]
    with connect() as conn:
        t = conn.execute(
            "SELECT COUNT(*) AS steps, COALESCE(SUM(token_estimate), 0) AS logged_tokens, "
            "SUM(CASE WHEN server IN ('crop-pilot','filesystem') THEN 1 ELSE 0 END) AS tool_calls, "
            "MIN(ts) AS started, MAX(ts) AS ended "
            "FROM tool_calls WHERE run_id = ?", (run_id,)).fetchone()
        if not t or not t["steps"]:
            return None
        adv = conn.execute("SELECT * FROM pending_advisories WHERE run_id = ?", (run_id,)).fetchone()
        adv = dict(adv) if adv else {}
        sms_rows = []
        if adv.get("household_id"):
            try:
                sms_rows = [dict(r) for r in conn.execute(
                    "SELECT status, cost, created_at FROM sms_deliveries WHERE household_id = ? AND source = 'advice' "
                    "AND created_at >= ? ORDER BY id LIMIT 3", (adv["household_id"], t["started"]))]
            except Exception:  # noqa: BLE001 - table missing on a fresh database: no SMS yet
                sms_rows = []
        roles = sorted({r["tool"].split(":", 1)[-1] for r in conn.execute(
            "SELECT DISTINCT tool FROM tool_calls WHERE run_id = ? AND server = 'ollama' AND token_estimate > 0 "
            "AND NOT (status != 'ok' AND COALESCE(latency_ms, 0) = 0)",
            (run_id,))})
    from crop_pilot.core import ai_usage
    ai = ai_usage.for_run(run_id)
    models = ai["models"] or [config.OLLAMA_MODEL]
    secs = _seconds(t["started"], t["ended"])
    kes_usd = config.KES_PER_USD
    server_usd = secs * config.SERVER_USD_PER_HOUR / 3600
    sms_live = [_kes(r["cost"]) for r in sms_rows if _kes(r["cost"])]
    sms_kes = sum(sms_live) if sms_live else (config.SMS_KES_PER_ADVICE if sms_rows else 0.0)
    sms_usd = sms_kes / kes_usd
    total = server_usd + sms_usd
    pilot_server = config.SERVER_USD_PER_HOUR * 730 / max(config.PILOT_OUTCOMES_PER_MONTH, 1)
    pilot_total = pilot_server + config.SMS_KES_PER_ADVICE / kes_usd
    lines = [
        {"item": "AI model fees", "how": f"{config.OLLAMA_MODEL}, open weights on our own server: no per-token "
                                         f"bill ({len(roles)} agent roles: {', '.join(roles)})", "usd": 0.0},
        {"item": "Server time", "how": f"{secs:,.0f} s × ${config.SERVER_USD_PER_HOUR:.2f} an hour (server price, "
                                       "assumption)", "usd": server_usd},
        {"item": "SMS", "how": (f"{len(sms_rows)} sent · KES {sms_kes:.2f}, "
                                + ("Africa's Talking's own figure" if sms_live else "assumed rate"))
                               if sms_rows else "not sent yet (signs first)", "usd": sms_usd},
        {"item": "Weather, MCP tools", "how": "Open-Meteo and MCP servers: free", "usd": 0.0},
    ]
    return {
        "run_id": run_id, "household_id": adv.get("household_id"), "status": adv.get("status"),
        "verdict": adv.get("verdict"), "models": models,
        "tokens": ai["tokens"], "logged_tokens": int(t["logged_tokens"]),
        "model_calls": ai["calls"], "failed_model_calls": ai["failed"], "tool_calls": int(t["tool_calls"] or 0),
        "steps": int(t["steps"]), "seconds": round(secs, 1), "model_seconds": ai["model_seconds"],
        "lines": lines, "total_usd": total, "total_kes": total * kes_usd,
        "pilot_usd": pilot_total, "pilot_kes": pilot_total * kes_usd,
        "pilot_note": (f"At pilot volume ({config.PILOT_OUTCOMES_PER_MONTH:,} advisories a month) the server is "
                       f"mostly idle, so each advisory carries ${pilot_server:.3f} of it: about "
                       f"${pilot_total:.2f} (KES {pilot_total * kes_usd:.0f}) per advisory."),
    }


def recoveries(limit: int = 6) -> list[dict]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT run_id, ts, component, failure, recovery_action, degraded_source, attempts FROM recovery_log "
            "ORDER BY id DESC LIMIT ?", (limit,))]
