#!/usr/bin/env bash
set -e

echo "========================================================="
echo "   Deploying FaydaSeal-Engine Stack via Docker Compose   "
echo "========================================================="

if [ ! -f .env ]; then
    echo "[!] .env file missing. Creating from default settings..."
    cp .env.example .env
fi

docker compose up --build -d

echo "Waiting for services to initialize..."
sleep 10

echo "---------------------------------------------------------"
echo "Running Health Checks..."
echo "---------------------------------------------------------"

GATEWAY_STATUS=$(curl -s http://localhost:5000/health | grep -o '"status":"ONLINE"' || true)
if [ "$GATEWAY_STATUS" == '"status":"ONLINE"' ]; then
    echo " [PASS] Fayda Gateway Microservice is healthy."
else
    echo " [FAIL] Gateway check failed."
fi

echo "---------------------------------------------------------"
echo "Testing Payment Top-up Endpoint..."
echo "---------------------------------------------------------"

PAYMENT_RES=$(curl -s -X POST http://localhost:5000/api/v1/payments/topup \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "TENANT_DEMO_01",
    "amount_etb": 100.00
  }')

echo "Payment Response: $PAYMENT_RES"

echo "---------------------------------------------------------"
echo "Testing eKYC Verification & Metered Billing..."
echo "---------------------------------------------------------"

VERIFY_RES=$(curl -s -X POST http://localhost:5000/api/v1/verify-and-sign \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "TENANT_DEMO_01",
    "fayda_id": "FIN-9812-7634-11",
    "submission_id": "TEST_DOC_9901"
  }')

echo "Verify Response: $VERIFY_RES"

echo "========================================================="
echo "   FaydaSeal-Engine Deployment Test Completed!          "
echo "========================================================="
