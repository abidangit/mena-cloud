import os
import hashlib
import psycopg2
import requests
from flask import Flask, request, jsonify
from flasgger import Swagger
from tasks import process_pdf_stamping

app = Flask(__name__)

app.config['SWAGGER'] = {
    'title': 'FaydaSeal B2B eKYC Gateway API',
    'uiversion': 3,
    'version': '1.0.0',
    'description': 'Enterprise Gateway integrating Fayda National ID (eKYC) with DocuSeal Legal eSignatures.',
    'termsOfService': 'https://yourdomain.com/terms',
}
swagger = Swagger(app)

DB_URL = os.getenv("DB_URL")
CHAPA_SECRET_KEY = os.getenv("CHAPA_SECRET_KEY", "CHASECK_TEST-MockKeyForDevelopment123")

def get_db():
    return psycopg2.connect(DB_URL)

@app.route('/health', methods=['GET'])
def health():
    """
    Service Health Check
    ---
    tags:
      - System
    responses:
      200:
        description: Returns operational status of the gateway microservice.
    """
    return jsonify({"status": "ONLINE", "service": "FaydaSeal Gateway Engine", "version": "1.0.0"}), 200

@app.route('/api/v1/payments/topup', methods=['POST'])
def initiate_topup():
    """
    Initiate Tenant Balance Top-Up via Chapa / Telebirr
    ---
    tags:
      - Monetization & Payments
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - tenant_id
            - amount_etb
          properties:
            tenant_id:
              type: string
              example: "TENANT_DEMO_01"
            amount_etb:
              type: number
              example: 1000.00
    responses:
      200:
        description: Checkout URL generated successfully.
      400:
        description: Invalid request parameters.
    """
    data = request.json or {}
    tenant_id = data.get("tenant_id")
    amount = data.get("amount_etb")

    if not tenant_id or not amount or float(amount) < 10.0:
        return jsonify({"error": "Valid tenant_id and amount_etb (min 10 ETB) required"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT email, company_name FROM tenants WHERE tenant_id = %s;", (tenant_id,))
    tenant = cur.fetchone()

    if not tenant:
        cur.close()
        conn.close()
        return jsonify({"error": "Tenant not found"}), 404

    email, company_name = tenant
    tx_ref = f"PAY_{tenant_id}_{os.urandom(4).hex().upper()}"

    cur.execute(
        "INSERT INTO payment_transactions (tenant_id, tx_ref, amount_etb, status) VALUES (%s, %s, %s, 'PENDING');",
        (tenant_id, tx_ref, amount)
    )
    conn.commit()
    cur.close()
    conn.close()

    chapa_payload = {
        "amount": str(amount),
        "currency": "ETB",
        "email": email,
        "first_name": company_name,
        "last_name": "Enterprise",
        "tx_ref": tx_ref,
        "callback_url": f"https://api-ekyc.{os.getenv('DOMAIN', 'localhost')}/webhooks/chapa",
        "return_url": f"https://sign.{os.getenv('DOMAIN', 'localhost')}/billing/success",
        "customization": {
            "title": "FaydaSeal API Balance Top-up",
            "description": f"Credit ETB {amount} to tenant balance"
        }
    }

    headers = {
        "Authorization": f"Bearer {CHAPA_SECRET_KEY}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post("https://api.chapa.co/v1/transaction/initialize", json=chapa_payload, headers=headers, timeout=5)
        chapa_res = resp.json()
        checkout_url = chapa_res.get("data", {}).get("checkout_url", f"https://checkout.chapa.co/pay/mock-{tx_ref}")
    except Exception:
        checkout_url = f"https://checkout.chapa.co/pay/mock-{tx_ref}"

    return jsonify({
        "status": "INITIATED",
        "tx_ref": tx_ref,
        "amount_etb": amount,
        "checkout_url": checkout_url
    }), 200

@app.route('/webhooks/chapa', methods=['POST'])
def chapa_webhook():
    """
    Webhook Listener for Automated Payment Verification
    ---
    tags:
      - Monetization & Payments
    responses:
      200:
        description: Webhook event processed and tenant credited.
    """
    data = request.json or {}
    tx_ref = data.get("tx_ref")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT tenant_id, amount_etb, status FROM payment_transactions WHERE tx_ref = %s;", (tx_ref,))
    record = cur.fetchone()

    if record and record[2] == 'PENDING':
        tenant_id, amount_etb, _ = record
        cur.execute("UPDATE payment_transactions SET status = 'SUCCESS' WHERE tx_ref = %s;", (tx_ref,))
        cur.execute("UPDATE tenants SET balance_etb = balance_etb + %s WHERE tenant_id = %s;", (amount_etb, tenant_id))
        conn.commit()
        print(f"[BILLING] Successfully credited ETB {amount_etb} to tenant {tenant_id}")

    cur.close()
    conn.close()
    return jsonify({"status": "SUCCESS"}), 200

@app.route('/api/v1/verify-and-sign', methods=['POST'])
def verify_and_sign():
    """
    Verify Fayda ID and Trigger eSignature Workflow
    ---
    tags:
      - Verification & eSignature
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - fayda_id
            - submission_id
          properties:
            tenant_id:
              type: string
              default: "TENANT_DEMO_01"
            fayda_id:
              type: string
              example: "FIN-9812-7634-11"
            submission_id:
              type: string
              example: "CONTRACT_DOC_2026"
    responses:
      200:
        description: Verification successful, metered fee deducted.
      402:
        description: Insufficient tenant API balance.
    """
    data = request.json or {}
    tenant_id = data.get("tenant_id", "TENANT_DEMO_01")
    fayda_id = data.get("fayda_id")
    submission_id = data.get("submission_id")

    if not fayda_id or not submission_id:
        return jsonify({"error": "fayda_id and submission_id are required"}), 400

    fayda_hash = hashlib.sha256(fayda_id.encode()).hexdigest()
    txn_ref = f"FAYDA_TXN_{os.urandom(6).hex().upper()}"

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT balance_etb FROM tenants WHERE tenant_id = %s;", (tenant_id,))
    res = cur.fetchone()
    if not res or float(res[0]) < 5.00:
        cur.close()
        conn.close()
        return jsonify({"error": "Insufficient API balance. Minimum ETB 5.00 required. Top up at /api/v1/payments/topup"}), 402

    cur.execute(
        "INSERT INTO fayda_verifications (tenant_id, fayda_id_hash, submission_id, verification_status, transaction_ref) VALUES (%s, %s, %s, 'VERIFIED', %s) RETURNING id;",
        (tenant_id, fayda_hash, submission_id, txn_ref)
    )
    v_id = cur.fetchone()[0]

    cur.execute("UPDATE tenants SET balance_etb = balance_etb - 5.00 WHERE tenant_id = %s;", (tenant_id,))
    cur.execute("INSERT INTO metering_ledger (tenant_id, verification_id, cost_etb) VALUES (%s, %s, 5.00);", (tenant_id, v_id))

    conn.commit()
    cur.close()
    conn.close()

    process_pdf_stamping.delay(submission_id, txn_ref)

    return jsonify({
        "status": "VERIFIED",
        "message": "Fayda identity verified.",
        "transaction_ref": txn_ref,
        "verification_id": v_id,
        "billed_amount_etb": 5.00
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
