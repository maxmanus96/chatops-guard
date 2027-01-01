# Open-Source Contributions Tracker

This document records the repository's recent contribution activity and the
current review queue. It is intentionally limited to facts that can be checked
from GitHub pull requests and issues.

## Recently merged pull requests

| PR | Scope | Merged |
| --- | --- | --- |
| [#109](https://github.com/maxmanus96/chatops-guard/pull/109) | Preserve alert details and patch the summariser runtime image | 2026-12-29 |
| [#110](https://github.com/maxmanus96/chatops-guard/pull/110) | Replay one Event Grid signal and acknowledge only after the summary is saved | 2026-12-29 |
| [#111](https://github.com/maxmanus96/chatops-guard/pull/111) | Preview one summariser replay as a Slack Block Kit section | 2026-12-31 |
| [#84](https://github.com/maxmanus96/chatops-guard/pull/84) | Upgrade `actions/upload-artifact` from v4 to v7 | 2026-12-31 |
| [#86](https://github.com/maxmanus96/chatops-guard/pull/86) | Upgrade `actions/checkout` from v4 to v6 | 2026-12-31 |

## Open pull requests awaiting a decision

| PR | Scope | Current state |
| --- | --- | --- |
| [#85](https://github.com/maxmanus96/chatops-guard/pull/85) | Upgrade `actions/download-artifact` from v4 to v8 | Open |
| [#107](https://github.com/maxmanus96/chatops-guard/pull/107) | Upgrade AzureRM in `infra/envs/dev` from 4.70.0 to 4.81.0 | Open |
| [#108](https://github.com/maxmanus96/chatops-guard/pull/108) | Upgrade AzureRM in `infra/envs/dev-platform` from 4.70.0 to 4.81.0 | Open |

Dependency pull requests should be reviewed against the current `main`
branch before merging. The AzureRM updates should be checked with a real
Terraform plan using the repository's intended variables. A green static check
does not prove that the remote Azure state has no unexpected changes.

## Related project issues

- [#27](https://github.com/maxmanus96/chatops-guard/issues/27) tracks the
  Event Grid, queue, and summariser path. Its latest implementation slice is
  #110.
- [#22](https://github.com/maxmanus96/chatops-guard/issues/22) tracks the Go
  Slack bot skeleton. Its latest implementation slice is #111.
- [#24](https://github.com/maxmanus96/chatops-guard/issues/24) is completed by
  #109.
- [#37](https://github.com/maxmanus96/chatops-guard/issues/37) owns this
  tracker.

## Maintenance rule

Update this file when a meaningful pull request is merged or when a dependency
pull request enters or leaves the review queue. Keep descriptions short and
link each entry to its GitHub source so the record can be checked later.

Last verified: 2027-01-01.
