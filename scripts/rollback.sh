#!/bin/bash
set -euo pipefail
NAMESPACE=${1:-"devops-ai"}
echo "Rolling back in namespace: $NAMESPACE"
kubectl rollout undo deployment/api-server -n $NAMESPACE
kubectl rollout undo deployment/model-server -n $NAMESPACE
kubectl rollout status deployment/api-server -n $NAMESPACE --timeout=180s
echo "Rollback complete!"
