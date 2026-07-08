# Lab 01 — Manual update run (one by one)

Upgrade **every** cluster in the fleet to the next minor version with a **single update run** —
the "aha" moment: one command instead of three manual cluster upgrades.

**Estimated time:** ~20 min  ·  **Difficulty:** Beginner

---

## 🎯 Objectives

- Create and start an **update run** with `--upgrade-type Full`
- Upgrade all members **one by one** (no stages) from **N-2 → N-1**
- Watch run state transition to `Completed`

---

## Prerequisites

- [Lab 00](../lab-00-provision-fleet/README.md) complete (fleet + 3 members on N-2)

---

## Fast path

```bash
source scripts/00-variables.sh
bash scripts/02-manual-update-run.sh          # target defaults to N-1 (INTERMEDIATE)
```

---

## Manual path

### 1. Pick the target (one minor up)

```bash
source scripts/00-variables.sh
ensure_context
detect_versions
echo "Upgrading fleet to $INTERMEDIATE_K8S_VERSION"
RUN_NAME="run-onebyone-$(echo "$INTERMEDIATE_K8S_VERSION" | tr '.' '-')"
```

### 2. Create the update run

```bash
az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$RUN_NAME" \
  --upgrade-type Full \
  --kubernetes-version "$INTERMEDIATE_K8S_VERSION" \
  --node-image-selection Latest
```

> `Full` = control plane **and** node pools (incl. node image). No stages/strategy means members
> are processed **one by one**.

### 3. Start it

```bash
az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME"
```

### 4. Watch progress

```bash
# High-level state
az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" \
  --query "status.state" -o tsv

# Full per-cluster status
az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" \
  --query status -o jsonc

# Or the dashboard
bash scripts/90-status.sh
```

---

## (Optional) Prove zero downtime

Before starting the run, deploy the sample app to a cluster and watch it stay available:

```bash
az aks get-credentials -g "$RESOURCE_GROUP" -n "$CLUSTER_DEV" --overwrite-existing
kubectl apply -f manifests/sample-workload.yaml
kubectl -n fleet-demo rollout status deploy/whoami
kubectl -n fleet-demo get pods -w      # watch during the upgrade
```

The Deployment uses `maxUnavailable: 0`, a PodDisruptionBudget, and topology spread, so pods stay
served while the node is surged, cordoned, and drained.

---

## ✅ Verify

```bash
bash scripts/90-status.sh
```

Every cluster should now report the **N-1** version, and the run state should be `Completed`.

---

## Completion checklist

- [ ] Update run created with `--upgrade-type Full`
- [ ] Run reached `Completed`
- [ ] All three clusters on the N-1 version

## 🤔 Discussion

1. What's the difference between `Full`, `ControlPlaneOnly`, and `NodeImageOnly`?
2. In what order were the clusters upgraded here? Was prod protected?
3. What would happen to the run if one cluster failed mid-upgrade?

➡️ Next: [Lab 02 — Staged rollout strategy](../lab-02-staged-strategy/README.md)
