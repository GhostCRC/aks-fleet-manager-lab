# Contributing

Thanks for helping improve the AKS Fleet Manager upgrade lab.

## Ground rules

- Keep prose in **English**; keep all CLI commands runnable as-is.
- Every `az fleet` command must match the current `fleet` extension surface
  (validate with `az fleet <group> <verb> --help`).
- Bash scripts are the canonical automation. If you change a `.sh` script,
  update its PowerShell mirror in `scripts/powershell/` to match.
- Prefer variables (`$RESOURCE_GROUP`, `$FLEET`, …) over hard-coded names so the
  lab stays reusable.

## Before opening a PR

```bash
# Bash syntax check
for f in scripts/*.sh; do bash -n "$f" && echo "OK $f"; done

# JSON validity
for f in config/stages/*.json; do python -c "import json,sys; json.load(open(sys.argv[1]))" "$f" && echo "OK $f"; done

# PowerShell parse check
pwsh -NoProfile -Command '$ErrorActionPreference="Stop"; Get-ChildItem scripts/powershell/*.ps1 | ForEach-Object { [void][System.Management.Automation.Language.Parser]::ParseFile($_.FullName,[ref]$null,[ref]$null); "OK $($_.Name)" }'
```

## Style

- Markdown: use tables for reference material, fenced code blocks with a language.
- Scripts: `set -euo pipefail` (bash) / `$ErrorActionPreference = 'Stop'` (pwsh).
- Keep each lab self-contained with an objectives list and a cleanup section.
