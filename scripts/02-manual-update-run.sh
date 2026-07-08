#!/usr/bin/env bash
# =============================================================================
# 02-manual-update-run.sh
# The simplest fleet upgrade: a single "one-by-one" update run that upgrades
# EVERY member cluster to a target Kubernetes version, sequentially.
# Default target: the intermediate version (N-1). Override with RUN_TARGET.
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context
detect_versions

RUN_TARGET="${RUN_TARGET:-$INTERMEDIATE_K8S_VERSION}"
RUN_NAME="${RUN_NAME:-run-onebyone-$(echo "$RUN_TARGET" | tr '.' '-')}"

banner "Manual update run (one-by-one) -> Kubernetes ${RUN_TARGET}"

echo "Creating update run '${RUN_NAME}' (upgrade-type Full, node image Latest)..."
az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" \
  --upgrade-type Full \
  --kubernetes-version "$RUN_TARGET" \
  --node-image-selection Latest -o none

echo "Starting update run..."
az fleet updaterun start \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" --no-wait -o none

echo "Update run '${RUN_NAME}' started."
poll_run "$RUN_NAME"
