#!/usr/bin/env bash
# =============================================================================
# 00-variables.sh — central configuration for the AKS Fleet Manager upgrade lab
# -----------------------------------------------------------------------------
# Source this file from the other scripts. You can override any value by
# exporting it before sourcing, e.g.:  export LOCATION=westus3
#
#   source scripts/00-variables.sh
# =============================================================================

# --- Azure context -----------------------------------------------------------
# Leave SUBSCRIPTION_ID empty to use your currently active subscription.
export SUBSCRIPTION_ID="${SUBSCRIPTION_ID:-}"
export LOCATION="${LOCATION:-eastus2}"
export RESOURCE_GROUP="${RESOURCE_GROUP:-rg-fleet-upgrade-lab}"

# --- Fleet -------------------------------------------------------------------
export FLEET="${FLEET:-fleet-upgrade-lab}"

# --- Member AKS clusters -----------------------------------------------------
export CLUSTER_DEV="${CLUSTER_DEV:-aks-dev}"
export CLUSTER_STAGING="${CLUSTER_STAGING:-aks-staging}"
export CLUSTER_PROD="${CLUSTER_PROD:-aks-prod}"

# Update-group names — these MUST match the group names in config/stages/*.json
export GROUP_DEV="${GROUP_DEV:-dev}"
export GROUP_STAGING="${GROUP_STAGING:-staging}"
export GROUP_PROD="${GROUP_PROD:-prod}"

export NODE_COUNT="${NODE_COUNT:-1}"
export NODE_VM_SIZE="${NODE_VM_SIZE:-Standard_DS2_v2}"
export AKS_TIER="${AKS_TIER:-free}"          # free | standard

# --- Kubernetes versions -----------------------------------------------------
# The lab walks clusters up TWO minor versions:
#   INITIAL  (N-2)  --lab 01-->  INTERMEDIATE (N-1)  --lab 02-->  TARGET (N)
# Leave these empty to auto-detect from the region's default version.
# Override to pin exact patch versions, e.g. export TARGET_K8S_VERSION=1.35.5
export INITIAL_K8S_VERSION="${INITIAL_K8S_VERSION:-}"
export INTERMEDIATE_K8S_VERSION="${INTERMEDIATE_K8S_VERSION:-}"
export TARGET_K8S_VERSION="${TARGET_K8S_VERSION:-}"

# --- Update artifact names ---------------------------------------------------
export STRATEGY_NAME="${STRATEGY_NAME:-ring-dev-staging-prod}"
export AUTOUPGRADE_PROFILE="${AUTOUPGRADE_PROFILE:-stable-autoupgrade}"

# --- Cosmetic ----------------------------------------------------------------
export TAG_KEY="lab"
export TAG_VALUE="fleet-upgrade"

# =============================================================================
# Helpers (do not edit below)
# =============================================================================

# Print an ARM resource ID for a member AKS cluster in this lab's resource group.
cluster_id() {
  echo "/subscriptions/${SUBSCRIPTION_ID}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.ContainerService/managedClusters/$1"
}

# Return the latest patch (version-sorted) for a given minor, e.g. latest_patch 1.34
latest_patch() {
  az aks get-versions --location "$LOCATION" \
    --query "values[?version=='$1']|[0].patchVersions | keys(@)" -o tsv 2>/dev/null \
    | tr '\t' '\n' | sort -V | tail -1
}

# Resolve INITIAL / INTERMEDIATE / TARGET versions if not explicitly set.
detect_versions() {
  local default_minor major num
  default_minor="$(az aks get-versions --location "$LOCATION" --query "values[?isDefault].version | [0]" -o tsv 2>/dev/null)"
  if [[ -z "$default_minor" ]]; then
    default_minor="$(az aks get-versions --location "$LOCATION" --query "values[].version" -o tsv 2>/dev/null | tr '\t' '\n' | sort -V | tail -1)"
  fi
  major="${default_minor%%.*}"
  num="${default_minor##*.}"

  [[ -z "$TARGET_K8S_VERSION" ]]       && TARGET_K8S_VERSION="$(latest_patch "${major}.${num}")"
  [[ -z "$INTERMEDIATE_K8S_VERSION" ]] && INTERMEDIATE_K8S_VERSION="$(latest_patch "${major}.$((num-1))")"
  [[ -z "$INITIAL_K8S_VERSION" ]]      && INITIAL_K8S_VERSION="$(latest_patch "${major}.$((num-2))")"
  export TARGET_K8S_VERSION INTERMEDIATE_K8S_VERSION INITIAL_K8S_VERSION
}

# Ensure we have a subscription id and the fleet extension.
ensure_context() {
  if ! az account show >/dev/null 2>&1; then
    echo "ERROR: not logged in. Run 'az login' first." >&2
    return 1
  fi
  if [[ -z "$SUBSCRIPTION_ID" ]]; then
    SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
    export SUBSCRIPTION_ID
  else
    az account set --subscription "$SUBSCRIPTION_ID"
  fi
  if ! az extension show --name fleet >/dev/null 2>&1; then
    echo "Installing 'fleet' extension..."
    az extension add --name fleet --only-show-errors
  fi
}

# Pretty banner
banner() { echo; echo "=============================================================="; echo "  $*"; echo "=============================================================="; }

# Poll an update run until it reaches a terminal state or POLL_TIMEOUT seconds elapse.
# Terminal states: Completed | Failed | Stopped | Skipped. Ctrl-C to stop watching.
poll_run() {
  local run="$1" timeout="${POLL_TIMEOUT:-1800}" interval="${POLL_INTERVAL:-30}" elapsed=0 state
  echo "Watching run '${run}' (every ${interval}s, up to ${timeout}s). Ctrl-C to stop."
  while (( elapsed < timeout )); do
    state="$(az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$run" --query "status.state" -o tsv 2>/dev/null || true)"
    printf '  [%5ds] %s = %s\n' "$elapsed" "$run" "${state:-<pending>}"
    case "$state" in
      Completed|Failed|Stopped|Skipped) echo "  Run reached terminal state: ${state}"; return 0 ;;
    esac
    sleep "$interval"; elapsed=$((elapsed+interval))
  done
  echo "  Still running after ${timeout}s — check later with 90-status.sh"
}
