# Review checklist

Work through this list in order. Tick each line only when its evidence is in the findings file.

## Before the numbers
- [ ] Account or subscription, billing period, currency and export source written in Scope.
- [ ] Owner named for each of the top five services. "Unknown" is written when no owner is known.
- [ ] Billing period is complete. A partial month is labelled partial and not compared with full months.
- [ ] Credits, refunds and support fees are separated from usage, or noted.

## The money
- [ ] Total spend and top five services with share, from the checker output.
- [ ] Untagged share, and the top five untagged resource IDs.
- [ ] Unit cost for at least one volume number, over at least two months.

## The levers
- [ ] Rightsizing: each compute resource above 1,000 USD per month has a p95 CPU and memory figure over 14 days.
- [ ] Idle: each resource with Idle, Unattached or Unused in its usage type has a zero-traffic figure.
- [ ] Storage: each storage line over 100 USD has a tier and a lifecycle answer.
- [ ] Egress: the top egress line has a destination and a cache or locality answer.
- [ ] Commitments: the steady floor is stated, and the reservation or savings plan coverage is known or marked not checked.
- [ ] Untagged: a finding exists when untagged spend is above 5 percent.

## Each finding
- [ ] ID, finding in one line, service name from the bill.
- [ ] Monthly saving with the formula in the Evidence or in a basis note.
- [ ] Effort S, M or L with one reason.
- [ ] Risk Low, Medium or High with one reason.
- [ ] Evidence: a backticked command and its output, or a resource ID from the bill.
- [ ] The owner who must approve the change.

## The close
- [ ] Total saving written, and compared with spend.
- [ ] Not-checked list written, with the data that would close each item.
- [ ] Checker run on the final findings file, score at least 90, no FAIL.
- [ ] Status line: DONE, DONE_WITH_CONCERNS or BLOCKED, with concerns named.

## Red flags in a draft
These phrases make a finding unusable. Replace each with a number or a resource ID.
- "save a lot", "significant savings", "big win": give the monthly dollar figure.
- "probably idle", "looks unused": give the zero-traffic window.
- "buy reservations for everything": commit only to the steady floor.
- "move everything to cold storage": name the share and the retrieval cost.
- "optimise the cluster": name the resource, the size now and the size after.
- "we will tag later": tagging is a finding with an owner and a date.

## Worked micro example
Bill line: `Compute,i-0a11,OnDemand-Instance-Hours:m5.2xlarge,280.32,env=prod;team=orders`.
Question: is i-0a11 oversized?
Evidence: p95 CPU 11 percent over 14 days from the monitoring export.
Calculation: move to m5.large, price 0.096 per hour against 0.384, so 0.288 × 730 = 210.24 per instance per month.
Finding F1 covers four such instances: 4 × 210.24 = 840.96 per month.
Effort M, because a restart is needed and the orders service has a load test to run first.
Risk Medium, because a size too small under peak load causes errors; the test at twice peak load is the control.
