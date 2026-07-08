# Lab 00 — Provision the fleet

Create a hubless Fleet Manager and three member AKS clusters (dev, staging, prod) on an older
Kubernetes version, ready to upgrade in the later labs.

**Estimated time:** ~25 min (mostly cluster creation)  ·  **Difficulty:** Beginner

---

## 🎯 Objectives

- Create a resource group and a **hubless** fleet (free, no hub cluster)
- Create **3 AKS clusters** on version **N-2**
- Join each cluster to the fleet as a **member** with an **update group** (`dev`/`staging`/`prod`)

---

## Prerequisites

- Completed [docs/00-prerequisites.md](../../docs/00-prerequisites.md) (tools, login, fleet extension)

---

## Fast path

```bash
source scripts/00-variables.sh
bash scripts/01-provision-fleet-and-members.sh
```

This creates everything and prints a member table at the end. Skip to **Verify**.

---

## Manual path

### 1. Variables and versions

```bash
source scripts/00-variables.sh
ensure_context
detect_versions
echo "Region $LOCATION  |  start $INITIAL_K8S_VERSION  |  path -> $INTERMEDIATE_K8S_VERSION -> $TARGET_K8S_VERSION"
```

### 2. Resource group

```bash
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" -o table
```

### 3. Three AKS clusters (N-2), created in parallel

```bash
for pair in "$CLUSTER_DEV:$GROUP_DEV" "$CLUSTER_STAGING:$GROUP_STAGING" "$CLUSTER_PROD:$GROUP_PROD"; do
  name="${pair%%:*}"; grp="${pair##*:}"
  az aks create \
    --resource-group "$RESOURCE_GROUP" --name "$name" --location "$LOCATION" \
    --kubernetes-version "$INITIAL_K8S_VERSION" \
    --node-count "$NODE_COUNT" --node-vm-size "$NODE_VM_SIZE" --tier "$AKS_TIER" \
    --no-ssh-key --tags "lab=fleet-upgrade" "env=$grp" --no-wait
done

# Wait for all three to finish
for name in "$CLUSTER_DEV" "$CLUSTER_STAGING" "$CLUSTER_PROD"; do
  az aks wait -g "$RESOURCE_GROUP" -n "$name" --created --interval 30 --timeout 1800
done
```

### 4. Create the hubless fleet

```bash
az fleet create \
  --resource-group "$RESOURCE_GROUP" --name "$FLEET" --location "$LOCATION" \
  --enable-managed-identity -o table
```

> No `--enable-hub` → a **hubless** fleet: free, and all we need for upgrades.

### 5. Join clusters as members with update groups

```bash
for pair in "$CLUSTER_DEV:$GROUP_DEV" "$CLUSTER_STAGING:$GROUP_STAGING" "$CLUSTER_PROD:$GROUP_PROD"; do
  name="${pair%%:*}"; grp="${pair##*:}"
  az fleet member create \
    --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$name" \
    --member-cluster-id "$(cluster_id "$name")" \
    --update-group "$grp" -o none
done
```

---

## ✅ Verify

```bash
# Members and their update groups
az fleet member list -g "$RESOURCE_GROUP" -f "$FLEET" -o table

# Cluster versions (all should be the N-2 version)
bash scripts/90-status.sh
```

Expected: three members (`aks-dev`, `aks-staging`, `aks-prod`), each in its group, all on the
starting Kubernetes version.

---

## Completion checklist

- [ ] Resource group created
- [ ] Three AKS clusters `Succeeded` on the N-2 version
- [ ] Hubless fleet created
- [ ] All three clusters joined with update groups `dev` / `staging` / `prod`

## 🤔 Discussion

1. Why is a hubless fleet enough for upgrades? When would you add a hub?
2. What does the **update group** on a member control?
3. Where would you plug in AKS **planned maintenance windows**?

➡️ Next: [Lab 01 — Manual update run](../lab-01-manual-update-run/README.md)
