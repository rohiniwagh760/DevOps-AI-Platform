.PHONY: help dev test lint build deploy-staging deploy-prod infra-plan infra-apply

help:
	@echo "DevOps AI Platform - Available Commands"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Start local development environment
	docker compose up -d
	@echo "API: http://localhost:8000/api/docs"
	@echo "MLflow: http://localhost:5000"
	@echo "Grafana: http://localhost:3000"

test: ## Run all tests
	pytest services/ mlops/ -v --cov=. --cov-report=html

lint: ## Lint all code
	flake8 services/ mlops/ --max-line-length=120
	black --check services/ mlops/
	mypy services/api-server/app

build: ## Build all Docker images
	docker compose build

train: ## Trigger model training
	docker compose --profile training run model-trainer \
		python mlops/pipelines/training_pipeline.py --trigger=manual

infra-plan: ## Preview infrastructure changes
	cd infrastructure/terraform && terraform plan

infra-apply: ## Apply infrastructure changes
	cd infrastructure/terraform && terraform apply -auto-approve

deploy-staging: ## Deploy to staging
	kubectl apply -k kubernetes/overlays/staging
	kubectl rollout status deployment/api-server -n staging

rollback: ## Rollback last deployment
	bash scripts/rollback.sh

chaos: ## Run chaos engineering tests
	bash scripts/chaos-test.sh
