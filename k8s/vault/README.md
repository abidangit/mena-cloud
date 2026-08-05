Vault integration (HashiCorp Vault) - recommended

This project supports two secret management options:

1) SealedSecrets (file-based, repo-friendly)
   - Lightweight: encrypt Kubernetes secrets with kubeseal and store them in git.
   - Installed by CI (sealed-secrets Helm chart).

2) HashiCorp Vault (recommended for production)
   - Deploy Vault (HA) or use hosted Vault.
   - Use the Vault Agent Injector or the Vault CSI provider to mount secrets into pods.
   - Steps (high level):
     - Install Vault (Helm or operator) and configure storage backend (Consul/S3/GCS).
     - Enable Kubernetes auth and create roles/policies for the cluster service accounts.
     - Use annotations in pod spec to inject secrets via the Vault Agent, or use CSI
       provider to make secrets available as volumes.

Example (Vault CSI) usage in Helm values (conceptual):
  backend:
    vault:
      enabled: true
      secretPath: "secret/data/mena-cloud/backend"
      secretKeys:
        - DB_PASSWORD

Security notes:
- Do not store raw secrets in repo. Use SealedSecrets or Vault.
- Rotate Vault credentials periodically and restrict access with policies.
