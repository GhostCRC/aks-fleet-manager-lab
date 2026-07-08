# 06 — RBAC

Fleet Manager upgrade orchestration is controlled entirely by **Azure RBAC** on the fleet
resource (hubless fleets have no Kubernetes data plane of their own to secure).

Source: [Fleet Manager RBAC](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/concepts-rbac).

---

## Roles you need for this lab

| Role | Scope | Lets you… |
|------|-------|-----------|
| **Contributor** | resource group / subscription | Create the resource group + AKS clusters |
| **Azure Kubernetes Fleet Manager Contributor** | the fleet | Create members, strategies, runs, auto-upgrade profiles |
| **Azure Kubernetes Fleet Manager Hub Cluster User Role** | the fleet | Read fleet resources (and, on hub fleets, get the hub kubeconfig) |

> For a **hubless** fleet (this lab), the two Fleet Manager roles above are all you deal with —
> there are no hub or member Kubernetes-data-plane roles to assign.

---

## Underlying permissions

The identity that runs the lab needs these actions (bundled into the roles above):

```
Microsoft.ContainerService/fleets/read
Microsoft.ContainerService/fleets/write
Microsoft.ContainerService/fleets/members/read
Microsoft.ContainerService/fleets/members/write
Microsoft.ContainerService/managedClusters/read
Microsoft.ContainerService/managedClusters/write
Microsoft.ContainerService/managedClusters/listClusterUserCredential/action
```

---

## Grant "who may run upgrades"

Delegate upgrade rights by assigning **Fleet Manager Contributor** at the **fleet** scope — so a
team can drive upgrades without broad subscription access:

```bash
# The identity to grant (yourself, or a group/service principal objectId)
ASSIGNEE=$(az ad signed-in-user show --query id -o tsv)

# The fleet's resource ID
FLEET_ID=$(az fleet show -g "$RESOURCE_GROUP" -n "$FLEET" --query id -o tsv)

az role assignment create \
  --role "Azure Kubernetes Fleet Manager Contributor" \
  --assignee "$ASSIGNEE" \
  --scope "$FLEET_ID"
```

For a team, assign the role to an **Entra ID group** object ID instead of an individual.

---

## Least-privilege tips

- Grant **Fleet Manager Contributor** at the **fleet** scope, not the whole subscription.
- Use a **service principal / managed identity** (not a user) for CI/CD-driven upgrades.
- Keep **Contributor on AKS** separate from **Fleet Manager Contributor** so cluster owners and
  fleet operators can be different people.

> Hub fleets add Kubernetes data-plane roles (RBAC Cluster Admin / Admin / Writer / Reader, plus
> "for Member Clusters" variants). They don't apply to the hubless fleet in this lab — see the
> RBAC doc linked above if you later add a hub.

➡️ Next: [07 — Troubleshooting & FAQ](./07-troubleshooting-and-faq.md)
