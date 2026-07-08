# =============================================================================
# 00-variables.ps1 — central configuration (PowerShell) for the Fleet lab.
# Dot-source from the other scripts:  . "$PSScriptRoot\00-variables.ps1"
# Override any value by setting the matching environment variable first, e.g.:
#   $env:LOCATION = 'westus3'
# =============================================================================

function Get-OrDefault($value, $default) {
    if ([string]::IsNullOrWhiteSpace($value)) { $default } else { $value }
}

# --- Azure context -----------------------------------------------------------
$global:SUBSCRIPTION_ID = Get-OrDefault $env:SUBSCRIPTION_ID ''
$global:LOCATION        = Get-OrDefault $env:LOCATION 'eastus2'
$global:RESOURCE_GROUP  = Get-OrDefault $env:RESOURCE_GROUP 'rg-fleet-upgrade-lab'

# --- Fleet -------------------------------------------------------------------
$global:FLEET = Get-OrDefault $env:FLEET 'fleet-upgrade-lab'

# --- Member AKS clusters -----------------------------------------------------
$global:CLUSTER_DEV     = Get-OrDefault $env:CLUSTER_DEV 'aks-dev'
$global:CLUSTER_STAGING = Get-OrDefault $env:CLUSTER_STAGING 'aks-staging'
$global:CLUSTER_PROD    = Get-OrDefault $env:CLUSTER_PROD 'aks-prod'

# Update-group names — MUST match the group names in config/stages/*.json
$global:GROUP_DEV     = Get-OrDefault $env:GROUP_DEV 'dev'
$global:GROUP_STAGING = Get-OrDefault $env:GROUP_STAGING 'staging'
$global:GROUP_PROD    = Get-OrDefault $env:GROUP_PROD 'prod'

$global:NODE_COUNT   = Get-OrDefault $env:NODE_COUNT '1'
$global:NODE_VM_SIZE = Get-OrDefault $env:NODE_VM_SIZE 'Standard_DS2_v2'
$global:AKS_TIER     = Get-OrDefault $env:AKS_TIER 'free'

# --- Kubernetes versions (empty = auto-detect: N-2 -> N-1 -> N) --------------
$global:INITIAL_K8S_VERSION      = Get-OrDefault $env:INITIAL_K8S_VERSION ''
$global:INTERMEDIATE_K8S_VERSION = Get-OrDefault $env:INTERMEDIATE_K8S_VERSION ''
$global:TARGET_K8S_VERSION       = Get-OrDefault $env:TARGET_K8S_VERSION ''

# --- Update artifact names ---------------------------------------------------
$global:STRATEGY_NAME       = Get-OrDefault $env:STRATEGY_NAME 'ring-dev-staging-prod'
$global:AUTOUPGRADE_PROFILE = Get-OrDefault $env:AUTOUPGRADE_PROFILE 'stable-autoupgrade'

$global:TAG_KEY   = 'lab'
$global:TAG_VALUE = 'fleet-upgrade'

# =============================================================================
# Helpers
# =============================================================================
function Write-Banner([string]$Message) {
    Write-Host ""
    Write-Host "=============================================================="
    Write-Host "  $Message"
    Write-Host "=============================================================="
}

function Get-ClusterId([string]$Name) {
    "/subscriptions/$SUBSCRIPTION_ID/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.ContainerService/managedClusters/$Name"
}

function Get-LatestPatch([string]$Minor) {
    $out = az aks get-versions --location $LOCATION --query "values[?version=='$Minor']|[0].patchVersions | keys(@)" -o tsv 2>$null
    if (-not $out) { return $null }
    ($out -split "\s+" | Where-Object { $_ } | Sort-Object { [version]$_ } | Select-Object -Last 1)
}

function Set-LabVersions {
    $defaultMinor = az aks get-versions --location $LOCATION --query "values[?isDefault].version | [0]" -o tsv 2>$null
    if (-not $defaultMinor) {
        $defaultMinor = (az aks get-versions --location $LOCATION --query "values[].version" -o tsv 2>$null) `
            -split "\s+" | Where-Object { $_ } | Sort-Object { [version]$_ } | Select-Object -Last 1
    }
    $parts = $defaultMinor.Split('.')
    $major = [int]$parts[0]; $num = [int]$parts[1]
    if (-not $TARGET_K8S_VERSION)       { $global:TARGET_K8S_VERSION       = Get-LatestPatch "$major.$num" }
    if (-not $INTERMEDIATE_K8S_VERSION) { $global:INTERMEDIATE_K8S_VERSION = Get-LatestPatch "$major.$($num-1)" }
    if (-not $INITIAL_K8S_VERSION)      { $global:INITIAL_K8S_VERSION      = Get-LatestPatch "$major.$($num-2)" }
}

function Confirm-Context {
    az account show 1>$null 2>$null
    if ($LASTEXITCODE -ne 0) { throw "Not logged in to Azure. Run 'az login' first." }
    if (-not $SUBSCRIPTION_ID) {
        $global:SUBSCRIPTION_ID = az account show --query id -o tsv
    } else {
        az account set --subscription $SUBSCRIPTION_ID | Out-Null
    }
    az extension show --name fleet 1>$null 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Installing 'fleet' extension..."
        az extension add --name fleet --only-show-errors | Out-Null
    }
}

function Wait-UpdateRun([string]$Run) {
    $timeout  = [int](Get-OrDefault $env:POLL_TIMEOUT '1800')
    $interval = [int](Get-OrDefault $env:POLL_INTERVAL '30')
    $elapsed  = 0
    Write-Host "Watching run '$Run' (every ${interval}s, up to ${timeout}s). Ctrl-C to stop."
    while ($elapsed -lt $timeout) {
        $state = az fleet updaterun show -g $RESOURCE_GROUP -f $FLEET -n $Run --query "status.state" -o tsv 2>$null
        $shown = if ($state) { $state } else { '<pending>' }
        Write-Host ("  [{0,6}s] {1} = {2}" -f $elapsed, $Run, $shown)
        if ($state -in @('Completed', 'Failed', 'Stopped', 'Skipped')) {
            Write-Host "  Run reached terminal state: $state"; return
        }
        Start-Sleep -Seconds $interval
        $elapsed += $interval
    }
    Write-Host "  Still running after ${timeout}s — check later with 90-status.ps1"
}
