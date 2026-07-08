# Lab 02 — Staged rollout strategy (dev → staging → prod)

Lab 01 upgraded clusters in an arbitrary order. Now do it the **production** way: a reusable
**update strategy** that upgrades **dev first, soaks, then staging, soaks, then prod**.

**Estimated time:** ~30 min  ·  **Difficulty:** Intermediate

---

## 🎯 Objectives

- Create a reusable **update strategy** from a stages file
- Run a **staged** Full upgrade **N-1 → N** in the order dev → staging → prod
- Observe the **soak wait** between stages

---

## Prerequisites

- [Lab 01](../lab-01-manual-update-run/README.md) complete (clusters on N-1)

---

## The stages file

[`config/stages/staged-strategy.json`](../../config/stages/staged-strategy.json):

```json
{
  "stages": [
    { "name": "dev",     "groups": [ { "name": "dev" } ],     "afterStageWaitInSeconds": 120 },
    { "name": "staging", "groups": [ { "name": "staging" } ], "afterStageWaitInSeconds": 120 },
    { "name": "prod",    "groups": [ { "name": "prod" } ] }
  ]
}
```

The `name` of each group must match the **update group** you assigned to each member in Lab 00.

---

## Fast path

```bash
source scripts/00-variables.sh
bash scripts/03-staged-strategy-run.sh        # target defaults to N (TARGET)
```

---

## Manual path

### 1. Create the reusable strategy

```bash
source scripts/00-variables.sh
ensure_context
detect_versions

az fleet updatestrategy create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" \
  --name "$STRATEGY_NAME" \
  --stages config/stages/staged-strategy.json
```

### 2. Create a run bound to the strategy

```bash
RUN_NAME="run-staged-$(echo "$TARGET_K8S_VERSION" | tr '.' '-')"

az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$RUN_NAME" \
  --upgrade-type Full \
  --kubernetes-version "$TARGET_K8S_VERSION" \
  --node-image-selection Latest \
  --update-strategy-name "$STRATEGY_NAME"
```

### 3. Start and watch the stages

```bash
az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME"

# Watch the stage/group/member breakdown
watch -n 20 "az fleet updaterun show -g $RESOURCE_GROUP -f $FLEET -n $RUN_NAME --query 'status.stages[].{stage:name,state:status.state}' -o table"
```

You should see **dev** go `Running → Completed`, a ~2-minute **wait**, then **staging**, another
wait, then **prod**.

---

## Reuse the strategy

The strategy is an independent resource — future runs and auto-upgrade profiles can reference it
by name (`--update-strategy-name`) or ID, so you define the dev→staging→prod policy **once**.

```bash
az fleet updatestrategy show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$STRATEGY_NAME" -o jsonc
```

---

## ✅ Verify

```bash
bash scripts/90-status.sh
```

All three clusters should now be on the **N** (TARGET) version, upgraded strictly in
dev → staging → prod order.

---

## Completion checklist

- [ ] Strategy created from the stages file
- [ ] Staged run created with `--update-strategy-name`
- [ ] Observed the soak wait between stages
- [ ] All clusters on the TARGET version, in order

## 🤔 Discussion

1. Why upgrade dev before prod? What does `afterStageWaitInSeconds` buy you?
2. How would you add a second cluster to the `prod` group? (Hint: `az fleet member update --update-group`.)
3. When would you use `maxConcurrency` on a stage or group?

➡️ Next: [Lab 03 — Node image upgrade](../lab-03-node-image-upgrade/README.md)
