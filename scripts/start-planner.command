#!/bin/bash
# Keep the planner running in its own Terminal window for a local demo.
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project"
export TRAVEL_APP_PORT="${TRAVEL_APP_PORT:-8040}"
# Live launches require authentication unless a diagnostic mode is explicitly selected.
if [[ "${TRAVEL_CACHED_ONLY:-0}" != 1 && "${TRAVEL_TAVILY_KEYLESS:-0}" != 1 ]]; then
    if [[ ! -x "$project/.venv/bin/python" ]]; then
        python3.12 "$project/scripts/configure_tavily.py" --check
    else
        "$project/.venv/bin/python" "$project/scripts/configure_tavily.py" --check
    fi
fi
export TRAVEL_VOICE_DIR="${TRAVEL_VOICE_DIR:-$project/.runtime/voice}"
if [ -f "$project/.runtime/preview-directory" ]; then
    IFS= read -r preview < "$project/.runtime/preview-directory"
    if [ ! -f "$preview/.runtime/demo/sample-trips.sqlite3" ]; then
        echo "Saved preview database unavailable. Check .runtime/preview-directory."
        exit 1
    fi
    cd "$preview"
fi
echo "Leave this window open while using http://127.0.0.1:$TRAVEL_APP_PORT/"
set -- -m uvicorn travel_planner.main:create_demo --factory --host 127.0.0.1 --port "$TRAVEL_APP_PORT"
# Local development can use a prepared environment when cloud files are unavailable.
if [ -x "$project/.venv/bin/python" ]; then
    exec "$project/.venv/bin/python" "$@" --app-dir "$project/src"
fi
if [ -d "$project/.runtime/preview-deps/uvicorn" ]; then
    export PYTHONPATH="$project/src:$project/.runtime/preview-deps"
fi
exec python3.12 "$@" --app-dir "$project/src"
