"""The AI assurance page's evidence: run receipt (tokens, calls, time, cost with the working), recoveries, and the
integration map with planned systems."""
from crop_pilot import config
from crop_pilot.core import demo_evidence
from crop_pilot.database.db import connect


def _seed_run(conn, run_id="run-test1", hid="HH-DS-003"):
    conn.execute("INSERT INTO pending_advisories (run_id, household_id, verdict, status, evidence_json, sources_json, "
                 "created_at) VALUES (?,?,?,?,?,?,?)",
                 (run_id, hid, "HOLD", "PENDING_REVIEW", "{}", '["forecast"]', "2026-11-16T23:26:20+00:00"))
    rows = [("2026-11-16T23:26:20.000+00:00", "ollama", "chat:data_gatherer", 1700, 60000),
            ("2026-11-16T23:27:30.000+00:00", "crop-pilot", "get_weather_pattern", 200, 5),
            ("2026-11-16T23:28:40.000+00:00", "filesystem", "read_text_file", 300, 3),
            ("2026-11-16T23:32:00.000+00:00", "ollama", "chat:composer", 2300, 90000)]
    for ts, server, tool, tok, ms in rows:
        conn.execute("INSERT INTO tool_calls (run_id, call_hash, ts, server, tool, actor, inputs_json, output_json, "
                     "status, token_estimate, latency_ms) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     (run_id, f"h{ts}", ts, server, tool, "agent", "{}", "{}", "ok", tok, ms))


def test_receipt_counts_tokens_calls_time_and_cost(temp_db, monkeypatch):
    monkeypatch.setattr(config, "SERVER_USD_PER_HOUR", 0.36)
    with connect() as conn:
        _seed_run(conn)
    r = demo_evidence.receipt()
    assert r["run_id"] == "run-test1" and r["verdict"] == "HOLD"
    assert r["tokens"] == 4000 and r["model_calls"] == 2 and r["tool_calls"] == 2
    assert r["seconds"] == 340.0                                   # first to last logged step
    assert abs(r["total_usd"] - 340 * 0.36 / 3600) < 1e-9          # no SMS yet: server time only
    assert [x["item"] for x in r["lines"]][:2] == ["AI model fees", "Server time"]
    assert r["lines"][0]["usd"] == 0.0
    assert "pilot volume" in r["pilot_note"]
    assert demo_evidence.recent_runs()[0]["run_id"] == "run-test1"


def test_receipt_none_without_runs(temp_db):
    assert demo_evidence.receipt() is None
    assert demo_evidence.recoveries() == []


def test_integration_map_adds_planned(monkeypatch):
    from crop_pilot import integrations_check
    monkeypatch.setattr(integrations_check, "run", lambda: [{"name": "M-Pesa Daraja", "purpose": "pay",
                                                            "state": "SANDBOX", "detail": "ok", "ms": 1}])
    out = demo_evidence.integration_map(refresh=True)
    states = [s["state"] for s in out["systems"]]
    assert states[0] == "SANDBOX" and states.count("PLANNED") == 3
