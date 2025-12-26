#!/usr/bin/env bash
set -euo pipefail
echo "[setup] Starting editorial suite setup"
ROOT_DIR="$(pwd)"
SUITE_DIR="genai-for-marketing-main/backend_apis"
pushd "$SUITE_DIR" >/dev/null

# Create venv
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -V

# Install requirements
pip install --upgrade pip
pip install -r requirements.txt || true
# ensure alembic present
pip install alembic || true

# Export environment
if [ -f "$ROOT_DIR/ARCHIVE_legacy/backend/.env" ]; then
  export GEMINI_API_KEY="$(grep -E '^GEMINI_API_KEY=' "$ROOT_DIR/ARCHIVE_legacy/backend/.env" | cut -d'=' -f2-)"
fi
export DB_URL="sqlite:///./editorial.db"
export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"

# Run migrations from repo root (alembic.ini lives at root)
popd >/dev/null
source genai-for-marketing-main/backend_apis/.venv/bin/activate
alembic upgrade head || true

# Start uvicorn for suite backend
pushd "$SUITE_DIR" >/dev/null
PORT=8010
( uvicorn app.main:app --port "$PORT" & echo $! > "$ROOT_DIR/tmp_rovodev_uvicorn.pid" )
# wait briefly for server
sleep 3

# Smoke tests
BASE="http://127.0.0.1:$PORT/editorial"
set +e
curl -s "$BASE/health" || true
# ingest a local file from repo root
curl -s -X POST "$BASE/ingest" -H 'Content-Type: application/json' \
  -d @- <<JSON
{ "file_path": "../../Razonamiento para crear blogs (1).txt" }
JSON
curl -s "$BASE/search?query=metodologia&top_k=5" || true
# basic strategy/research if GEMINI key exists
if [ -n "${GEMINI_API_KEY:-}" ]; then
  curl -s -X POST "$BASE/generate/strategy" -H 'Content-Type: application/json' \
    -d '{"topic":"Protección fiscal","cohort":"Médicos y Cirujanos"}' || true
  curl -s -X POST "$BASE/generate/research" -H 'Content-Type: application/json' \
    -d '{"strategy":"{\"panic_phrase\":\"Me van a demandar y perderé todo.\",\"universal_problem\":\"La incertidumbre financiera y legal paraliza.\"}"}' || true
fi
# validate citations sample
curl -s -X POST "$BASE/validate-citations" -H 'Content-Type: application/json' \
  -d '{"draft":"Texto de prueba.","citations":[]}' || true
set -e

popd >/dev/null

echo "[setup] Done"
