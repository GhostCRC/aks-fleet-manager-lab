# =============================================================================
# 90-status.ps1 — one-glance dashboard for the fleet, members, cluster versions,
# update runs, and auto-upgrade profiles.
# =============================================================================
$ErrorActionPreference = 'SilentlyContinue'
. "$PSScriptRoot\00-variables.ps1"

try { Confirm-Context } catch { }

Write-Banner "Fleet: $FLEET  (rg: $RESOURCE_GROUP)"
az fleet show -g $RESOURCE_GROUP -n $FLEET --query "{name:name, provisioningState:provisioningState}" -o table

Write-Banner "Members"
az fleet member list -g $RESOURCE_GROUP -f $FLEET -o table

Write-Banner "Cluster Kubernetes versions"
"  {0,-16} {1,-12} {2}" -f 'CLUSTER', 'K8S', 'PROVISIONING' | Write-Host
"  {0,-16} {1,-12} {2}" -f '-------', '---', '------------' | Write-Host
foreach ($name in @($CLUSTER_DEV, $CLUSTER_STAGING, $CLUSTER_PROD)) {
    $line = az aks show -g $RESOURCE_GROUP -n $name --query "[kubernetesVersion, provisioningState]" -o tsv
    $cols = if ($line) { $line -split "\s+" } else { @('n/a', 'n/a') }
    "  {0,-16} {1,-12} {2}" -f $name, $cols[0], $cols[1] | Write-Host
}

Write-Banner "Update runs"
az fleet updaterun list -g $RESOURCE_GROUP -f $FLEET --query "[].{name:name, state:status.state, provisioningState:provisioningState}" -o table

Write-Banner "Auto-upgrade profiles"
az fleet autoupgradeprofile list -g $RESOURCE_GROUP -f $FLEET -o table
