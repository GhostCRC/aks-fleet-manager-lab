# Hands-on labs

Six short labs take you from zero to a fully orchestrated, auto-upgrading fleet. Do them in
order — each builds on the previous one.

| Lab | Title | Time | Outcome |
|-----|-------|------|---------|
| [00](./lab-00-provision-fleet/README.md) | Provision the fleet | ~25 min | Hubless fleet + 3 member AKS clusters (dev/staging/prod) on an older version |
| [01](./lab-01-manual-update-run/README.md) | Manual update run | ~20 min | One command upgrades all three clusters, one by one |
| [02](./lab-02-staged-strategy/README.md) | Staged rollout strategy | ~30 min | Enforced dev → staging → prod with soak time |
| [03](./lab-03-node-image-upgrade/README.md) | Node image upgrade | ~15 min | Patch node OS images fleet-wide with `Consistent` selection |
| [04](./lab-04-auto-upgrade/README.md) | Auto-upgrade profiles | ~15 min | Hands-off upgrades on the `Stable` channel |
| [05](./lab-05-approval-gates/README.md) | Approval gates (bonus) | ~15 min | Require human approval before production |

## How each lab is structured

- **Fast path** — run one wrapper script from [`scripts/`](../scripts).
- **Manual path** — the individual `az` commands, so you learn what the script does.
- **Verify** — confirm the result.

## Set your shell variables first

Every lab assumes these are available. Source the variables file once per shell:

```bash
source scripts/00-variables.sh
detect_versions          # resolves INITIAL/INTERMEDIATE/TARGET K8s versions
echo "$RESOURCE_GROUP / $FLEET / $INITIAL_K8S_VERSION -> $INTERMEDIATE_K8S_VERSION -> $TARGET_K8S_VERSION"
```

> On Windows PowerShell, dot-source `. .\scripts\powershell\00-variables.ps1` then call
> `Set-LabVersions`, or just run the matching `scripts/powershell/*.ps1` wrapper.

➡️ Start with [Lab 00 — Provision the fleet](./lab-00-provision-fleet/README.md).
