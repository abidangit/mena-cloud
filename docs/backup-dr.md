Backup and disaster recovery (Velero)

Recommended approach:
- Use Velero for cluster-level backup of persistent volumes and cluster resources.
- For cloud providers, use object storage (S3/GCS/Azure Blob) as Velero backup target.

Quick start:
1. Install Velero CLI.
2. Create storage bucket and credentials secret in the cluster.
3. Install Velero with provider plugin and point it to the bucket.

Example (AWS S3):
velero install --provider aws --bucket my-velero-bucket --secret-file ./credentials-velero --backup-location-config region=us-east-1

Perform backup:
velero backup create mena-cloud-backup --include-namespaces default

Restore:
velero restore create --from-backup mena-cloud-backup

Notes:
- Test restores regularly and store backups off-site.
- For stateful services, coordinate application-level backups (databases) before cluster-level backups.
