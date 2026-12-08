<p align="center"><img src="assets/logo.png" width="88" alt="cloud-cost-review logo"></p>
<h1 align="center">cloud-cost-review</h1>
<p align="center">Reviews a cloud bill: top spend, idle and oversized resources, egress, commitments, untagged cost, savings with evidence.</p>
<p align="center"><a href="https://github.com/mrigankad/cloud-cost-review/releases"><img src="https://img.shields.io/github/v/release/mrigankad/cloud-cost-review?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="cloud-cost-review"></p>
## What it does
Reviews a cloud bill for savings: top services by spend, idle and oversized resources, storage tiers and lifecycle rules, data egress, commitments against on-demand, untagged spend and cost per unit. Each finding carries a monthly saving estimate, effort, risk and evidence, and the review ends with a status line. Runs a checker on the billing CSV and the findings table. Use when someone says "cloud cost review", "reduce the cloud bill", "why is the bill up", "idle resources", "savings plan", or shares a billing export.

## How it works
1. **Scope gate.** Name the account, the billing period, the currency, the export source and the owner for each top service. Stop and ask when only a summary is available and the user expects resource-level findings.
2. **Load the bill.** Export the five columns in `references/billing-export-and-findings.md`: service, resource_id, usage_type, cost, tags.
3. **Run the checker on the bill.** `python -I scripts/check_cloud_cost.py billing.csv --tag-key team`. Read the spend by service, the untagged share and the top resources.
4. **Walk the levers** in `references/savings-levers.md`: rightsizing, idle, storage tiers, egress, commitments and unit cost. For each one, run the filter it names and write the count and the sum.
5. **Write the findings** in the table format of the output spec. Compute each saving with the lever's formula, and record effort, risk and evidence.
6. **Check and fix.** Save the table as `findings.md` and run `python -I scripts/check_cloud_cost.py billing.csv --findings findings.md`. Fix every FAIL. For each WARN, decide and write one sentence on why it stays. Repeat until there is no FAIL and the score is at least 90.
7. **Return** the findings path, the checker output, the total saving and the status line.

## Install
```sh
git clone https://github.com/mrigankad/cloud-cost-review ~/.claude/skills/cloud-cost-review
```
Restart Claude Code, then ask for it by name or run `/cloud-cost-review`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_cloud_cost.py scripts/examples/billing.bad.csv
```

## The rules (17)
| # | Rule |
|---|---|
| 1 | Read the total before any resource |
| 2 | Put a dollar figure and arithmetic on every saving |
| 3 | Size from peak use, not from the bill |
| 4 | Idle means no traffic for a stated window |
| 5 | Storage saves through tiers and expiry rules |
| 6 | Egress is a traffic pattern, not a price |
| 7 | Commit only to the steady floor |
| 8 | Untagged spend is a finding in itself |
| 9 | Unit cost shows whether growth is honest |
| 10 | State the risk and what the change needs |
| 11 | Effort is S, M or L with a reason |
| 12 | Estimates are checked against the next bill |
| 13 | The review never changes the account |
| 14 | Evidence names the row and the command |
| 15 | The findings total fits the bill |
| 16 | Shared costs get a written split rule |
| 17 | Credits and one-off items stay out of the trend |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/billing-export-and-findings.md` | billing export and findings |
| `references/review-checklist.md` | review checklist |
| `references/savings-levers.md` | savings levers |
| `scripts/check_cloud_cost.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
