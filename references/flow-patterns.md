# Flow patterns and their typical traps

Name every pattern present. A real flow usually combines two or three.

## Top-down allocation
A total set at a high level is pushed down by % or weights.
- Who enters the %, at which grain, and must it total 100 per parent?
- Where does the high-level total sit before push-down (No_X members for dims it lacks)?
- Rounding residual — which member absorbs it?
- If the total changes after push-down: rerun, and does it overwrite?

## Bottom-up with cap (ceiling check)
Users plan in detail; a higher level sets a cap; breaches must be cut. This is not an allocation: nothing is pushed down — the plan is compared up against the cap.
- How is a breach detected (validation on save, rule, report, dashboard)?
- Is the cap hard (blocks submit) or soft (flag only)?
- Who cuts, and do they edit users' detail or apply a top-side adjustment?
- Cap grain vs plan grain (annual vs monthly, BU vs Dept).

## Envelope vs requests (prioritisation)
A fixed budget envelope meets a list of requests ranked until the envelope is used (capex, projects, initiatives).
- How is priority set (score, rank, manual)?
- What happens to requests that do not fit (deleted, separate version, deferred year)?
- Is the envelope compared on cost, cash or a phased amount?

## Projection / trend
History drives the baseline (LY × growth, n-month average, run-rate).
- Exactly which scenario/version/periods is the base? One-offs removed?
- When the base is re-loaded (actuals refresh), is the projection recalculated?

## Driver-based
Volume × rate, headcount × salary, assets × depreciation.
- Do all driver intersections exist and get populated?
- Which drivers are user input vs loaded vs calculated?

## Reconciliation / meeting point
Two numbers for the same thing must agree (baseline vs approved, plan vs cap, sum of cubes vs total).
- Resolution method: scale, plug to a member, send back, cut.
- Who signs off the remaining difference?

## Cross-cube push
Data map / smart push / integration from one cube to another (Workforce → Financials, BSO → ASO reporting).
- Which dimensions collapse or are dropped, and where do they land in the target?
- Trigger and timing (on save, on approval, scheduled), and order between several source cubes.
- What happens if a source cube is reopened after the push?
- Currency: converted before or after the push?

## Rolling window
Forecast covers N months crossing fiscal years.
- Years × Period handling across the boundary, and how the window moves each month.
- Which months are actual vs forecast after each roll?

## Approval chain and reopen
Data climbs through review levels (cost centre → region → total) and is locked at the top.
- Can a reviewer edit, or only approve / send back?
- Planning unit hierarchy: same Entity levels as data entry?
- Reopening one unit after the top is approved: does the total's status reset? Do sibling units stay locked?
- Lock by approval state, by closing the period, or both? Working → Final copy after each re-approval?

## Actual / forecast boundary
Closed months hold actuals, open months hold forecast, and the boundary moves every month end.
- Who moves the boundary, and when (before or after the actuals load)?
- Does an actuals load overwrite a month that is in approval or locked?
- Are forecast months seeded from the latest actuals, and is that rerun after each load?
