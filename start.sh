#!/bin/bash

# Start FastAPI backend in the background
echo "Starting FastAPI Backend..."
python backend/run.py &

# Wait for backend to warm up
sleep 3

# Start Streamlit frontend in the foreground
echo "Starting Streamlit Frontend..."
python -m streamlit run frontend/app.py --server.port=8501 --server.address=0.0.0.0
