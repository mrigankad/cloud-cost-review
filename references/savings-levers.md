# Savings levers

Each lever has the question it answers, the filter that finds the lines, the formula for a monthly saving, the usual effort and risk, and what the evidence must show. Prices in the formulas are placeholders. Take the real unit price from the vendor price sheet for the region and the date of the bill.

## 1. Rightsizing
Question: is the resource bigger than its work needs?
Filter: compute lines for instances, VMs, nodes and managed databases, with the monitoring export for CPU and memory over 14 days.
Test: p95 CPU under 40 percent and p95 memory under 60 percent over 14 days. Peak, not average, decides the size.
Formula: count × (current hourly price − target hourly price) × 730 hours.
Worked: 4 × (0.384 − 0.096) × 730 = $840.96 per month, moving four large application servers to the next size down.
Effort: M for one service with tests. Risk: Medium, because a resize restarts the instance unless the platform supports live resize.
Evidence: the monitoring command and its output, plus the billing rows.

## 2. Idle and orphaned resources
Question: is something billed that serves nothing?
Filter: usage types with Idle, Unattached, Unused or Orphan in the name, unattached disks, unused public IP addresses, empty load balancers (no targets for 14 days), stopped instances that still bill for disks, snapshots with no source.
Test: zero network bytes and zero requests for 14 days, and no owner tag response to a message.
Formula: sum of the billed lines for the resource over the month. Delete after a snapshot is taken.
Worked: two unattached volumes at 46.00 and 28.00 give $74.00 per month.
Effort: S. Risk: Low when a snapshot exists first, High when the owner has not answered.
Evidence: the resource IDs from the bill and the empty metric output.

## 3. Storage tiers and lifecycle rules
Question: is data in a tier that matches how often it is read?
Filter: storage lines (usage types with Storage, Bucket, Volume, Snapshot or Disk). Check whether any infrequent, archive or cold tier appears. Check whether the bucket has a lifecycle rule.
Formula: share_moved × storage_GB × (standard price − infrequent price) per GB-month. Use the GB count from the storage metrics, not from the bill.
Worked: 80 percent of a bucket holding 345 USD of standard storage moves to a tier at 46 percent of the standard price. Saving = 0.8 × 345 × (1 − 0.0125 / 0.023) = $126.00 per month. Retrieval fees for the tier must be subtracted when reads are frequent.
Effort: S for a lifecycle rule. Risk: Low for logs, Medium for data with reads, because retrieval fees and minimum storage durations can cost more than the tier saves.
Evidence: the lifecycle configuration output and the bucket size from the storage metrics.

## 4. Data egress
Question: what leaves the cloud, and to where?
Filter: data transfer out, internet egress, and cross-region transfer lines. Group by destination if the export has it.
Test: egress above 10 percent of spend needs a look. Check whether a CDN, compression or a same-region consumer removes the traffic.
Formula: GB moved off origin × (origin egress price − cache or local price per GB).
Worked: 1,400 GB served from a cache instead of origin, with origin at 0.09 and cache at 0.04 per GB, saves 1,400 × 0.05 = $70.00 per month.
Effort: M. Risk: Medium, because cache invalidation and stale content are user-visible.
Evidence: the transfer lines with the cost and the cache hit ratio from the CDN report.

## 5. Commitments: reservations and savings plans
Question: is the steady part of the compute bill paid on demand?
Filter: compute lines split by on-demand, reserved and savings plan usage types. Use the lowest hourly compute spend over 30 days as the steady floor.
Test: on-demand above 50 percent of compute spend is a flag. Commit only up to the steady floor, never to the peak.
Formula: floor × monthly price × discount. Subtract the cost of an unused commitment if utilisation falls.
Worked: a steady floor of $1,240 per month of compute, with a one-year plan at 30 percent off, saves 1,240 × 0.30 = $372.00 per month, provided the workload stays for a year.
Effort: S to buy, but needs an owner sign-off. Risk: High, because the commitment is paid whether or not the workload stays. Never recommend a three-year term from one bill.
Evidence: the 30-day floor figure and the reservation coverage report. Without the coverage report, mark this lever as not checked.

## 6. Untagged spend
Question: who owns this money?
Filter: lines with an empty tags column or with no owner key (the checker uses team by default, set with --tag-key).
Test: untagged spend under 5 percent is the target. Above 15 percent, owners are unknown and no saving can be assigned.
Formula: none. This is a control finding, not a saving. Give it a saving of 0 and an effort, risk and evidence line.
Evidence: the untagged total and the top five untagged resource IDs.

## 7. Unit cost
Question: does cost grow slower than the business?
Filter: the monthly total divided by the volume the business counts: active users, orders, or requests from the gateway log.
Formula: total spend ÷ units × 1,000 for per-1k numbers.
Worked: $6,072.18 over 1,240,000 requests gives $4.90 per 1k requests. Compare three months, not one.
Evidence: the spend and the volume for each month, with the source of the volume.

## Ranking
Sort findings by monthly saving, then by risk (Low first) and effort (S first). A saving that is High risk and L effort waits for a change window, whatever its size.
