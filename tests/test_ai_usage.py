"""AI token use is counted from the model's own numbers, everywhere TALO calls an AI; a call the AI never answered
is a failure with 0 tokens, never an 'AI call' with a guessed count."""
import json

from crop_pilot import config
from crop_pilot.core import ai_usage, telemetry
from crop_pilot.database.db import connect


def _row(run_id, tool, tokens, ms, status="ok", output=None):
    with connect() as conn:
        conn.execute("INSERT INTO tool_calls (run_id, call_hash, ts, server, tool, actor, inputs_json, output_json, "
                     "status, token_estimate, latency_ms) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                     (run_id, f"h{run_id}{tool}{tokens}{ms}", "2026-11-17T05:00:00+00:00", "ollama", tool, "agent",
                      "{}", json.dumps(output or {}), status, tokens, ms))


def test_unanswered_call_is_failed_with_zero_tokens(temp_db):
    telemetry.record("run-a", "ollama", "chat:advisory_compiler", {"big": "x" * 4000}, {"error": "refused"},
                     latency_ms=0, status="error")
    u = ai_usage.for_run("run-a")
    assert u["tokens"] == 0 and u["calls"] == 0 and u["failed"] == 1


def test_old_guessed_counts_are_ignored(temp_db):
    _row("run-b", "chat:data_gatherer", 1500, 40000)
    _row("run-b", "chat:advisory_compiler", 399, 0, status="error")   # logged before the fix: guessed, 0 ms
    u = ai_usage.for_run("run-b")
    assert u["tokens"] == 1500 and u["calls"] == 1 and u["failed"] == 1
    assert u["models"] == [config.OLLAMA_MODEL]


def test_photo_check_counts_every_vision_question_and_the_draft(temp_db):
    _row("scan-1", "vision:moondream", 5200, 30000, output={"model_calls": 6})
    _row("scan-1", f"chat:{config.OLLAMA_MODEL}:voice_draft", 800, 9000, output={"model_tokens": 800})
    _row("scan-1", f"chat:{config.OLLAMA_MODEL}:voice_draft", 31, 0.2)       # old entry: guessed count, left out
    u = ai_usage.for_run("scan-1")
    assert u["tokens"] == 6000 and u["calls"] == 7
    assert set(u["features"]) == {"Photo check", "Voice call script"}
    assert "moondream" in u["models"]


def test_by_feature_lists_every_ai_use(temp_db):
    _row("run-c", "chat:data_gatherer", 1000, 1000)
    _row("run-c", "chat:translate_sw", 300, 1000)
    _row("scan-2", "vision:moondream", 2000, 1000, output={"model_calls": 6})
    rows = {f["feature"]: f for f in ai_usage.by_feature()}
    assert set(ai_usage.FEATURES) <= set(rows)
    assert rows["Advice agent"]["tokens"] == 1000 and rows["Kiswahili translation"]["tokens"] == 300
    assert rows["Photo check"]["calls"] == 6 and rows["Voice call script"]["runs"] == 0


def test_voice_draft_logs_the_models_own_token_count(temp_db, monkeypatch):
    from crop_pilot.fieldscan import voice_draft
    monkeypatch.setattr(config, "DISABLE_LLM", False)

    def fake_ask(prompt):
        voice_draft._LAST.usage = {"tokens": 512, "latency_ms": 2000.0}
        return json.dumps({"extension_officer_draft": "Check the leaves for frass.",
                           "farmer_kiswahili_voice_script": "Habari, angalia majani ya mahindi yako leo asubuhi."})
    monkeypatch.setattr(voice_draft, "_ask", fake_ask)
    voice_draft.draft("holes in maize leaves", "maize", "Fall Armyworm", run_id="scan-9")
    u = ai_usage.for_run("scan-9")
    assert u["tokens"] == 512 and u["calls"] == 1 and u["features"] == ["Voice call script"]


def test_draft_endpoint_returns_its_ai_usage(temp_db, tmp_path, monkeypatch):
    """The pop-up after 'Draft advice' reads ai_usage from the /runs reply (here the AI is off: 0 tokens)."""
    from fastapi.testclient import TestClient
    from crop_pilot.api.main import app
    monkeypatch.setattr(config, "CHECKPOINT_DB_PATH", tmp_path / "ck.db")
    monkeypatch.setattr(config, "DISABLE_LLM", True)
    with TestClient(app) as c:
        res = c.post("/runs", json={"household_id": "HH-DS-003"}).json()
    u = res["ai_usage"]
    assert res["run_id"] and u["tokens"] == 0 and u["calls"] == 0


def test_photo_check_call_count_matches_the_photo_code():
    from crop_pilot.fieldscan import service
    assert ai_usage.PHOTO_CHECK_CALLS == 1 + len(service.SUBJECT_PROMPTS) + 2
