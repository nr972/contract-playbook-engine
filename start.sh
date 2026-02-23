#!/usr/bin/env bash
# Contract Playbook Enforcement Engine — One-command launcher
# Usage: ./start.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo ""
echo "=========================================="
echo "  Contract Playbook Enforcement Engine"
echo "=========================================="
echo ""

# Check Python
if command -v python3 &>/dev/null; then
    PYTHON=python3
elif command -v python &>/dev/null; then
    PYTHON=python
else
    echo -e "${RED}Error: Python is not installed.${NC}"
    echo "Install Python 3.11+ from https://python.org or use Docker:"
    echo "  docker compose up"
    exit 1
fi

# Check Python version
PY_VERSION=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PY_MAJOR=$($PYTHON -c "import sys; print(sys.version_info.major)")
PY_MINOR=$($PYTHON -c "import sys; print(sys.version_info.minor)")

if [ "$PY_MAJOR" -lt 3 ] || ([ "$PY_MAJOR" -eq 3 ] && [ "$PY_MINOR" -lt 11 ]); then
    echo -e "${RED}Error: Python 3.11+ is required (found $PY_VERSION).${NC}"
    exit 1
fi

echo -e "${GREEN}Using Python $PY_VERSION${NC}"

# Create virtual environment if needed
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Install dependencies
if [ ! -f ".venv/.deps_installed" ] || [ "pyproject.toml" -nt ".venv/.deps_installed" ]; then
    echo "Installing dependencies..."
    pip install -q -e ".[dev,frontend]"
    touch .venv/.deps_installed
fi

echo ""
echo -e "${GREEN}Starting services...${NC}"
echo "  API:      http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "  Frontend: http://localhost:8501"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services.${NC}"
echo ""

# Trap Ctrl+C to kill both processes
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $API_PID $FRONTEND_PID 2>/dev/null
    wait $API_PID $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}Done.${NC}"
    exit 0
}
trap cleanup INT TERM

# Start API
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# Start Streamlit
streamlit run frontend/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false &
FRONTEND_PID=$!

# Open browser (after short delay)
sleep 2
if command -v open &>/dev/null; then
    open http://localhost:8501
elif command -v xdg-open &>/dev/null; then
    xdg-open http://localhost:8501
fi

# Wait for either process to exit
wait $API_PID $FRONTEND_PID
