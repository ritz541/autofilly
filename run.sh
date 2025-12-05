#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Run the FastAPI application
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
