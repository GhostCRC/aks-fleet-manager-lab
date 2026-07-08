# Lab 03 — Node image upgrade

Kubernetes version upgrades are only half the story. Node **OS images** ship security patches
and kernel updates on a weekly cadence. Here you patch node images **fleet-wide** without
changing the Kubernetes version, and pin every cluster to the **same** image with `Consistent`.

**Estimated time:** ~15 min  ·  **Difficulty:** Intermediate

---

## 🎯 Objectives

- Run an update with `--upgrade-type NodeImageOnly`
- Use `--node-image-selection Consistent` so all clusters land on one image version
- Understand `Latest` vs `Consistent`

---

## Prerequisites

- [Lab 02](../lab-02-staged-strategy/README.md) complete (clusters on the TARGET version)

---

## `Latest` vs `Consistent`

| Selection | Result | Use when |
|-----------|--------|----------|
| `Latest` | Each cluster gets the newest image **in its own region** when its turn comes | You want the freshest patches |
| `Consistent` | One image version available in **all** regions is applied to **every** cluster | You want identical images across the fleet |

---

## Fast path

```bash
source scripts/00-variables.sh
bash scripts/04-node-image-update.sh              # NODE_IMAGE_SELECTION defaults to Consistent
```

---

## Manual path

```bash
source scripts/00-variables.sh
ensure_context
RUN_NAME="run-nodeimage-$(date +%Y%m%d%H%M)"

az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$RUN_NAME" \
  --upgrade-type NodeImageOnly \
  --node-image-selection Consistent

az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME"

az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" --query status -o jsonc
```

> **Nothing to upgrade?** If the clusters already run the latest node image for their region, the
> run completes with no node changes. That's expected — try again after the next weekly image, or
> use `--node-image-selection Latest`.

---

## ✅ Verify

Compare node image versions before/after across clusters:

```bash
for c in "$CLUSTER_DEV" "$CLUSTER_STAGING" "$CLUSTER_PROD"; do
  echo "== $c =="
  az aks nodepool list -g "$RESOURCE_GROUP" --cluster-name "$c" \
    --query "[].{pool:name, nodeImage:nodeImageVersion}" -o table
done
```

With `Consistent`, the `nodeImage` values should match across all three clusters.

---

## Completion checklist

- [ ] `NodeImageOnly` run created and started
- [ ] Used `Consistent` selection
- [ ] Node image versions align across clusters (or confirmed already current)

## 🤔 Discussion

1. Why separate node image upgrades from Kubernetes version upgrades?
2. What does the **90-day image validity** rule mean for a long, paused run?
3. When is `Latest` preferable to `Consistent`?

➡️ Next: [Lab 04 — Auto-upgrade profiles](../lab-04-auto-upgrade/README.md)
