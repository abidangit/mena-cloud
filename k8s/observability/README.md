Observability (Prometheus, Grafana, Loki)

This repo installs kube-prometheus-stack in the deploy workflow (Prometheus + Alertmanager + Grafana).

Quick start (manual):
  helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
  helm repo update
  helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace

Grafana:
- Grafana is included via the stack. To get admin password:
  kubectl get secret monitoring-grafana -n monitoring -o jsonpath="{.data.admin-password}" | base64 -d

Loki (logs):
- Consider installing Grafana Loki for log aggregation, or use an ELK stack.
  helm repo add grafana https://grafana.github.io/helm-charts
  helm upgrade --install loki grafana/loki-stack -n logging --create-namespace

Dashboards:
- Add short dashboards for service availability and backend latency.
- The chart can be extended to include custom recording rules and alerting.
