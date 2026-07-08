# 02 — Lab architecture

## The scenario

You play the platform team at **Contoso**. You run three AKS clusters — one per environment —
and today you upgrade them by hand, one at a time, hoping nobody upgrades prod before dev.
You will bring these clusters under **Fleet Manager** and drive their upgrades centrally.

```
                     ┌─────────────────────────────────────────────┐
                     │        Azure Kubernetes Fleet Manager        │
                     │        fleet-upgrade-lab  (hubless)          │
                     │                                              │
                     │  update runs • strategies • auto-upgrade     │
                     └───────────────┬──────────────────────────────┘
                                     │ orchestrates upgrades
             ┌───────────────────────┼───────────────────────┐
             ▼                       ▼                       ▼
      ┌────────────┐          ┌────────────┐          ┌────────────┐
      │  aks-dev   │          │ aks-staging│          │  aks-prod  │
      │ group: dev │          │group:staging│         │ group: prod│
      └────────────┘          └────────────┘          └────────────┘
```

Each cluster joins the fleet as a **member** and is tagged with an **update group** matching
its environment. The stage files in [`config/stages/`](../config/stages) reference those group
names to enforce ordering.

---

## What gets created

| Resource | Name (default) | Notes |
|----------|----------------|-------|
| Resource group | `rg-fleet-upgrade-lab` | Everything lives here; delete it to clean up |
| Fleet (hubless) | `fleet-upgrade-lab` | Free; no hub cluster |
| AKS cluster (dev) | `aks-dev` | update group `dev` |
| AKS cluster (staging) | `aks-staging` | update group `staging` |
| AKS cluster (prod) | `aks-prod` | update group `prod` |

All names, the region (`eastus2`), VM size (`Standard_DS2_v2`), node count (`1`), and versions
are variables — change them in
[`scripts/00-variables.sh`](../scripts/00-variables.sh) /
[`scripts/powershell/00-variables.ps1`](../scripts/powershell/00-variables.ps1).

---

## The upgrade journey

Clusters start **two minor versions behind** the region default and are walked up one minor at
a time — first the quick way, then the safe staged way:

| Lab | Action | From → To (example) | Upgrade type |
|-----|--------|---------------------|--------------|
| [00](../labs/lab-00-provision-fleet/README.md) | Provision at N-2 | create @ `1.33.12` | — |
| [01](../labs/lab-01-manual-update-run/README.md) | One-by-one run | `1.33.12 → 1.34.8` | `Full` |
| [02](../labs/lab-02-staged-strategy/README.md) | Staged run (dev→staging→prod) | `1.34.8 → 1.35.5` | `Full` |
| [03](../labs/lab-03-node-image-upgrade/README.md) | Node image patch | same K8s, new node image | `NodeImageOnly` |
| [04](../labs/lab-04-auto-upgrade/README.md) | Auto-upgrade profile | future releases | channel-driven |
| [05](../labs/lab-05-approval-gates/README.md) | Approval gate (bonus) | node image w/ approval | `NodeImageOnly` |

> The example patch numbers are today's `eastus2` values. The scripts **auto-detect** them from
> `az aks get-versions` at run time, so the lab stays valid as AKS ships new versions. AKS only
> allows **one minor version** per hop, which is why the lab uses two runs (N-2→N-1→N).

---

## Why this shape is a good demo

- **3 clusters** is the smallest set that makes staged ordering meaningful (dev → staging → prod).
- **1 node each** keeps cost and upgrade time low while still showing a real surge/drain upgrade.
- **Hubless** keeps the fleet free and the story focused on upgrades.

➡️ Next: [03 — Update orchestration deep dive](./03-update-orchestration.md)
