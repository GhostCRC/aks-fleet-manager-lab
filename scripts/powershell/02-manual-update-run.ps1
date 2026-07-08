# =============================================================================
# 02-manual-update-run.ps1
# The simplest fleet upgrade: a single one-by-one update run that upgrades EVERY
# member cluster to a target Kubernetes version, sequentially.
# Default target: the intermediate version (N-1). Override with $env:RUN_TARGET.
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context
Set-LabVersions

$RunTarget = Get-OrDefault $env:RUN_TARGET $INTERMEDIATE_K8S_VERSION
$RunName   = Get-OrDefault $env:RUN_NAME ("run-onebyone-" + ($RunTarget -replace '\.', '-'))

Write-Banner "Manual update run (one-by-one) -> Kubernetes $RunTarget"

Write-Host "Creating update run '$RunName' (upgrade-type Full, node image Latest)..."
az fleet updaterun create `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName `
    --upgrade-type Full `
    --kubernetes-version $RunTarget `
    --node-image-selection Latest -o none

Write-Host "Starting update run..."
az fleet updaterun start `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName --no-wait -o none

Write-Host "Update run '$RunName' started."
Wait-UpdateRun $RunName
