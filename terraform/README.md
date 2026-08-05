Terraform skeletons

This folder contains starter Terraform module skeletons for provisioning Kubernetes clusters and related infra.

Modules included (skeleton):
- eks/ : AWS EKS module (use terraform-aws-modules/eks/aws for production)
- gke/ : GCP GKE module (use google provider modules)
- aks/ : Azure AKS module
- kind/ : local Kind cluster for local testing

These are skeletons — for production use, replace with upstream, battle-tested modules and add state backend, locking, and variables/credentials management.
