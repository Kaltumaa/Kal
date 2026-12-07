# Crop-Pilot — one command for a stranger:   make
SHELL := /bin/bash
PY_VERSION ?= 3.12
MODEL ?= qwen2.5:3b
VISION_MODEL ?= moondream
VENV := .venv
PY := $(VENV)/bin/python
export PYTHONPATH := $(CURDIR)/backend
# Secrets (DeepLeaf, Africa's Talking) live in .env, which git ignores. Copy .env.example to .env and fill it in.
-include .env
export ANTHROPIC_API_KEY CROP_PILOT_LLM_PROVIDER CROP_PILOT_ANTHROPIC_MODEL DEEPLEAF_API_KEY DEEPLEAF_BASE_URL DEEPLEAF_ID_SALT AT_USERNAME AT_API_KEY AT_VOICE_NUMBER VOICE_PUBLIC_URL VOICE_WEBHOOK_TOKEN AT_SAY_VOICE VOICE_SIM_DIGIT
# The demo plays the phone company itself: simulated calls ring, get answered and pressed automatically.
export VOICE_AUTO_SIMULATE ?= 1
export OLLAMA_MODEL := $(MODEL)
# The synthetic dataset is dated around this day; pin it so the demo behaves the same whenever it is run.
export CROP_PILOT_TODAY ?= 2026-10-15
UV := $(shell command -v uv 2>/dev/null || echo $(HOME)/Library/Python/3.9/bin/uv)
OLLAMA := $(shell command -v ollama 2>/dev/null || echo $(HOME)/.local/ollama/ollama)

.PHONY: all setup db model run stop backend frontend test evals evals-quick clean help voice voice-hooks check-integrations demo-live load-test

all: setup run                     ## install everything, then start backend + frontend

help:
	@grep -E '^[a-z-]+:.*##' Makefile | awk -F':.*## ' '{printf "  make %-12s %s\n", $$1, $$2}'

setup: $(VENV)/.installed db model ## venv + dependencies + database + local model

$(VENV)/.installed: backend/requirements.txt frontend/requirements.txt requirements.lock
	@command -v $(UV) >/dev/null 2>&1 || python3 -m pip install --user uv
	$(UV) venv --python $(PY_VERSION) $(VENV)
	$(UV) pip install --python $(VENV) -r requirements.lock
	@touch $@

db:                                ## (re)create data/database.db with the synthetic household set
	$(PY) -m crop_pilot.database.init_db --reset
	@rm -f data/checkpoints.db

model:                             ## pull the open-weights models (text + vision) into the LOCAL Ollama
	@if [ -x "$(OLLAMA)" ] || command -v ollama >/dev/null; then \
	  (curl -sf http://127.0.0.1:11434/api/tags >/dev/null || (nohup $(OLLAMA) serve >/tmp/ollama.log 2>&1 &) ); sleep 2; \
	  $(OLLAMA) pull $(MODEL) && $(OLLAMA) pull $(VISION_MODEL); \
	else echo "!! Ollama not found: install from https://ollama.com (the agent falls back to deterministic mode without it)"; fi

voice:                             ## optional: speech-to-text for farmer voice notes (local Whisper)
	$(UV) pip install --python $(PY) -r backend/requirements-voice.txt

voice-hooks:                       ## public Africa's Talking webhooks on :8001 (expose THIS with ngrok, not :8000)
	$(PY) -m uvicorn crop_pilot.api.voice_hooks:app --host 127.0.0.1 --port 8001

run: stop                          ## start API on :8000 and Control Desk on :8501 (Ctrl-C stops both)
	@for port in 8000 8501; do \
	  if lsof -nP -iTCP:$$port -sTCP:LISTEN >/dev/null 2>&1; then \
	    echo "!! Port $$port is used by another program:"; lsof -nP -iTCP:$$port -sTCP:LISTEN | tail -n +2; exit 1; fi; \
	done
	@curl -sf http://127.0.0.1:11434/api/tags >/dev/null || (nohup $(OLLAMA) serve >/tmp/ollama.log 2>&1 &) || true
	@echo ">> Control Desk: http://127.0.0.1:8501   API: http://127.0.0.1:8000/docs   (Ctrl-C to stop)"
	@trap 'kill 0' INT TERM; \
	$(PY) -m uvicorn crop_pilot.api.main:app --host 127.0.0.1 --port 8000 & \
	$(VENV)/bin/streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false; \
	wait

stop:                              ## stop any Crop-Pilot API / Control Desk already running
	@pkill -f "uvicorn crop_pilot.api.main" 2>/dev/null || true
	@pkill -f "streamlit run frontend/app.py" 2>/dev/null || true
	@sleep 1

backend:                           ## API only
	$(PY) -m uvicorn crop_pilot.api.main:app --host 127.0.0.1 --port 8000

frontend:                          ## Control Desk only (expects the API on :8000)
	$(VENV)/bin/streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false

test:                              ## unit + boundary tests
	$(PY) -m pytest -q tests

evals:                             ## 8 tasks x 5 runs on the local model -> evals/results/
	$(PY) evals/run_evals.py --runs 5

evals-quick:                       ## 8 tasks x 1 run, deterministic (no LLM)
	$(PY) evals/run_evals.py --runs 1 --no-llm

check-integrations:                ## one harmless real call to every outside system -> evals/results/
	$(PY) -m crop_pilot.integrations_check

demo-live:                         ## one complete outcome through the real systems (ARGS="--farmer-phone +2547...")
	$(PY) -m crop_pilot.demo_e2e $(ARGS)

load-test:                         ## rule engine at 1,000s of farms + API under concurrent officers -> evals/results/
	$(PY) evals/load_test.py $(ARGS)

clean:                             ## wipe local database, checkpoints and fallback queue
	rm -f data/database.db data/checkpoints.db data/manual_fallback.jsonl
