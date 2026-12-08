---
name: cloud-cost-review
description: |
  Reviews a cloud bill for savings: top services by spend, idle and oversized resources, storage tiers and lifecycle rules, data egress, commitments against on-demand, untagged spend and cost per unit.
  Each finding carries a monthly saving estimate, effort, risk and evidence, and the review ends with a status line.
  Runs a checker on the billing CSV and the findings table. Use when someone says "cloud cost review", "reduce the cloud bill", "why is the bill up", "idle resources", "savings plan", or shares a billing export.
metadata:
  version: "1.0.0"
---

# Cloud cost review

## Why it exists
Cloud bills grow one reasonable decision at a time: a test cluster left on, a log bucket with no expiry, a commitment that no longer matches the workload. The bill arrives as lines with no owner and no reason, so the waste stays invisible. A review turns those lines into a short list of findings. Each finding has a monthly dollar figure, the work it takes, what could break, and the billing line that proves it.

The method is to read the total first, find the spend with no owner, check each lever (size, idle, storage, egress, commitment) against the numbers, and only then write findings. A saving with no basis is a guess, and a guess sent to a manager turns into a budget line.

## Working rules
- Money first. Start from the total and the top five services. Do not start from the resource that looks interesting.
- Every estimate is monthly, in USD, with its arithmetic: count, unit price, hours or GB, discount.
- Evidence is a billing row or a command output. Quote the resource ID or the usage type.
- Estimates stay estimates until the next bill shows them. Say so in the table.
- One period for every number. A partial month is labelled partial and never set against a full month.
- The review reads exports and inventory only. It does not change the account. Changes go to owners as findings.

## How to work
1. **Scope gate.** Name the account, the billing period, the currency, the export source and the owner for each top service. Stop and ask when only a summary is available and the user expects resource-level findings.
2. **Load the bill.** Export the five columns in `references/billing-export-and-findings.md`: service, resource_id, usage_type, cost, tags.
3. **Run the checker on the bill.** `python -I scripts/check_cloud_cost.py billing.csv --tag-key team`. Read the spend by service, the untagged share and the top resources.
4. **Walk the levers** in `references/savings-levers.md`: rightsizing, idle, storage tiers, egress, commitments and unit cost. For each one, run the filter it names and write the count and the sum.
5. **Write the findings** in the table format of the output spec. Compute each saving with the lever's formula, and record effort, risk and evidence.
6. **Check and fix.** Save the table as `findings.md` and run `python -I scripts/check_cloud_cost.py billing.csv --findings findings.md`. Fix every FAIL. For each WARN, decide and write one sentence on why it stays. Repeat until there is no FAIL and the score is at least 90.
7. **Return** the findings path, the checker output, the total saving and the status line.

## Output spec
A findings document with these sections, in this order:
- **Scope**: account, period, currency, export source, owners.
- **Spend**: total, top five services with share, untagged share.
- **Findings**: a table with the columns ID, Finding, Service, Monthly saving (USD), Effort, Risk, Evidence.
- **Estimate basis**: one line per finding with the formula and its inputs.
- **Unit cost**: cost per 1k requests or per active user, with the volume source.
- **Not checked**: what the export could not show, and the data that would close each gap.
- **Checker**: the score and each WARN kept, with the reason.
- **Status**: one line.

## 1. Read the total before any resource
Before: "The Compute line looks big, so let's shrink the cluster."
After: "March total $2,862.59. Compute $1,476.59 (51.6 percent), Object Storage $595.00 (20.8 percent), Database $364.00 (12.7 percent)."
Start from the money, then pick the lines that carry it.

## 2. Put a dollar figure and arithmetic on every saving
Before: "Rightsize the orders servers, saves a lot."
After: "F1: four m5.2xlarge to m5.large, 4 × (0.384 − 0.096) × 730 = $840.96 per month, list price, illustrative."
A saving with no formula cannot be checked by the next reviewer.

## 3. Size from peak use, not from the bill
Before: "This instance is expensive, downsize it."
After: "p95 CPU 11 percent and p95 memory 38 percent over 14 days from the monitoring export. Next size down tested at twice peak load before the change."
The bill shows the price. Only utilisation data shows the need.

## 4. Idle means no traffic for a stated window
Before: "These volumes look unused."
After: "vol-0d41 and vol-0d42, unattached for 21 days, zero I/O in the metrics for 14 days, 74.00 per month. Snapshot first, then delete after the owner signs off."
Unattached disks, unused addresses, empty balancers and stopped instances with disks still billed are the usual cases.

## 5. Storage saves through tiers and expiry rules
Before: "Move the buckets to cheaper storage."
After: "Lifecycle rule on bkt-logs: objects move to infrequent access after 30 days and expire after 365 days. Saving 126.00 per month on 80 percent of the bucket, minus retrieval fees measured last month."
Name the share moved and the fees, or the saving is not real.

