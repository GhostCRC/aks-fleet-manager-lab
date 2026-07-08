# =============================================================================
# 05-auto-upgrade-profile.ps1
# Creates an auto-upgrade profile so Fleet Manager automatically creates and
# starts update runs when AKS publishes new versions. Binds to the staged
# strategy from lab 02 if it exists.
#   $env:CHANNEL = 'Stable' | 'Rapid' | 'NodeImage' | 'TargetKubernetesVersion'
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context

$Channel = Get-OrDefault $env:CHANNEL 'Stable'

Write-Banner "Auto-upgrade profile '$AUTOUPGRADE_PROFILE' (channel: $Channel)"

$StrategyId = az fleet updatestrategy show -g $RESOURCE_GROUP -f $FLEET -n $STRATEGY_NAME --query id -o tsv 2>$null

$argsList = @(
    '--resource-group', $RESOURCE_GROUP,
    '--fleet-name', $FLEET,
    '--name', $AUTOUPGRADE_PROFILE,
    '--channel', $Channel
)
if ($StrategyId) {
    Write-Host "Binding profile to update strategy '$STRATEGY_NAME' (auto runs will be staged)."
    $argsList += @('--update-strategy-id', $StrategyId)
}
if ($Channel -ne 'NodeImage') {
    $argsList += @('--node-image-selection', 'Consistent')
}
if ($Channel -eq 'TargetKubernetesVersion') {
    $argsList += @('--target-kubernetes-version', (Get-OrDefault $env:TARGET_MINOR '1.35'))
}

az fleet autoupgradeprofile create @argsList -o none
Write-Host "Auto-upgrade profile '$AUTOUPGRADE_PROFILE' created."

Write-Host @"

Auto-upgrade fires when AKS publishes a matching new version - that can take days
or weeks. To generate an update run on demand from this profile right now:

  az fleet autoupgradeprofile generate-update-run ``
    --resource-group $RESOURCE_GROUP ``
    --fleet-name $FLEET ``
    --auto-upgrade-profile-name $AUTOUPGRADE_PROFILE

The generated run is created but NOT auto-started - review it, then:
  az fleet updaterun start -g $RESOURCE_GROUP -f $FLEET -n <generated-run-name>
"@
