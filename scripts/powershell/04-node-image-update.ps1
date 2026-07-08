# =============================================================================
# 04-node-image-update.ps1
# Upgrades ONLY the node OS images across the fleet without changing the
# Kubernetes version. Uses 'Consistent' selection by default so every cluster
# lands on the SAME node image version.
#   $env:NODE_IMAGE_SELECTION = 'Latest' | 'Consistent'   (default: Consistent)
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context

$Selection = Get-OrDefault $env:NODE_IMAGE_SELECTION 'Consistent'
$RunName   = Get-OrDefault $env:RUN_NAME ("run-nodeimage-" + (Get-Date -Format 'yyyyMMddHHmm'))

Write-Banner "Node-image-only update run (selection: $Selection)"

Write-Host "Creating update run '$RunName' (upgrade-type NodeImageOnly)..."
az fleet updaterun create `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName `
    --upgrade-type NodeImageOnly `
    --node-image-selection $Selection -o none

Write-Host "Starting node image update run..."
az fleet updaterun start `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName --no-wait -o none

Write-Host "Started node image run '$RunName'."
Wait-UpdateRun $RunName
