# =============================================================================
# 03-staged-strategy-run.ps1
# Creates a reusable Update Strategy (dev -> staging -> prod, with soak waits)
# and an Update Run bound to it, then starts the run.
# Default target: the TARGET version (N). Override with $env:RUN_TARGET.
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context
Set-LabVersions

$StagesFile = Get-OrDefault $env:STAGES_FILE (Join-Path $PSScriptRoot '..\..\config\stages\staged-strategy.json')
$RunTarget  = Get-OrDefault $env:RUN_TARGET $TARGET_K8S_VERSION
$RunName    = Get-OrDefault $env:RUN_NAME ("run-staged-" + ($RunTarget -replace '\.', '-'))

Write-Banner "Staged update run: $GROUP_DEV -> $GROUP_STAGING -> $GROUP_PROD  (K8s $RunTarget)"

Write-Host "Creating/updating update strategy '$STRATEGY_NAME' from:"
Write-Host "  $StagesFile"
az fleet updatestrategy create `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $STRATEGY_NAME `
    --stages $StagesFile -o none

Write-Host "Creating update run '$RunName' bound to strategy '$STRATEGY_NAME'..."
az fleet updaterun create `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName `
    --upgrade-type Full `
    --kubernetes-version $RunTarget `
    --node-image-selection Latest `
    --update-strategy-name $STRATEGY_NAME -o none

Write-Host "Starting staged update run..."
az fleet updaterun start `
    --resource-group $RESOURCE_GROUP `
    --fleet-name $FLEET `
    --name $RunName --no-wait -o none

Write-Host "Started. Order: $GROUP_DEV (wait) -> $GROUP_STAGING (wait) -> $GROUP_PROD."
Wait-UpdateRun $RunName
