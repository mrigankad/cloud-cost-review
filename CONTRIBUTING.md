# Contributing to cloud-cost-review

## Adding a check
1. Add the check in `main()` (billing checks) or `check_findings()` (findings checks) in `scripts/check_cloud_cost.py`. Each check appends one `(status, message)` tuple.
2. If the check reads a usage-type pattern, add the regex at the top of the script and state the pattern in `references/savings-levers.md` under the lever it serves.
3. If the check reads the findings table, add the column name to `FINDING_WORDS` and to the column table in `references/billing-export-and-findings.md`.

## Adding a lever
Write it in `references/savings-levers.md` with the same five parts: question, filter, formula, worked number, effort and risk. Worked numbers must recompute with the formula. Prices are placeholders and must be marked as such.

## Testing the checker
```sh
python -I scripts/check_cloud_cost.py scripts/examples/billing.sample.csv --findings scripts/examples/savings-table.sample.md
python -I scripts/check_cloud_cost.py scripts/examples/billing.bad.csv --findings scripts/examples/savings-table.bad.md
```
The good sample must score 90 or more with no FAIL. The bad sample must show FAIL lines for untagged spend, cost parsing and the findings table.

## Style
Plain words. No em or en dashes. No company, product or personal names in examples; use invented resource IDs such as `i-0a11` and `bkt-logs`. Prices in examples are illustrative.
