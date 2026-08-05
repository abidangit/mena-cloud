// Skeleton for EKS provisioning. Replace with terraform-aws-modules/eks/aws for production.
terraform {
  required_providers {
    aws = { source = "hashicorp/aws" }
  }
}

provider "aws" {
  region = var.aws_region
}

// TODO: integrate aws_eks_cluster or use upstream module
