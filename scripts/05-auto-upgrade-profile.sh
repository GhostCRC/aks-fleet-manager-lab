#!/usr/bin/env bash
# =============================================================================
# 05-auto-upgrade-profile.sh
# Creates an auto-upgrade profile so Fleet Manager automatically creates and
# starts update runs when AKS publishes new versions. If the staged strategy
# from lab 02 exists, the profile is bound to it so auto runs are also staged.
#   CHANNEL=Stable|Rapid|NodeImage|TargetKubernetesVersion   (default: Stable)
# =============================================================================
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=00-variables.sh
source "${SCRIPT_DIR}/00-variables.sh"

ensure_context

CHANNEL="${CHANNEL:-Stable}"

banner "Auto-upgrade profile '${AUTOUPGRADE_PROFILE}' (channel: ${CHANNEL})"

# Bind to the staged strategy if it already exists (created by lab 02).
STRATEGY_ID="$(az fleet updatestrategy show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$STRATEGY_NAME" --query id -o tsv 2>/dev/null || true)"

args=( --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$AUTOUPGRADE_PROFILE" --channel "$CHANNEL" )
if [[ -n "$STRATEGY_ID" ]]; then
  echo "Binding profile to update strategy '${STRATEGY_NAME}' (auto runs will be staged)."
  args+=( --update-strategy-id "$STRATEGY_ID" )
fi
# Node image selection only applies to version-upgrading channels.
if [[ "$CHANNEL" != "NodeImage" ]]; then
  args+=( --node-image-selection Consistent )
fi
# TargetKubernetesVersion requires a pinned minor version.
if [[ "$CHANNEL" == "TargetKubernetesVersion" ]]; then
  args+=( --target-kubernetes-version "${TARGET_MINOR:-1.35}" )
fi

az fleet autoupgradeprofile create "${args[@]}" -o none
echo "Auto-upgrade profile '${AUTOUPGRADE_PROFILE}' created."

cat <<EOF

Auto-upgrade fires when AKS publishes a matching new version — that can take days
or weeks. To generate an update run on demand from this profile right now:

  az fleet autoupgradeprofile generate-update-run \\
    --resource-group ${RESOURCE_GROUP} \\
    --fleet-name ${FLEET} \\
    --auto-upgrade-profile-name ${AUTOUPGRADE_PROFILE}

The generated run is created but NOT auto-started — review it, then:
  az fleet updaterun start -g ${RESOURCE_GROUP} -f ${FLEET} -n <generated-run-name>
EOF
