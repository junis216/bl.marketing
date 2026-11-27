#!/usr/bin/env bash
# An Hạnh Ba Làng — Setup, 9-Gate QA Verification & Web Studio Launcher
# Run in Terminal (`bash setup_and_run.command`) or double-click in macOS Finder.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$SCRIPT_DIR"

PORT="${BL_STUDIO_PORT:-8765}"
HOST="${BL_STUDIO_HOST:-127.0.0.1}"

echo "================================================================================================"
echo "  AN HẠNH BA LÀNG — PACKAGING & PREPRESS FRAMEWORK SETUP & LAUNCHER"
echo "================================================================================================"

# 1. Verify Python >= 3.10
if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 not found. Please install Python 3.10+ first."
  exit 1
fi

PY_OK=$(python3 -c "import sys; print(int(sys.version_info >= (3, 10)))")
if [ "$PY_OK" != "1" ]; then
  echo "[ERROR] Python 3.10+ is required. Found: $(python3 --version)"
  exit 1
fi
echo "[1/4] Python verified: $(python3 --version)"

# 2. Optional editable SDK install (zero external dependencies)
if command -v pip3 >/dev/null 2>&1; then
  echo "[2/4] Registering Python SDK (bl-packaging) in editable mode..."
  pip3 install --no-deps --no-build-isolation -e . >/dev/null 2>&1 || echo "      (Skipped pip editable install; running directly from workspace root)"
else
  echo "[2/4] Running directly from workspace root (zero external dependencies required)."
fi

# 3. Run Mandatory 9-Gate QA check
echo "[3/4] Running Mandatory 9-Gate QA Suite..."
python3 bl_cli.py qa

# 4. Launch Web Studio Server & open browser
echo "[4/4] Starting Local Web Studio at http://${HOST}:${PORT}/studio/ ..."
(sleep 1.5 && open "http://${HOST}:${PORT}/studio/" >/dev/null 2>&1 || true) &
exec python3 bl_cli.py serve --host "$HOST" --port "$PORT"
