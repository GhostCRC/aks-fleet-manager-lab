# AKS Upgrade Lab with Azure Kubernetes Fleet Manager

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Azure CLI](https://img.shields.io/badge/Azure%20CLI-2.82%2B-blue.svg)
![Fleet extension](https://img.shields.io/badge/az%20fleet%20ext-1.8%2B-blue.svg)

A complete, hands-on lab that shows how to **upgrade a fleet of AKS clusters** — Kubernetes
version **and** node OS images — safely and consistently using **Azure Kubernetes Fleet
Manager**. It is designed as a customer enablement lab: provision a small fleet, then walk
through manual update runs, staged rollout strategies, node-image upgrades, and fully
automated auto-upgrade profiles.

> **Who is this for?** Platform / DevOps engineers and architects who run **more than one**
> AKS cluster and want to stop upgrading them one-by-one, by hand, in the portal.

---

## Why Fleet Manager for upgrades?

Upgrading AKS clusters individually does not scale. As soon as you have a handful of clusters
across dev / staging / prod (or across regions and business units), you hit the same problems:

| Pain without Fleet Manager | How Fleet Manager solves it |
|----------------------------|-----------------------------|
| Upgrade each cluster manually, one command at a time | One **update run** upgrades many clusters |
| No guaranteed order (prod might get upgraded before dev) | **Stages + groups** enforce dev → staging → prod ordering |
| No "soak time" between environments | **`afterStageWaitInSeconds`** and **approval gates** between stages |
| Node images drift to different versions per cluster | **`Consistent`** node-image selection pins one version fleet-wide |
| Someone has to remember to upgrade when a new version ships | **Auto-upgrade profiles** watch AKS releases and roll out for you |
| No single view of what version each cluster is on | Fleet Manager **Multi-cluster update** dashboard |

Fleet Manager update orchestration is **GA** and works on a **hubless** fleet — there is **no
cost** for the Fleet resource itself, and no hub cluster is required just to orchestrate
upgrades.

---

## 📋 Table of contents

| # | Guide | What you learn |
|---|-------|----------------|
| — | [Prerequisites](./docs/00-prerequisites.md) | Tools, extension, subscription, RBAC |
| 01 | [Fleet Manager concepts](./docs/01-fleet-manager-concepts.md) | What Fleet Manager is, hub vs hubless |
| 02 | [Lab architecture](./docs/02-lab-architecture.md) | The 3-cluster scenario you will build |
| 03 | [Update orchestration deep dive](./docs/03-update-orchestration.md) | Runs, stages, groups, strategies, node images |
| 04 | [Auto-upgrade profiles](./docs/04-auto-upgrade-profiles.md) | Channels and hands-off upgrades |
| 05 | [Portal walkthrough](./docs/05-portal-walkthrough.md) | The Multi-cluster update blade |
| 06 | [RBAC](./docs/06-rbac.md) | Roles needed to run and delegate upgrades |
| 07 | [Troubleshooting & FAQ](./docs/07-troubleshooting-and-faq.md) | Common errors, cost, cleanup |

### Hands-on labs

| Lab | Title | Time | What you do |
|-----|-------|------|-------------|
| [00](./labs/lab-00-provision-fleet/README.md) | Provision the fleet | ~25 min | Create a hubless fleet + 3 member AKS clusters on an older version |
| [01](./labs/lab-01-manual-update-run/README.md) | Manual update run | ~20 min | Upgrade every cluster one-by-one with a single run |
| [02](./labs/lab-02-staged-strategy/README.md) | Staged rollout strategy | ~30 min | Enforce dev → staging → prod with wait times |
| [03](./labs/lab-03-node-image-upgrade/README.md) | Node image upgrade | ~15 min | Patch node OS images with `Consistent` selection |
| [04](./labs/lab-04-auto-upgrade/README.md) | Auto-upgrade profiles | ~15 min | Hands-off upgrades with the `Stable` channel |
| [05](./labs/lab-05-approval-gates/README.md) | Approval gates (bonus) | ~15 min | Require human approval before production |

---

## 🚀 Quick start

The fastest path is **Azure Cloud Shell** (Bash) — it already has `az`, `kubectl`, and `jq`.
You only need to add the `fleet` extension.

```bash
# 1. Clone the lab
git clone https://github.com/<your-org>/aks-fleet-manager-lab.git
cd aks-fleet-manager-lab

# 2. Review and edit the variables (region, names, versions)
cat scripts/00-variables.sh          # then edit if you want to change defaults

# 3. Provision a hubless fleet + 3 member AKS clusters (~20-25 min)
bash scripts/01-provision-fleet-and-members.sh

# 4. Run your first fleet-wide upgrade (one-by-one)
bash scripts/02-manual-update-run.sh

# 5. See the state of the fleet at any time
bash scripts/90-status.sh

# 6. Delete everything when you are done
bash scripts/99-cleanup.sh
```

> **On Windows / PowerShell?** Use the mirror scripts in [`scripts/powershell/`](./scripts/powershell)
> (e.g. `./scripts/powershell/01-provision-fleet-and-members.ps1`). See
> [docs/00-prerequisites.md](./docs/00-prerequisites.md).

> 💸 **Cost note:** This lab creates **3 single-node AKS clusters**. The Fleet resource itself
> is free (hubless). Delete the resource group when finished — see
> [cleanup](./docs/07-troubleshooting-and-faq.md#cleanup).

---

## 🗺️ Lab scenario at a glance

```
                     ┌─────────────────────────────────────────────┐
                     │        Azure Kubernetes Fleet Manager        │
                     │            (hubless — no cost)               │
                     │                                              │
                     │   Update run / strategy / auto-upgrade       │
                     └───────────────┬──────────────────────────────┘
                                     │ orchestrates upgrades
             ┌───────────────────────┼───────────────────────┐
             ▼                       ▼                       ▼
      ┌────────────┐          ┌────────────┐          ┌────────────┐
      │  aks-dev   │          │ aks-staging│          │  aks-prod  │
      │ group: dev │   ──►    │group:staging│   ──►    │ group: prod│
      │  1.33.12   │          │   1.33.12  │          │  1.33.12   │
      └────────────┘          └────────────┘          └────────────┘
        Stage 1                 Stage 2                  Stage 3
        (upgrade first)         (soak, then upgrade)     (upgrade last)
```

You start all three clusters two minor versions behind and use Fleet Manager to walk them
up, one minor at a time:

| Step | Lab | From → To | How |
|------|-----|-----------|-----|
| 1 | Lab 01 | **1.33.12 → 1.34.8** | One-by-one manual update run |
| 2 | Lab 02 | **1.34.8 → 1.35.5** | Staged run: dev → staging → prod |
| 3 | Lab 03 | node image only | `Consistent` node-image patch (no version change) |

> Exact patch numbers are **auto-detected** from your region's default version at provisioning
> time (the numbers above are today's values for `eastus2`). Override them in
> [`scripts/00-variables.sh`](./scripts/00-variables.sh) if you want to pin specific versions.

---

## 📂 Repository layout

```
aks-fleet-manager-lab/
├── README.md                     # you are here
├── docs/                         # concept guides (read these first)
├── labs/                         # step-by-step hands-on labs
├── scripts/                      # bash automation (Cloud Shell / Linux / Git Bash)
│   └── powershell/               # PowerShell mirror (Windows)
├── config/stages/                # update-strategy stage definitions (JSON)
├── manifests/                    # optional sample workload to prove zero-downtime
└── presentation/                 # enablement slide deck (.pptx) + generator script
```

---

## 🎤 Presentation

A ready-to-present **enablement deck** lives in
[`presentation/AKS-Fleet-Manager.pptx`](./presentation/AKS-Fleet-Manager.pptx) (18 slides, with
speaker notes) — it explains Fleet Manager in detail and closes with a **Kubernetes Long-Term
Support (LTS)** cost/benefit slide. Regenerate it anytime with:

```bash
pip install python-pptx
python presentation/build_pptx.py
```

---

## ✅ Prerequisites summary

- An **Azure subscription** with Owner/Contributor on a resource group
- **Azure CLI 2.82+** and the **`fleet` extension 1.8.3+** (`az extension add --name fleet`)
- **kubectl** (only needed for the optional workload steps)
- Ability to create **3 small AKS clusters** (default `Standard_DS2_v2`, 1 node each)

Full details and install commands: [docs/00-prerequisites.md](./docs/00-prerequisites.md).

---

## 🧭 Recommended flow

```
Prerequisites → Concepts (01) → Architecture (02) → Lab 00 (provision)
   → Lab 01 (manual run) → Update orchestration (03) → Lab 02 (staged)
   → Lab 03 (node image) → Auto-upgrade (04) → Lab 04 (auto)
   → Lab 05 (gates) → Cleanup
```

For a **60–90 minute customer demo**, do: Concepts → Lab 00 → Lab 01 → Lab 02 → Portal
walkthrough → Auto-upgrade concept, and skip the bonus lab.

---

## 📜 License

Licensed under the [MIT License](./LICENSE).

## 🤝 Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md).

## 🔗 References

All commands are validated against `az fleet` extension **1.10.1**. Authoritative docs:
Microsoft Learn — [Azure Kubernetes Fleet Manager](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/).
