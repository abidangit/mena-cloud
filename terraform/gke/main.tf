// Skeleton for GKE provisioning. Replace with official modules for production.
provider "google" {
  project = var.gcp_project
  region  = var.gcp_region
}

// TODO: add google_container_cluster resources or use a community module
