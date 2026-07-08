# 03 — Update orchestration deep dive

This is the reference for how Fleet Manager upgrades clusters, with the exact CLI flags used in
the labs. All commands are validated against the `fleet` extension **1.10.1**.

Source: [Update orchestration concepts](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/concepts-update-orchestration)
· [`az fleet updaterun`](https://learn.microsoft.com/en-us/cli/azure/fleet/updaterun)
· [`az fleet updatestrategy`](https://learn.microsoft.com/en-us/cli/azure/fleet/updatestrategy)

---

## What an update run can upgrade

`--upgrade-type` controls the scope:

| `--upgrade-type` | Kubernetes control plane | Node pools (K8s) | Node OS image |
|------------------|:------------------------:|:----------------:|:-------------:|
| `Full` | ✅ | ✅ | ✅ |
| `ControlPlaneOnly` | ✅ | ❌ | ❌ |
| `NodeImageOnly` | ❌ | ❌ | ✅ |

- You **specify the target Kubernetes version** (`--kubernetes-version 1.35.5`) for `Full` and
  `ControlPlaneOnly`.
- You **cannot pick an exact node image**; Fleet Manager selects it based on
  `--node-image-selection`.

### Node image selection

| Value | Behavior |
|-------|----------|
| `Latest` | Each cluster gets the latest image **in its own region** when its turn comes. Freshest patches. |
| `Consistent` | Fleet picks one image version available in **all** regions of the run; every cluster lands on the **same** image. Best for reproducibility. |

> ⚠️ **90-day image validity:** node image versions expire 90 days after publish. A run that
> sits paused for a long time may fail on later clusters if its target image has aged out.

---

## Stages, groups, and strategies

```
Strategy
 └─ Stage "dev"      (runs first)      afterStageWaitInSeconds: 120
 │    └─ Group "dev"      → aks-dev
 └─ Stage "staging"  (runs next)       afterStageWaitInSeconds: 120
 │    └─ Group "staging"  → aks-staging
 └─ Stage "prod"     (runs last)
      └─ Group "prod"     → aks-prod
```

- **Stages** execute **sequentially**. Add `afterStageWaitInSeconds` to soak before the next stage.
- **Groups** within a stage execute **in parallel**; clusters **within** a group run one at a time
  (unless `maxConcurrency` is raised — preview).
- **Strategies** are **reusable, named** ARM resources. One strategy can back many runs and
  auto-upgrade profiles.
- Max **50 groups per stage**.

### Stages JSON schema

The same JSON shape is used by both `--stages` (on a strategy or an inline run):

```json
{
  "stages": [
    {
      "name": "dev",
      "groups": [ { "name": "dev" } ],
      "afterStageWaitInSeconds": 120
    },
    {
      "name": "staging",
      "groups": [ { "name": "staging" } ],
      "afterStageWaitInSeconds": 120
    },
    {
      "name": "prod",
      "groups": [ { "name": "prod" } ]
    }
  ]
}
```

Optional per-stage / per-group fields: `maxConcurrency` (e.g. `"3"` or `"25%"`), `beforeGates`,
`afterGates` (approval gates — see [Lab 05](../labs/lab-05-approval-gates/README.md)). See the
ready-made files in [`config/stages/`](../config/stages).

---

## Command reference

### Update strategy

```bash
# Create/update a reusable strategy from a stages file
az fleet updatestrategy create -g $RG -f $FLEET -n ring-dev-staging-prod \
  --stages config/stages/staged-strategy.json

az fleet updatestrategy list  -g $RG -f $FLEET -o table
az fleet updatestrategy show  -g $RG -f $FLEET -n ring-dev-staging-prod
az fleet updatestrategy delete -g $RG -f $FLEET -n ring-dev-staging-prod --yes
```

### Update run

```bash
# One-by-one Full upgrade (no stages)
az fleet updaterun create -g $RG -f $FLEET -n run-1 \
  --upgrade-type Full --kubernetes-version 1.35.5 --node-image-selection Latest

# Staged run bound to a saved strategy
az fleet updaterun create -g $RG -f $FLEET -n run-2 \
  --upgrade-type Full --kubernetes-version 1.35.5 --node-image-selection Latest \
  --update-strategy-name ring-dev-staging-prod

# Inline stages (no saved strategy)
az fleet updaterun create -g $RG -f $FLEET -n run-3 \
  --upgrade-type NodeImageOnly --node-image-selection Consistent \
  --stages config/stages/staged-strategy.json

# Lifecycle
az fleet updaterun start -g $RG -f $FLEET -n run-1        # start (or resume Stopped/Failed)
az fleet updaterun stop  -g $RG -f $FLEET -n run-1        # stop; in-flight upgrades finish
az fleet updaterun show  -g $RG -f $FLEET -n run-1 --query status -o jsonc
az fleet updaterun list  -g $RG -f $FLEET -o table

# Skip a stage/group/member/wait within a run
az fleet updaterun skip  -g $RG -f $FLEET -n run-1 --targets Group:prod Stage:staging
```

---

## Update run states

| State | Meaning | Next actions |
|-------|---------|--------------|
| `NotStarted` | Created, not yet started | `start` |
| `Running` | At least one cluster upgrading | `stop` |
| `Pending` | Waiting (maintenance window / version not yet in region) | `stop` |
| `Stopped` | You stopped it | `start` (resumes) |
| `Failed` | A cluster failed; run halted | `start` (resumes from last unprocessed) |
| `Completed` | All clusters upgraded | — |

> When one cluster fails, in-flight upgrades keep going; the run enters `Stopping`, then `Failed`.
> Restart resumes from the **last unprocessed** cluster.

Update runs also **honor AKS planned maintenance windows** configured on each member cluster.

➡️ Try it: [Lab 01 — Manual update run](../labs/lab-01-manual-update-run/README.md)
