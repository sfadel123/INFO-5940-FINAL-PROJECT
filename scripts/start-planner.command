#!/bin/bash
# Keep the planner running in its own Terminal window for a local demo.
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project"
export TRAVEL_APP_PORT="${TRAVEL_APP_PORT:-8040}"
export TRAVEL_TAVILY_KEYLESS="${TRAVEL_TAVILY_KEYLESS:-0}"
if [[ -n "${TAVILY_API_KEY:-}" ]]; then
    export TRAVEL_TAVILY_KEYLESS=0
elif [[ "${TRAVEL_CACHED_ONLY:-0}" != 1 && "$TRAVEL_TAVILY_KEYLESS" != 1 ]]; then
    if [[ ! -t 0 ]]; then
        echo "Open this launcher in Terminal to enter your Tavily API key privately." >&2
        exit 1
    fi
    read -r -s -p "Tavily API key (hidden, this session only): " TAVILY_API_KEY
    echo
    if [[ -z "$TAVILY_API_KEY" ]]; then
        echo "No key entered. Search was not started." >&2
        exit 1
    fi
    export TAVILY_API_KEY
fi
if [[ "${TRAVEL_CACHED_ONLY:-0}" == 1 ]]; then
    echo "Search is limited to saved sources."
elif [[ -n "${TAVILY_API_KEY:-}" ]]; then
    echo "Tavily API key configured. Authentication is checked on search."
else
    echo "Keyless search explicitly enabled."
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
if [ -d "$project/.runtime/preview-deps/uvicorn" ] && [ -d "$project/.runtime/preview-src/travel_planner" ]; then
    export PYTHONPATH="$project/.runtime/preview-deps:$project/.runtime/preview-src"
    exec "$project/.venv/bin/python" -S "$@"
fi
exec "$project/.venv/bin/python" "$@" --app-dir "$project/src"
