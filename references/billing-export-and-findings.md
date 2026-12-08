# Billing export and findings table

## The billing CSV the checker reads
One row per billed line for one month. Five columns, in any order, with a header row. The checker lowercases the header, so `Resource_ID` and `resource_id` both work.

| Column | Meaning | Example |
|---|---|---|
| service | Product family as the bill names it | `Compute`, `Object Storage` |
| resource_id | The ID of the thing billed, or blank for shared lines | `i-0a11`, `bkt-logs` |
| usage_type | The billing unit, which carries the clues for every lever | `OnDemand-Instance-Hours:m5.2xlarge` |
| cost | Amount in the bill currency, no thousands separator needed | `280.32` |
| tags | Semicolon-separated key=value pairs, blank when none | `env=prod;team=orders` |

Rules for the export:
- Use one billing period and one currency. Convert once, at the rate of the period, and say so in the Scope section.
- Keep credits and refunds as negative rows. The checker warns on them, so they are visible.
- Keep the tag column even when it is blank. A missing column fails the check. A blank value is counted as untagged.
- Do not sum the file by hand. Let the checker print the totals, and quote its numbers.

## Mapping from common exports
Most cloud exports carry the same facts under different names. Map them to the five columns before running the checker.

| Concept | Typical names |
|---|---|
| service | `product_servicename`, `ServiceName`, `service.description`, `service` |
| resource_id | `lineItem/ResourceId`, `ResourceId`, `resource.name`, `resource_id` |
| usage_type | `lineItem/UsageType`, `UsageType`, `sku.description`, `usage_type` |
| cost | `lineItem/UnblendedCost`, `Cost`, `cost`, `cost_amount` |
| tags | `resourceTags/user:team`, `Tags`, `labels`, flattened into one string |

When the export gives tags as separate columns, join them into one cell with semicolons, for example `env=prod;team=orders`. Keep the key names the same across the file.

## The findings table
The checker finds the first markdown table whose header contains a column with "saving" in its name. It needs these columns, matched by name:

| Column | Rule |
|---|---|
| ID | Exactly `F` and a number, for example `F1`. |
| Finding | One line, the problem in plain words. |
| Service | A service name that appears in the billing CSV. |
| Monthly saving (USD) | A number of dollars per month, zero or more. No text such as "lots". |
| Effort | `S`, `M` or `L`. |
| Risk | `Low`, `Medium` or `High`. |
| Evidence | Contains a backticked command, or a resource ID from the billing CSV. |

After the table, one line starts with `Status:` and is one of `DONE`, `DONE_WITH_CONCERNS` or `BLOCKED`. For `DONE_WITH_CONCERNS`, the next line names each concern. The checker only sees the status line, so the concern lines are for the reader.

Checks the checker applies to the table:
- Every ID matches F and a number.
- Every saving is a number and not negative.
- Effort and risk use the allowed words.
- Every evidence cell has a command or a known resource ID.
- Every service exists in the bill (a WARN when it does not).
- The total saving is not above total spend (FAIL), and is not above 60 percent of spend (WARN, recheck the estimates).

## Minimal template
```markdown
| ID | Finding | Service | Monthly saving (USD) | Effort | Risk | Evidence |
|---|---|---|---|---|---|---|
| F1 | One line of the problem | Compute | 840.96 | M | Medium | `command` and its result; resource ID |

Total estimated saving: $840.96 per month.

Status: DONE_WITH_CONCERNS
Concern: reservation coverage not checked; owner to share the export.
```

## Checker output to expect
A clean run prints the spend lines, the untagged share, the top resources, then the checks in order, then `OK n WARN n FAIL n of N checks` and `Score: NN/100`. A score of 90 or more with no FAIL is the bar. Each WARN kept in the return needs one sentence on why it stays.
