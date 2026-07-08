# 04 — Auto-upgrade profiles

Manual update runs are great for controlled, one-off upgrades. **Auto-upgrade profiles** make
upgrades *hands-off*: Fleet Manager watches for new AKS releases and **automatically creates and
starts update runs** for you — optionally following your staged strategy.

Source: [Automated upgrades](https://learn.microsoft.com/en-us/azure/kubernetes-fleet/update-automation)
· [`az fleet autoupgradeprofile`](https://learn.microsoft.com/en-us/cli/azure/fleet/autoupgradeprofile)

---

## Channels

| Channel | What it tracks | Changes K8s version? |
|---------|----------------|:--------------------:|
| `Rapid` | Latest supported minor (N) | ✅ |
| `Stable` | One minor behind latest (N-1) — recommended for prod | ✅ |
| `TargetKubernetesVersion` | Latest **patch** of a minor you pin (e.g. `1.35`) | ✅ (patch only) |
| `NodeImage` | Weekly node OS image refresh | ❌ (image only) |
| `SecurityPatch` *(preview)* | Linux OS security patches, weekly | ❌ (image only) |

Rules to remember:

- Auto-upgrade **won't skip more than one minor** at a time. Bring clusters to a consistent
  baseline with manual runs first (that's exactly what labs 01–02 do).
- If you attach an **update strategy**, auto-created runs are **staged**; otherwise they go
  one-by-one.
- A new AKS release can take **days/weeks** to appear. Use `generate-update-run` to produce one
  on demand for a demo.

---

## Commands

```bash
# Stable channel, one-by-one (no strategy)
az fleet autoupgradeprofile create -g $RG -f $FLEET -n stable-autoupgrade \
  --channel Stable

# Stable channel, staged (bind to a saved strategy by its ARM ID)
STRATEGY_ID=$(az fleet updatestrategy show -g $RG -f $FLEET -n ring-dev-staging-prod --query id -o tsv)
az fleet autoupgradeprofile create -g $RG -f $FLEET -n stable-autoupgrade \
  --channel Stable --update-strategy-id "$STRATEGY_ID" --node-image-selection Consistent

# Pin to a specific minor (auto-patch only)
az fleet autoupgradeprofile create -g $RG -f $FLEET -n pin-135 \
  --channel TargetKubernetesVersion --target-kubernetes-version 1.35

# Node image only (weekly OS refresh)
az fleet autoupgradeprofile create -g $RG -f $FLEET -n nodeimage-weekly \
  --channel NodeImage

# Create disabled (won't trigger until re-enabled)
az fleet autoupgradeprofile create -g $RG -f $FLEET -n stable-autoupgrade \
  --channel Stable --disabled

# Generate an update run on demand (created, NOT auto-started)
az fleet autoupgradeprofile generate-update-run -g $RG -f $FLEET \
  --auto-upgrade-profile-name stable-autoupgrade

az fleet autoupgradeprofile list -g $RG -f $FLEET -o table
az fleet autoupgradeprofile show -g $RG -f $FLEET -n stable-autoupgrade
az fleet autoupgradeprofile delete -g $RG -f $FLEET -n stable-autoupgrade --yes
```

> Re-enable a disabled profile by running `create` again with the **same name** and **without**
> `--disabled`. Deleting a profile does **not** stop runs already in progress.

---

## Manual runs vs auto-upgrade — when to use which

| Use manual **update runs** when… | Use **auto-upgrade profiles** when… |
|----------------------------------|-------------------------------------|
| Doing a one-off, tightly controlled upgrade | You want continuous, hands-off currency |
| Closing a multi-minor gap (baseline) | Staying on Stable/Rapid automatically |
| Running an ad-hoc node image patch | Weekly node image refresh (`NodeImage`) |
| You want to pick the exact moment | You're OK with maintenance-window timing |

A common production pattern: **manual runs to reach a clean baseline**, then a **Stable
auto-upgrade profile bound to your staged strategy** to stay current.

➡️ Try it: [Lab 04 — Auto-upgrade](../labs/lab-04-auto-upgrade/README.md)
