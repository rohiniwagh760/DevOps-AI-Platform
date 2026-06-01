# 🚀 DevOps AI Platform — MLOps & AIOps Pipeline

A production-grade DevOps project integrating AI/ML workloads with modern DevOps practices.

## 🏗️ Architecture Overview

```
devops-ai-platform/
├── .github/
│   └── workflows/
│       ├── ci.yml                   # CI pipeline
│       ├── cd.yml                   # CD pipeline
│       ├── security-scan.yml        # SAST/DAST
│       └── model-retrain.yml        # AI model retraining trigger
├── infrastructure/
│   ├── terraform/
│   │   ├── main.tf                  # Root module
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── modules/
│   │   │   ├── eks/                 # Kubernetes cluster (AWS EKS)
│   │   │   ├── rds/                 # Postgres for metadata
│   │   │   ├── s3/                  # Model artifact storage
│   │   │   └── vpc/                 # Networking
│   │   └── envs/
│   │       ├── dev/
│   │       ├── staging/
│   │       └── prod/
│   └── ansible/
│       ├── inventory/
│       ├── playbooks/
│       │   ├── setup-monitoring.yml
│       │   └── setup-gpu-nodes.yml
│       └── roles/
├── kubernetes/
│   ├── base/
│   │   ├── namespace.yaml
│   │   ├── rbac.yaml
│   │   └── network-policy.yaml
│   ├── apps/
│   │   ├── api-server/
│   │   │   ├── deployment.yaml
│   │   │   ├── service.yaml
│   │   │   └── hpa.yaml             # Horizontal Pod Autoscaler
│   │   ├── model-server/
│   │   │   ├── deployment.yaml      # GPU-aware deployment
│   │   │   ├── service.yaml
│   │   │   └── pdb.yaml             # Pod Disruption Budget
│   │   └── feature-store/
│   │       ├── deployment.yaml
│   │       └── service.yaml
│   ├── monitoring/
│   │   ├── prometheus/
│   │   ├── grafana/
│   │   └── alertmanager/
│   └── overlays/
│       ├── dev/
│       ├── staging/
│       └── prod/
├── mlops/
│   ├── pipelines/
│   │   ├── training_pipeline.py     # Kubeflow/Airflow DAG
│   │   ├── evaluation_pipeline.py
│   │   └── deployment_pipeline.py
│   ├── model_registry/
│   │   └── mlflow_config.py
│   ├── feature_store/
│   │   └── feast_config.yaml
│   └── monitoring/
│       ├── data_drift.py            # Evidently AI integration
│       └── model_performance.py
├── services/
│   ├── api-server/                  # FastAPI inference API
│   │   ├── Dockerfile
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── routers/
│   │   │   ├── models/
│   │   │   └── middleware/
│   │   ├── tests/
│   │   └── requirements.txt
│   ├── model-training/              # Training service
│   │   ├── Dockerfile.gpu
│   │   ├── train.py
│   │   └── config/
│   └── data-ingestion/             # Kafka consumer
│       ├── Dockerfile
│       └── consumer.py
├── observability/
│   ├── dashboards/
│   │   ├── model-performance.json   # Grafana dashboard
│   │   └── infra-overview.json
│   ├── alerts/
│   │   ├── model-drift.yaml
│   │   └── infra-alerts.yaml
│   └── tracing/
│       └── otel-config.yaml        # OpenTelemetry
├── security/
│   ├── policies/
│   │   ├── opa-policy.rego          # OPA policy for K8s
│   │   └── network-policy.yaml
│   ├── secrets/
│   │   └── vault-config.hcl        # HashiCorp Vault
│   └── scanning/
│       └── trivy-config.yaml
├── scripts/
│   ├── bootstrap.sh
│   ├── rollback.sh
│   └── chaos-test.sh               # Chaos engineering
├── docs/
│   ├── architecture.md
│   ├── runbooks/
│   └── adr/                        # Architecture Decision Records
├── docker-compose.yml              # Local development
├── Makefile
└── .env.example
