#!/usr/bin/env bash
# =============================================================================
# 99-cleanup.sh — deletes the entire lab resource group (fleet + all clusters).
# Set FORCE=1 to skip the confirmation prompt.
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context

banner "Cleanup — delete resource group '${RESOURCE_GROUP}'"
echo "This permanently deletes the fleet, all 3 AKS clusters, and everything else"
echo "in resource group '${RESOURCE_GROUP}'."

if [[ "${FORCE:-}" != "1" ]]; then
  read -r -p "Type the resource group name to confirm: " confirm
  if [[ "$confirm" != "$RESOURCE_GROUP" ]]; then
    echo "Names did not match. Aborted."
    exit 1
  fi
fi

az group delete --name "$RESOURCE_GROUP" --yes --no-wait
echo "Deletion started in the background."
echo "Check progress with:  az group show -n ${RESOURCE_GROUP} --query properties.provisioningState -o tsv"
