#!/bin/bash
set -euo pipefail

# Simple smoke tests: check backend /api/health and frontend root
BACKEND_URL="${BACKEND_URL:-http://localhost:3001}" 
FRONTEND_URL="${FRONTEND_URL:-http://localhost}" 

echo "Checking backend: $BACKEND_URL/api/health"
HTTP=$(curl -s -o /dev/null -w "%{http_code}" "$BACKEND_URL/api/health" || true)
if [ "$HTTP" != "200" ]; then
  echo "Backend health check failed (status=$HTTP)"
  exit 2
fi

echo "Checking frontend: $FRONTEND_URL"
HTTPF=$(curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL" || true)
if [ "$HTTPF" != "200" ]; then
  echo "Frontend check failed (status=$HTTPF)"
  exit 3
fi

echo "Smoke tests passed." 
