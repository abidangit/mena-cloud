Helm chart deployed under charts/mena-cloud.

Usage (local cluster or on-prem):

1. Ensure kubeconfig is available (set KUBECONFIG) or provide base64 kubeconfig to CI as secret K8S_KUBECONFIG_BASE64.
2. Install Helm (v3+) and run:
   helm upgrade --install mena-cloud ./charts/mena-cloud -n default --create-namespace

Usage (GitHub Actions):
- The deploy workflow reads a base64-encoded kubeconfig from secret K8S_KUBECONFIG_BASE64 and runs helm upgrade --install.