## 6. Egress is a traffic pattern, not a price
Before: "Data transfer is high, negotiate a better rate."
After: "net-cdn egress 1,450 USD, 33 percent of spend, cache hit ratio 58 percent. Raising the hit ratio to 85 percent moves about 1,000 GB off origin, 50 USD per month at the difference between origin and cache prices."
Find the source and the destination first. A rate change is the last lever, not the first.

## 7. Commit only to the steady floor
Before: "Buy a three-year reservation for all compute."
After: "Lowest 30-day compute spend is $1,240 per month (the floor). A one-year savings plan on the floor at 30 percent off saves $372 per month. Peak and on-demand above the floor stay on demand."
Commitments are paid whether or not the workload stays, so they carry High risk.

## 8. Untagged spend is a finding in itself
Before: a bill where a fifth of the spend has no owner, and no finding about it.
After: "F5: untagged spend 21 percent, top untagged IDs bkt-old, vol-0d42, lb-test. Target under 5 percent. Owners to tag by the next bill. Saving 0.00, effort S, risk Low."
Without an owner, no other saving can be assigned or approved.

## 9. Unit cost shows whether growth is honest
Before: "Costs went up 12 percent this quarter, that is growth."
After: "Spend 8,400 USD in January and 9,400 in March. Requests 1.9 million then 2.6 million. Cost per 1k requests fell from 4.42 to 3.62. Spend growth is volume growth."
Compare the unit over three months, and state where the volume number came from.

## 10. State the risk and what the change needs
Before: "Risk: low."
After: "Risk Medium: a resize restarts the instance, and a size too small under peak load causes errors. Control: load test at twice peak before the change."
Use Low (no change to a running service), Medium (restart or resize with a tested rollback) or High (data moves, region changes, commitments).

## 11. Effort is S, M or L with a reason
Before: "Effort: big."
After: "Effort M: one service, a load test and one restart window, about one sprint for one engineer."
S is under a day for one person, M is one sprint, L needs a change window or a vendor.

## 12. Estimates are checked against the next bill
Before: a saving quoted as banked in the same month it was proposed.
After: "Estimated saving 840.96 per month. Realised only when the April bill shows the four instances gone. Follow-up owner: orders team."
Add the follow-up line, so the number is tested later.

## 13. The review never changes the account
Before: "I deleted the unused volumes to save money."
After: "F2: two unattached volumes listed with IDs and cost. Owner to snapshot and delete after sign-off, by 2026-12-15."
Reading and writing are separate. Findings go to the owner, who makes the change.

## 14. Evidence names the row and the command
Before: "Logs are expensive."
After: "F3 evidence: row bkt-logs TimedStorage-ByteHrs 345.00 in billing.csv; `aws s3api get-bucket-lifecycle-configuration` returned no rules."
A finding without a row or a command output is a guess. The checker fails it.

## 15. The findings total fits the bill
Before: a findings table with savings of 4,000 USD on a 2,800 USD bill.
After: total saving 1,086.52 per month, 38 percent of the bill, with every line counted once.
A total above spend means double counting. A total above 60 percent of spend needs a second look at each estimate.

## 16. Shared costs get a written split rule
Before: a shared cluster line with no owner, assigned to whoever asks first.
After: "Shared cluster cost 1,900 USD split by request share from the gateway log: orders 46 percent, search 31 percent, content 23 percent. Rule agreed by the platform lead, written in Scope."
An unsplit shared line hides the owner of its growth.

## 17. Credits and one-off items stay out of the trend
Before: "Spend fell 15 percent, so the findings are working."
After: "March includes a one-off 300 USD credit. Usage fell 3 percent. Findings are counted against usage, not against the credit."
Separate the one-off from the usage before any saving is claimed as realised.

## When not to act
- The export is a summary with no resource IDs and no usage types. Write the spend and the untagged share, then ask for the detailed export.
- The period is one partial day. Ask for a full month before any estimate.
- The request is a cost forecast or budget for next year. Use a forecast method, not this review.
- The user wants resources changed or deleted now. Write the findings, then ask whether the owners have agreed.

## What to return
- The findings path and the checker output with `Score: NN/100`.
- The total estimated saving per month, and its share of spend.
- Each WARN kept, with one sentence on why.
- The not-checked list, with the data that would close each item.
- The final status line, exactly one of:
  - `Status: DONE`
  - `Status: DONE_WITH_CONCERNS`, with each concern named
  - `Status: BLOCKED`, with the missing input named

## References
- `references/savings-levers.md`: each lever, its filter, formula, worked number, effort, risk and evidence.
- `references/billing-export-and-findings.md`: the five-column billing CSV, export column mapping, and the findings table rules the checker applies.
- `references/review-checklist.md`: the pre-close checklist, red-flag phrases to replace, and a worked micro example.
- `scripts/check_cloud_cost.py`: dependency-free checker for the billing CSV and the findings table. Samples are in `scripts/examples/`.
