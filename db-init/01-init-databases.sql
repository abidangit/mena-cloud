\c faydaseal_vault;

CREATE TABLE IF NOT EXISTS tenants (
    tenant_id VARCHAR(50) PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL,
    api_key_hash VARCHAR(255) NOT NULL,
    balance_etb NUMERIC(12, 2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS payment_transactions (
    id SERIAL PRIMARY KEY,
    tenant_id VARCHAR(50) REFERENCES tenants(tenant_id),
    tx_ref VARCHAR(100) UNIQUE NOT NULL,
    chapa_reference VARCHAR(100),
    amount_etb NUMERIC(10, 2) NOT NULL,
    payment_method VARCHAR(30) DEFAULT 'CHAPA_TELEBIRR',
    status VARCHAR(20) DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fayda_verifications (
    id SERIAL PRIMARY KEY,
    tenant_id VARCHAR(50) REFERENCES tenants(tenant_id),
    fayda_id_hash VARCHAR(64) NOT NULL,
    submission_id VARCHAR(100) NOT NULL,
    verification_status VARCHAR(30) DEFAULT 'PENDING',
    transaction_ref VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS metering_ledger (
    ledger_id SERIAL PRIMARY KEY,
    tenant_id VARCHAR(50) REFERENCES tenants(tenant_id),
    verification_id INT REFERENCES fayda_verifications(id),
    cost_etb NUMERIC(8, 2) NOT NULL,
    billed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Enterprise Tenant
INSERT INTO tenants (tenant_id, company_name, email, api_key_hash, balance_etb)
VALUES ('TENANT_DEMO_01', 'Commercial Bank Pilot', 'finance@bankofabyssinia.com', 'hash_test_key_123', 500.00)
ON CONFLICT DO NOTHING;
