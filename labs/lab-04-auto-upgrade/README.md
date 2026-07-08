# Lab 04 — Auto-upgrade profiles

So far you started every run by hand. An **auto-upgrade profile** makes Fleet Manager create and
start runs **automatically** when AKS ships a new version — and it can follow the staged strategy
from Lab 02.

**Estimated time:** ~15 min  ·  **Difficulty:** Intermediate

---

## 🎯 Objectives

- Create a **Stable**-channel auto-upgrade profile
- Bind it to the **staged strategy** so auto runs are dev → staging → prod
- Generate an update run **on demand** for the demo

---

## Prerequisites

- [Lab 02](../lab-02-staged-strategy/README.md) complete (the `ring-dev-staging-prod` strategy exists)

---

## Fast path

```bash
source scripts/00-variables.sh
bash scripts/05-auto-upgrade-profile.sh           # CHANNEL defaults to Stable
```

---

## Manual path

### 1. Get the strategy ID (to make auto runs staged)

```bash
source scripts/00-variables.sh
ensure_context
STRATEGY_ID=$(az fleet updatestrategy show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$STRATEGY_NAME" --query id -o tsv)
echo "$STRATEGY_ID"
```

### 2. Create the profile (Stable, staged, consistent node image)

```bash
az fleet autoupgradeprofile create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" \
  --name "$AUTOUPGRADE_PROFILE" \
  --channel Stable \
  --update-strategy-id "$STRATEGY_ID" \
  --node-image-selection Consistent
```

| Channel | Tracks | Good for |
|---------|--------|----------|
| `Stable` | N-1 (one behind latest) | Production |
| `Rapid` | N (latest) | Dev/test |
| `TargetKubernetesVersion` | latest patch of a pinned minor | Change-controlled shops |
| `NodeImage` | weekly node image | OS patching only |

### 3. Trigger a run on demand

A real release can be days away. Generate one now to see the mechanism:

```bash
az fleet autoupgradeprofile generate-update-run \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" \
  --auto-upgrade-profile-name "$AUTOUPGRADE_PROFILE"

# The generated run is created but NOT auto-started. Find and start it:
az fleet updaterun list -g "$RESOURCE_GROUP" -f "$FLEET" -o table
az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n "<generated-run-name>"
```

> If clusters are already current for the Stable channel, `generate-update-run` may report there's
> nothing to do — that's expected in a lab where you just upgraded.

---

## ✅ Verify

```bash
az fleet autoupgradeprofile list -g "$RESOURCE_GROUP" -f "$FLEET" -o table
az fleet autoupgradeprofile show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$AUTOUPGRADE_PROFILE" -o jsonc
```

The profile should exist, show channel `Stable`, and reference your strategy.

---

## Disable / re-enable

```bash
# Disable (stop triggering) by re-creating with --disabled
az fleet autoupgradeprofile create -g "$RESOURCE_GROUP" -f "$FLEET" -n "$AUTOUPGRADE_PROFILE" \
  --channel Stable --disabled

# Re-enable: same name, WITHOUT --disabled
az fleet autoupgradeprofile create -g "$RESOURCE_GROUP" -f "$FLEET" -n "$AUTOUPGRADE_PROFILE" \
  --channel Stable --update-strategy-id "$STRATEGY_ID" --node-image-selection Consistent
```

---

## Completion checklist

- [ ] Stable auto-upgrade profile created
- [ ] Bound to the staged strategy
- [ ] Generated an on-demand run (or confirmed nothing to do)

## 🤔 Discussion

1. Why can't auto-upgrade jump two minor versions at once?
2. How do auto runs interact with AKS planned maintenance windows?
3. What's the production pattern: manual runs, auto-upgrade, or both?

➡️ Next (bonus): [Lab 05 — Approval gates](../lab-05-approval-gates/README.md)
