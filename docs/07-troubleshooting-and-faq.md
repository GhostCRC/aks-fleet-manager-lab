# 07 — Troubleshooting & FAQ

## Common issues

### `az: 'fleet' is not in the 'az' command group`
The extension isn't installed. Fix:
```bash
az extension add --name fleet
az extension update --name fleet
```

### Update run fails immediately with a version error
The target version may be a **more-than-one-minor jump** or not available in the region.
```bash
# List versions available in your region
az aks get-versions --location "$LOCATION" -o table

# See what a specific cluster can upgrade to
az aks get-upgrades -g "$RESOURCE_GROUP" -n aks-dev -o table
```
AKS allows **one minor version per hop** — that's why this lab goes N-2 → N-1 → N.

### A cluster in the run is stuck in `Pending`
The member likely has a **planned maintenance window** that isn't open yet, or the target
version/image isn't in that cluster's region yet. Runs honor maintenance windows. Check the
cluster's `maintenanceconfiguration`.

### `NodeImageOnly` run says there's nothing to do
The clusters are already on the latest node image for their region. Wait for the next weekly
image, or use `--node-image-selection Latest`.

### Run failed on one cluster — what now?
Other in-flight upgrades finish, then the run goes `Failed`. Fix the cluster, then **resume**:
```bash
az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n <run-name>
```
It resumes from the **last unprocessed** cluster.

### Auto-upgrade profile created but nothing happens
That's expected until AKS publishes a matching release. Force one for a demo:
```bash
az fleet autoupgradeprofile generate-update-run -g "$RESOURCE_GROUP" -f "$FLEET" \
  --auto-upgrade-profile-name stable-autoupgrade
```

### `RoleAssignmentExists` / permission denied creating fleet resources
You need **Azure Kubernetes Fleet Manager Contributor** at the fleet scope — see
[06-rbac.md](./06-rbac.md).

---

## FAQ

**Do I need a hub cluster to upgrade clusters?**
No. Update orchestration and auto-upgrade work on a **hubless** fleet, which is free.

**Can Fleet Manager downgrade a cluster?**
No. Kubernetes does not support downgrades. Test in dev/staging first (that's the point of the
staged strategy).

**Can I pick the exact node image version?**
No — only `Latest` or `Consistent`. Fleet Manager resolves the actual image.

**Does an update run cause downtime?**
Upgrades are rolling (cordon/drain with surge). Protect workloads with multiple replicas, a
**PodDisruptionBudget**, and spread across nodes — see
[`manifests/sample-workload.yaml`](../manifests/sample-workload.yaml).

**Can I upgrade only some clusters?**
Yes — put them in an update group and target that group via a stage, or `skip` the others in a
run.

**Does this work with Arc-enabled Kubernetes?**
Not for upgrades — update runs support **AKS members only**.

**How do maintenance windows interact with runs?**
Runs respect each member's AKS planned maintenance window; a member waits (`Pending`) until its
window is open.

---

## Cleanup

Delete everything the lab created:

```bash
# Bash
bash scripts/99-cleanup.sh

# PowerShell
./scripts/powershell/99-cleanup.ps1

# Or directly
az group delete --name rg-fleet-upgrade-lab --yes --no-wait
```

Verify:
```bash
az group show -n rg-fleet-upgrade-lab --query properties.provisioningState -o tsv
```

---

## Cost reminder

The fleet is free; the **three node VMs** are the cost. Don't leave the lab running — the
cleanup above removes all billable resources.

⬅️ Back to [README](../README.md)
