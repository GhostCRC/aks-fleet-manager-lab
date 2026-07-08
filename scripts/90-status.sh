#!/usr/bin/env bash
# =============================================================================
# 90-status.sh — one-glance dashboard for the fleet, members, cluster versions,
# update runs, and auto-upgrade profiles.
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context >/dev/null 2>&1 || true

banner "Fleet: ${FLEET}  (rg: ${RESOURCE_GROUP})"
az fleet show -g "$RESOURCE_GROUP" -n "$FLEET" \
  --query "{name:name, provisioningState:provisioningState}" -o table 2>/dev/null \
  || echo "  (fleet not found)"

banner "Members"
az fleet member list -g "$RESOURCE_GROUP" -f "$FLEET" -o table 2>/dev/null || echo "  (none)"

banner "Cluster Kubernetes versions"
printf '  %-16s %-12s %s\n' "CLUSTER" "K8S" "PROVISIONING"
printf '  %-16s %-12s %s\n' "-------" "---" "------------"
for name in "$CLUSTER_DEV" "$CLUSTER_STAGING" "$CLUSTER_PROD"; do
  line="$(az aks show -g "$RESOURCE_GROUP" -n "$name" --query "[kubernetesVersion, provisioningState]" -o tsv 2>/dev/null || true)"
  ver="$(echo "$line" | awk '{print $1}')"
  prov="$(echo "$line" | awk '{print $2}')"
  printf '  %-16s %-12s %s\n' "$name" "${ver:-n/a}" "${prov:-n/a}"
done

banner "Update runs"
az fleet updaterun list -g "$RESOURCE_GROUP" -f "$FLEET" \
  --query "[].{name:name, state:status.state, provisioningState:provisioningState}" -o table 2>/dev/null \
  || echo "  (none)"

banner "Auto-upgrade profiles"
az fleet autoupgradeprofile list -g "$RESOURCE_GROUP" -f "$FLEET" -o table 2>/dev/null || echo "  (none)"
