# 01 — Azure Kubernetes Fleet Manager concepts

## What is Fleet Manager?

**Azure Kubernetes Fleet Manager** is an Azure service for managing **multiple AKS clusters**
at scale. It gives you one place to:

- **Orchestrate upgrades** (Kubernetes version + node OS images) across many clusters — the
  focus of this lab.
- (Optionally) **place workloads** and configuration across clusters, do multi-cluster
  networking, and DNS-based load balancing — only when you add a *hub cluster*.

A fleet is modeled as an Azure resource (`Microsoft.ContainerService/fleets`). AKS clusters
you add to it are **member clusters**.

---

## Hub vs hubless — which do you need?

| Capability | Hubless fleet | Hub fleet |
|------------|:-------------:|:---------:|
| **Kubernetes & node image update orchestration** | ✅ GA | ✅ GA |
| **Auto-upgrade profiles** | ✅ GA | ✅ GA |
| Workload/resource placement | ❌ | ✅ |
| Managed namespaces, DNS LB, multi-cluster networking | ❌ | ✅ |
| **Cost of the fleet itself** | **Free** | Pay for a 1-node hub AKS cluster |
| Conversion | Can later add a hub | Cannot go back to hubless |

> **For upgrades you do NOT need a hub cluster.** This lab uses a **hubless** fleet, so the
> Fleet resource is free. You can always upgrade it to a hub fleet later if you want workload
> placement too.

Source: [Choosing a fleet type](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/concepts-choosing-fleet).

---

## Member clusters

| Cluster type | Update orchestration | Workload placement |
|--------------|:--------------------:|:------------------:|
| **AKS** | ✅ | ✅ |
| Arc-enabled Kubernetes | ❌ (not supported) | ✅ |

> Update runs upgrade **AKS member clusters only**. Each member carries an **update group**
> label (a plain string like `dev`, `staging`, `prod`) used to sequence upgrades. A member can
> belong to exactly **one** update group.

---

## The update-orchestration object model

```
Update Strategy  (reusable template — an ARM resource)
  └── Stage(s)        run sequentially, optional wait/approval between them
        └── Group(s)  run in parallel within a stage
              └── Member clusters  upgraded sequentially within a group

Update Run  (one execution — manual or auto-created)
  • references inline stages OR a saved strategy
  • carries: upgrade-type + kubernetes-version + node-image-selection

Auto-Upgrade Profile  (watches AKS releases; auto-creates & starts runs)
  • references a channel (Rapid / Stable / TargetKubernetesVersion / NodeImage)
  • optionally references an update strategy
```

| Object | What it is | You meet it in |
|--------|-----------|----------------|
| **Update run** | A concrete upgrade applied to a set of clusters | [Lab 01](../labs/lab-01-manual-update-run/README.md) |
| **Update group** | A named bucket of member clusters | [Lab 00](../labs/lab-00-provision-fleet/README.md) |
| **Update stage** | An ordered group-of-groups with optional soak/approval | [Lab 02](../labs/lab-02-staged-strategy/README.md) |
| **Update strategy** | A reusable, named stage/group definition | [Lab 02](../labs/lab-02-staged-strategy/README.md) |
| **Auto-upgrade profile** | Hands-off, release-driven upgrades | [Lab 04](../labs/lab-04-auto-upgrade/README.md) |

Deep dive with all CLI flags: [03 — Update orchestration](./03-update-orchestration.md).

Source: [Update orchestration concepts](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/concepts-update-orchestration).

➡️ Next: [02 — Lab architecture](./02-lab-architecture.md)
