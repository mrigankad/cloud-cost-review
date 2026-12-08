| ID | Finding | Service | Monthly saving (USD) | Effort | Risk | Evidence |
|---|---|---|---|---|---|---|
| F1 | Four m5.2xlarge instances for orders run at 11 percent p95 CPU | Compute | 840.96 | M | Medium | `get-metric-statistics` p95 CPU 11 percent over 14 days; rows i-0a11 to i-0a14 at 280.32 each |
| F2 | Two unattached staging volumes still billed | Block Storage | 74.00 | S | Low | Rows vol-0d41 and vol-0d42, usage EBS-Idle-Volume-GB-Mo, 74.00 in total |
| F3 | Log bucket has no expiry rule, 80 percent of objects stay in standard tier | Object Storage | 126.00 | S | Low | Row bkt-logs TimedStorage-ByteHrs 345.00; lifecycle rule to infrequent access after 30 days |
| F4 | Three t3.medium staging instances run around the clock | Compute | 45.56 | S | Low | Rows i-0c31 to i-0c33 at 30.37 each; schedule off 12 hours a day, `describe-instances` shows no weekday traffic 20:00 to 08:00 |

Total estimated saving: $1,086.52 per month, about 38 percent of the $2,862.59 bill.

Not checked: reservation coverage, because no reservation export was supplied.

Status: DONE_WITH_CONCERNS
Concern: reservation coverage not checked; the owner must share the reservation export before any commitment is bought.
