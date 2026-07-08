# 00 — Prerequisites

This lab creates real Azure resources. Complete the setup below once before starting.

---

## 1. Tools

| Tool | Minimum version | Why |
|------|-----------------|-----|
| **Azure CLI** | 2.82+ | Fleet + AKS management |
| **`fleet` CLI extension** | 1.8.3+ (validated on 1.10.1) | `az fleet ...` commands |
| **kubectl** | 1.27+ | Only for the optional workload steps |
| **jq** | any | Only for the bash gate-approval helper |
| **PowerShell 7** | 7.2+ | Only if you use the `scripts/powershell` mirror |

### The easy path: Azure Cloud Shell (Bash)

[Azure Cloud Shell](https://shell.azure.com) already has `az`, `kubectl`, and `jq`, and you are
already logged in. You only add the fleet extension:

```bash
az extension add --name fleet
az extension update --name fleet   # if already installed
az version
az extension show --name fleet --query version -o tsv
```

### Local Windows (PowerShell)

```powershell
# Azure CLI (if not installed)
winget install --exact --id Microsoft.AzureCLI

# Fleet extension
az extension add --name fleet
az login
```

Then use the PowerShell scripts, for example:

```powershell
cd aks-fleet-manager-lab
./scripts/powershell/01-provision-fleet-and-members.ps1
```

> The **lab guides** (`labs/`) show commands in Bash. On Windows you can run those exact
> commands in **Git Bash** or **WSL**, or use the equivalent `scripts/powershell/*.ps1`.

---

## 2. Azure login and subscription

```bash
az login
az account set --subscription "<your-subscription-name-or-id>"
az account show -o table
```

Register the AKS resource provider (once per subscription):

```bash
az provider register --namespace Microsoft.ContainerService --wait
```

---

## 3. Permissions

To run the whole lab you need, at the subscription or resource-group scope:

- **Contributor** (to create the resource group and AKS clusters), and
- **Azure Kubernetes Fleet Manager Contributor** (to create the fleet, members, strategies,
  runs, and auto-upgrade profiles).

See [06-rbac.md](./06-rbac.md) for the exact roles and how to delegate "who may upgrade".

---

## 4. Cost expectations

| Resource | Quantity | Notes |
|----------|----------|-------|
| Fleet Manager (hubless) | 1 | **No charge** for the fleet resource |
| AKS control plane (Free tier) | 3 | No SLA charge on Free tier |
| Linux node (`Standard_DS2_v2`) | 3 (1 per cluster) | Main cost — standard VM + disk rates |
| Load balancer / disks | a few | Minor |

Keep the lab short and **delete the resource group when done**:

```bash
bash scripts/99-cleanup.sh          # or: ./scripts/powershell/99-cleanup.ps1
```

---

## 5. Get the lab

```bash
git clone https://github.com/<your-org>/aks-fleet-manager-lab.git
cd aks-fleet-manager-lab
```

Review and, if you like, edit the defaults (region, names, versions) in
[`scripts/00-variables.sh`](../scripts/00-variables.sh) (Bash) or
[`scripts/powershell/00-variables.ps1`](../scripts/powershell/00-variables.ps1) (PowerShell).

➡️ Next: [01 — Fleet Manager concepts](./01-fleet-manager-concepts.md)
