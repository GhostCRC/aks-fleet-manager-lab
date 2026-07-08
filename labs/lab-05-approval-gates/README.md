# Lab 05 — Approval gates (bonus)

Sometimes you want a **human to say "go"** before production upgrades. Fleet Manager supports
**approval gates** on stages and groups: the run pauses in `Pending` until someone approves.

> ⚠️ Gates (`az fleet gate`) are a **preview** capability. Commands may change.

**Estimated time:** ~15 min  ·  **Difficulty:** Advanced

---

## 🎯 Objectives

- Define a strategy with an **approval gate** after the canary stage
- Start a run and watch it **pause** for approval
- **Approve** the gate to release production

---

## Prerequisites

- [Lab 02](../lab-02-staged-strategy/README.md) complete (fleet + members with update groups)

---

## The gated stages file

[`config/stages/canary-with-gates.json`](../../config/stages/canary-with-gates.json):

```json
{
  "stages": [
    {
      "name": "canary",
      "groups": [ { "name": "dev" } ],
      "afterGates": [
        { "displayName": "Approve canary results before upgrading production", "type": "Approval" }
      ],
      "afterStageWaitInSeconds": 60
    },
    {
      "name": "production",
      "groups": [ { "name": "staging" }, { "name": "prod" } ]
    }
  ]
}
```

The **canary** stage upgrades dev, then an **afterGate** blocks until approved. Only then does the
**production** stage (staging + prod) run.

---

## Steps

### 1. Create the gated strategy and a run

```bash
source scripts/00-variables.sh
ensure_context
GATED_STRATEGY="canary-gated"
RUN_NAME="run-gated-$(date +%H%M)"

az fleet updatestrategy create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" \
  --name "$GATED_STRATEGY" \
  --stages config/stages/canary-with-gates.json

az fleet updaterun create \
  --resource-group "$RESOURCE_GROUP" --fleet-name "$FLEET" --name "$RUN_NAME" \
  --upgrade-type NodeImageOnly \
  --node-image-selection Consistent \
  --update-strategy-name "$GATED_STRATEGY"

az fleet updaterun start -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME"
```

> We use `NodeImageOnly` so the lab works even though clusters are already on the latest
> Kubernetes version. The gate still blocks progression from canary to production.

### 2. Watch it pause at the gate

```bash
az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" \
  --query "status.stages[].{stage:name,state:status.state}" -o table
```

When the **canary** stage finishes, the run sits in `Pending` at the afterGate.

### 3. Find the pending gate

```bash
# Preview 'gate' commands (simplest)
az fleet gate list -g "$RESOURCE_GROUP" -f "$FLEET" -o table

GATE_ID=$(az fleet gate list -g "$RESOURCE_GROUP" -f "$FLEET" \
  --query "[?status.state=='Pending'].name | [0]" -o tsv)
echo "Pending gate: $GATE_ID"
```

Alternative (no preview gate commands) — read gates from the run status:

```bash
az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" \
  | jq '.status.stages[] | (.beforeGates + .afterGates)[]? | select(.status.state=="Pending")'
```

### 4. Approve — release production

```bash
az fleet gate approve -g "$RESOURCE_GROUP" -f "$FLEET" --gate-name "$GATE_ID"
```

The run resumes and the **production** stage (staging + prod) proceeds.

---

## ✅ Verify

```bash
az fleet updaterun show -g "$RESOURCE_GROUP" -f "$FLEET" -n "$RUN_NAME" \
  --query "status.stages[].{stage:name,state:status.state}" -o table
```

The `canary` and `production` stages should both reach `Completed` after approval.

---

## Cleanup (optional)

```bash
az fleet updatestrategy delete -g "$RESOURCE_GROUP" -f "$FLEET" -n canary-gated --yes
```

---

## Completion checklist

- [ ] Gated strategy created
- [ ] Run paused at the approval gate (`Pending`)
- [ ] Gate approved
- [ ] Production stage completed after approval

## 🤔 Discussion

1. Where else can gates go besides after a stage? (Hint: `beforeGates`, and group-level gates.)
2. How would you wire gate approval into a ticket/change-management workflow?
3. When is an automatic `afterStageWaitInSeconds` enough vs. a manual gate?

➡️ Done! Return to the [README](../../README.md), or clean up with `bash scripts/99-cleanup.sh`.
