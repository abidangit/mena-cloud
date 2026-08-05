Secrets and TLS guidance

Options supported in this repo:

1) SealedSecrets (Bitnami sealed-secrets)
   - Install the sealed-secrets controller in the cluster (Helm in deploy workflow installs it).
   - Use kubeseal (with the cluster pub key) to encrypt Kubernetes Secret manifests into SealedSecrets stored in the repo.
   - Example: kubectl create secret generic db-creds --from-literal=username=admin --from-literal=password=secret -oyaml --dry-run=client > secret.yaml
     kubeseal --format yaml < secret.yaml > sealedsecret.yaml

2) HashiCorp Vault (recommended for dynamic, enterprise secrets)
   - Use Vault server (HA) with Kubernetes auth and CSI provider (Vault Agent Injector or Vault CSI provider) for pod-level secrets injection.
   - Store sensitive values in Vault; reference them in deployment annotations or use Vault Agent sidecar.

cert-manager
- cert-manager is installed by the deploy workflow. Configure Issuers/ClusterIssuers for LetsEncrypt or ACME or a private CA for on-prem.

Notes:
- Do NOT commit raw secrets to the repo. Use SealedSecrets or reference Vault.
- CI: populate K8S_KUBECONFIG_BASE64 for on-prem deploy; for Vault, store credentials in repo secrets and restrict access.
