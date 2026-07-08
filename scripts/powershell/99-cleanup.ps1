# =============================================================================
# 99-cleanup.ps1 — deletes the entire lab resource group (fleet + all clusters).
# Set $env:FORCE = '1' to skip the confirmation prompt.
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context

Write-Banner "Cleanup - delete resource group '$RESOURCE_GROUP'"
Write-Host "This permanently deletes the fleet, all 3 AKS clusters, and everything else"
Write-Host "in resource group '$RESOURCE_GROUP'."

if ($env:FORCE -ne '1') {
    $confirm = Read-Host "Type the resource group name to confirm"
    if ($confirm -ne $RESOURCE_GROUP) {
        Write-Host "Names did not match. Aborted."
        exit 1
    }
}

az group delete --name $RESOURCE_GROUP --yes --no-wait
Write-Host "Deletion started in the background."
Write-Host "Check progress with:  az group show -n $RESOURCE_GROUP --query properties.provisioningState -o tsv"
