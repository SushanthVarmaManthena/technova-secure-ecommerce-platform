#!/bin/bash

# frontend/run.sh - Start Next.js frontend 
# Usage: cd frontend && ./run.sh (or from root: ./frontend/run.sh)
# Server: http://localhost:4000
# Stop: Ctrl+C

set -e

echo "⚡ Starting Frontend (Next.js on http://localhost:4000)..."

# Optional: Install dependencies (uncomment if needed)
# pnpm install
# bash run.sh
pnpm dev --port=4000
# pnpm start --port=4000

echo "Frontend stopped."

