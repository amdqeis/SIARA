#!/bin/bash

# Stop script kalau ada error
set -e

# Jalankan backend di background
(
  cd backend || exit 1
  uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
) &

BACKEND_PID=$!

# Jalankan frontend
(
  cd frontend || exit 1
  npm run dev
)

# Kalau frontend berhenti, backend ikut dimatikan
kill $BACKEND_PID