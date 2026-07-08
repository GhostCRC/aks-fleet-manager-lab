# =============================================================================
# 01-provision-fleet-and-members.ps1
# Creates: resource group, 3 member AKS clusters (older version), a hubless
# fleet, and joins the clusters as members with dev/staging/prod update groups.
# =============================================================================
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\00-variables.ps1"

Confirm-Context
Set-LabVersions

Write-Banner "Provisioning the AKS Fleet Manager upgrade lab"
Write-Host @"
Subscription  : $SUBSCRIPTION_ID
Location      : $LOCATION
Resource group: $RESOURCE_GROUP
Fleet         : $FLEET  (hubless - no cost)
Clusters      : $CLUSTER_DEV (dev), $CLUSTER_STAGING (staging), $CLUSTER_PROD (prod)
Start version : $INITIAL_K8S_VERSION
Upgrade path  : $INITIAL_K8S_VERSION -> $INTERMEDIATE_K8S_VERSION -> $TARGET_K8S_VERSION
Node pool     : $NODE_COUNT x $NODE_VM_SIZE  (tier: $AKS_TIER)
"@

$members = @(
    @{ Name = $CLUSTER_DEV;     Group = $GROUP_DEV },
    @{ Name = $CLUSTER_STAGING; Group = $GROUP_STAGING },
    @{ Name = $CLUSTER_PROD;    Group = $GROUP_PROD }
)

Write-Banner "1/4  Resource group + provider registration"
az provider register --namespace Microsoft.ContainerService --wait | Out-Null
az group create --name $RESOURCE_GROUP --location $LOCATION --tags "$TAG_KEY=$TAG_VALUE" -o none
Write-Host "Resource group '$RESOURCE_GROUP' ready."

Write-Banner "2/4  Creating 3 AKS clusters @ $INITIAL_K8S_VERSION (in parallel)"
foreach ($m in $members) {
    Write-Host "  -> creating $($m.Name) (update group: $($m.Group))"
    az aks create `
        --resource-group $RESOURCE_GROUP `
        --name $m.Name `
        --location $LOCATION `
        --kubernetes-version $INITIAL_K8S_VERSION `
        --node-count $NODE_COUNT `
        --node-vm-size $NODE_VM_SIZE `
        --tier $AKS_TIER `
        --no-ssh-key `
        --tags "$TAG_KEY=$TAG_VALUE" "env=$($m.Group)" `
        --no-wait
}

Write-Host "Waiting for all clusters to finish provisioning (this can take ~10 min)..."
foreach ($m in $members) {
    az aks wait --resource-group $RESOURCE_GROUP --name $m.Name --created --interval 30 --timeout 1800
    Write-Host "  OK  $($m.Name) ready"
}

Write-Banner "3/4  Creating hubless fleet '$FLEET'"
az fleet create `
    --resource-group $RESOURCE_GROUP `
    --name $FLEET `
    --location $LOCATION `
    --enable-managed-identity `
    --tags "$TAG_KEY=$TAG_VALUE" -o none
Write-Host "Fleet '$FLEET' created (no hub cluster - update orchestration only)."

Write-Banner "4/4  Joining clusters to the fleet as members"
foreach ($m in $members) {
    Write-Host "  -> joining $($m.Name) to update group '$($m.Group)'"
    az fleet member create `
        --resource-group $RESOURCE_GROUP `
        --fleet-name $FLEET `
        --name $m.Name `
        --member-cluster-id (Get-ClusterId $m.Name) `
        --update-group $m.Group -o none
}

Write-Banner "Done - fleet provisioned"
az fleet member list --resource-group $RESOURCE_GROUP --fleet-name $FLEET -o table
Write-Host @"

Next steps:
  ./02-manual-update-run.ps1     # one-by-one upgrade to $INTERMEDIATE_K8S_VERSION
  ./03-staged-strategy-run.ps1   # staged upgrade to $TARGET_K8S_VERSION
  ./90-status.ps1                # inspect fleet state at any time
"@
