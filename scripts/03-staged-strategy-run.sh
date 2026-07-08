#!/usr/bin/env bash
# =============================================================================
# 03-staged-strategy-run.sh
# Creates a reusable Update Strategy (dev -> staging -> prod, with soak waits)
# and an Update Run bound to it, then starts the run. This is the production
# pattern: controlled ordering and pause time between environments.
# Default target: the TARGET version (N). Override with RUN_TARGET.
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context
detect_versions

STAGES_FILE="${STAGES_FILE:-${SCRIPT_DIR}/../config/stages/staged-strategy.json}"
RUN_TARGET="${RUN_TARGET:-$TARGET_K8S_VERSION}"
RUN_NAME="${RUN_NAME:-run-staged-$(echo "$RUN_TARGET" | tr '.' '-')}"

banner "Staged update run: ${GROUP_DEV} -> ${GROUP_STAGING} -> ${GROUP_PROD}  (K8s ${RUN_TARGET})"

echo "Creating/updating update strategy '${STRATEGY_NAME}' from:"
echo "  ${STAGES_FILE}"
az fleet updatestrategy create \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$STRATEGY_NAME" \
  --stages "$STAGES_FILE" -o none

echo "Creating update run '${RUN_NAME}' bound to strategy '${STRATEGY_NAME}'..."
az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" \
  --upgrade-type Full \
  --kubernetes-version "$RUN_TARGET" \
  --node-image-selection Latest \
  --update-strategy-name "$STRATEGY_NAME" -o none

echo "Starting staged update run..."
az fleet updaterun start \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" --no-wait -o none

echo "Started. Order: ${GROUP_DEV} (wait) -> ${GROUP_STAGING} (wait) -> ${GROUP_PROD}."
poll_run "$RUN_NAME"
