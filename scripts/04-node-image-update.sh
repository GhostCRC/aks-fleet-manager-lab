#!/usr/bin/env bash
# =============================================================================
# 04-node-image-update.sh
# Upgrades ONLY the node OS images (security patches / kernel) across the fleet
# without changing the Kubernetes version. Uses 'Consistent' selection so every
# cluster lands on the SAME node image version.
#   NODE_IMAGE_SELECTION=Latest|Consistent   (default: Consistent)
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context

SELECTION="${NODE_IMAGE_SELECTION:-Consistent}"   # Latest | Consistent
RUN_NAME="${RUN_NAME:-run-nodeimage-$(date +%Y%m%d%H%M)}"

banner "Node-image-only update run (selection: ${SELECTION})"

echo "Creating update run '${RUN_NAME}' (upgrade-type NodeImageOnly)..."
az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" \
  --upgrade-type NodeImageOnly \
  --node-image-selection "$SELECTION" -o none

echo "Starting node image update run..."
az fleet updaterun start \
  --resource-group "$RESOURCE_GROUP" \
  --fleet-name "$FLEET" \
  --name "$RUN_NAME" --no-wait -o none

echo "Started node image run '${RUN_NAME}'."
poll_run "$RUN_NAME"
