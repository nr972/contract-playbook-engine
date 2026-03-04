#!/usr/bin/env bash
# Railway startup script — runs both API and Streamlit in a single container

set -e

# Start API in background
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!

# Start Streamlit
streamlit run cpe_frontend/app.py \
    --server.port 8501 \
    --server.headless true \
    --browser.gatherUsageStats false \
    --server.address 0.0.0.0 &
FRONTEND_PID=$!

# Wait for either to exit
wait $API_PID $FRONTEND_PID
