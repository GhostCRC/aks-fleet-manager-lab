# 05 — Portal walkthrough (Multi-cluster update)

Everything in this lab can also be driven from the Azure Portal — useful for demos and for
teammates who prefer a UI. The commands and the portal act on the **same** fleet resources.

Source: [Update orchestration (how-to)](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/update-orchestration)
· [Automated upgrades](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/update-automation)

---

## Where to find it

1. Azure Portal → search **Kubernetes Fleet Manager** → open your fleet (`fleet-upgrade-lab`).
2. Left menu → **Settings → Multi-cluster update**.

The blade has three tabs:

| Tab | What it does | CLI equivalent |
|-----|--------------|----------------|
| **Update runs** | Create / start / stop / skip runs | `az fleet updaterun ...` |
| **Strategies** | Create / view reusable strategies | `az fleet updatestrategy ...` |
| **Auto-upgrade profiles** | Configure channel-driven upgrades | `az fleet autoupgradeprofile ...` |

---

## Creating an update run in the portal

1. **Update runs** tab → **Create**.
2. Name the run.
3. **Update sequence**: choose **One by one** or **Stages**.
   - *Stages*: add stages, name each one, optionally set a wait time and approval, then assign
     update **groups** to each stage — or pick a saved **Strategy**.
4. **Upgrade scope**:
   - *Kubernetes version — control plane and node pools* → `--upgrade-type Full`
   - *Kubernetes version — control plane only* → `--upgrade-type ControlPlaneOnly`
   - *Node image version only* → `--upgrade-type NodeImageOnly`
5. **Node image**: *Latest* or *Consistent*.
6. Optionally **save the stages as a new Strategy**.
7. **Create**, then **Start** the run. Watch stages/groups/clusters progress live.

---

## The overview dashboard

The fleet **Overview** page gives an at-a-glance posture that's great for a customer demo:

- number of member clusters and their **current Kubernetes versions**,
- **node image** spread across clusters,
- update runs with success/failure counts.

Use it to show the "before" (three clusters, drifting versions) and the "after" (all aligned
via a single run).

---

## Suggested live-demo flow (portal + CLI)

1. Show the Overview: 3 members, all on the old version.
2. CLI: kick off `bash scripts/02-manual-update-run.sh`.
3. Portal: open the run, watch clusters go **Running → Completed** one by one.
4. CLI: `bash scripts/03-staged-strategy-run.sh` for the staged run.
5. Portal: show the stage wait between dev → staging → prod.
6. Portal: create a **Stable** auto-upgrade profile bound to the strategy.

➡️ Next: [06 — RBAC](./06-rbac.md)
