#!/usr/bin/env bash
set -e
echo "[run] Preparing venv and installing requirements"
SUITE_DIR="genai-for-marketing-main/backend_apis"
python3 -m venv "$SUITE_DIR/.venv" || true
source "$SUITE_DIR/.venv/bin/activate"
python -V
pip install --upgrade pip
pip install -r "$SUITE_DIR/requirements.txt"
pip install alembic

# Env vars
if [ -f "ARCHIVE_legacy/backend/.env" ]; then
  export GEMINI_API_KEY="$(grep -E '^GEMINI_API_KEY=' ARCHIVE_legacy/backend/.env | cut -d'=' -f2-)"
fi
export DB_URL="sqlite:///./editorial.db"
export PYTHONPATH="$(pwd):$PYTHONPATH"

echo "[run] Applying DB migrations"
alembic upgrade head || true

echo "[run] Starting uvicorn backend for suite"
cd "$SUITE_DIR"
PORT=8010
( uvicorn app.main:app --port "$PORT" & echo $! > "../../../../tmp_rovodev_uvicorn_suite.pid" )
sleep 5

BASE="http://127.0.0.1:$PORT/editorial"
echo "[run] Smoke: health"
curl -s "$BASE/health" || true

echo "[run] Smoke: ingest"
curl -s -X POST "$BASE/ingest" -H 'Content-Type: application/json' -d @- <<JSON
{ "file_path": "../../Razonamiento para crear blogs (1).txt" }
JSON

echo "[run] Smoke: search"
curl -s "$BASE/search?query=metodologia&top_k=5" || true

if [ -n "${GEMINI_API_KEY:-}" ]; then
  echo "[run] Smoke: strategy"
  curl -s -X POST "$BASE/generate/strategy" -H 'Content-Type: application/json' -d '{"topic":"Protección fiscal","cohort":"Médicos y Cirujanos"}' || true
  echo "[run] Smoke: research"
  curl -s -X POST "$BASE/generate/research" -H 'Content-Type: application/json' -d '{"strategy":"{\"panic_phrase\":\"Me van a demandar y perderé todo.\",\"universal_problem\":\"La incertidumbre financiera y legal paraliza.\"}"}' || true
fi

echo "[run] Smoke: validate-citations"
curl -s -X POST "$BASE/validate-citations" -H 'Content-Type: application/json' -d '{"draft":"Texto de prueba.","citations":[]}' || true

echo "[run] Completed smoke tests"
