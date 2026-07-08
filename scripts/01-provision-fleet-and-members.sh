#!/usr/bin/env bash
# =============================================================================
# 01-provision-fleet-and-members.sh
# Creates: resource group, 3 member AKS clusters (older version), a hubless
# fleet, and joins the clusters as members with dev/staging/prod update groups.
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context
detect_versions

banner "Provisioning the AKS Fleet Manager upgrade lab"
cat <<EOF
Subscription  : ${SUBSCRIPTION_ID}
Location      : ${LOCATION}
Resource group: ${RESOURCE_GROUP}
Fleet         : ${FLEET}  (hubless — no cost)
Clusters      : ${CLUSTER_DEV} (dev), ${CLUSTER_STAGING} (staging), ${CLUSTER_PROD} (prod)
Start version : ${INITIAL_K8S_VERSION}
Upgrade path  : ${INITIAL_K8S_VERSION} -> ${INTERMEDIATE_K8S_VERSION} -> ${TARGET_K8S_VERSION}
Node pool     : ${NODE_COUNT} x ${NODE_VM_SIZE}  (tier: ${AKS_TIER})
EOF

# ---------------------------------------------------------------------------
banner "1/4  Resource group + provider registration"
az provider register --namespace Microsoft.ContainerService --wait
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" \
  --tags "${TAG_KEY}=${TAG_VALUE}" -o none
echo "Resource group '${RESOURCE_GROUP}' ready."

# ---------------------------------------------------------------------------
banner "2/4  Creating 3 AKS clusters @ ${INITIAL_K8S_VERSION} (in parallel)"
for pair in "${CLUSTER_DEV}:${GROUP_DEV}" "${CLUSTER_STAGING}:${GROUP_STAGING}" "${CLUSTER_PROD}:${GROUP_PROD}"; do
  name="${pair%%:*}"; grp="${pair##*:}"
  echo "  -> creating ${name} (update group: ${grp})"
  az aks create \
    --resource-group "$RESOURCE_GROUP" \
    --name "$name" \
    --location "$LOCATION" \
    --kubernetes-version "$INITIAL_K8S_VERSION" \
    --node-count "$NODE_COUNT" \
    --node-vm-size "$NODE_VM_SIZE" \
    --tier "$AKS_TIER" \
    --no-ssh-key \
    --tags "${TAG_KEY}=${TAG_VALUE}" "env=${grp}" \
    --no-wait
done

echo "Waiting for all clusters to finish provisioning (this can take ~10 min)..."
for name in "$CLUSTER_DEV" "$CLUSTER_STAGING" "$CLUSTER_PROD"; do
  az aks wait --resource-group "$RESOURCE_GROUP" --name "$name" --created --interval 30 --timeout 1800
  echo "  OK  ${name} ready"
done

# ---------------------------------------------------------------------------
banner "3/4  Creating hubless fleet '${FLEET}'"
az fleet create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$FLEET" \
  --location "$LOCATION" \
  --enable-managed-identity \
  --tags "${TAG_KEY}=${TAG_VALUE}" -o none
echo "Fleet '${FLEET}' created (no hub cluster — update orchestration only)."

# ---------------------------------------------------------------------------
banner "4/4  Joining clusters to the fleet as members"
for pair in "${CLUSTER_DEV}:${GROUP_DEV}" "${CLUSTER_STAGING}:${GROUP_STAGING}" "${CLUSTER_PROD}:${GROUP_PROD}"; do
  name="${pair%%:*}"; grp="${pair##*:}"
  echo "  -> joining ${name} to update group '${grp}'"
  az fleet member create \
    --resource-group "$RESOURCE_GROUP" \
    --fleet-name "$FLEET" \
    --name "$name" \
    --member-cluster-id "$(cluster_id "$name")" \
    --update-group "$grp" -o none
done

banner "Done — fleet provisioned"
az fleet member list --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" -o table
cat <<EOF

Next steps:
  bash ${SCRIPT_DIR}/02-manual-update-run.sh     # one-by-one upgrade to ${INTERMEDIATE_K8S_VERSION}
  bash ${SCRIPT_DIR}/03-staged-strategy-run.sh   # staged upgrade to ${TARGET_K8S_VERSION}
  bash ${SCRIPT_DIR}/90-status.sh                # inspect fleet state at any time
EOF
