# Data flow map — Workforce with BU caps

## Summary
The main stream is **driver-based bottom-up**: HCM loads employees monthly, OWP_Calculate_Compensation calculates cost, and department heads add TBH. HR's cap is a **bottom-up with cap (ceiling check)**, not an allocation: nothing is pushed down; the Dept plans are summed to BU and compared with the cap. That comparison (stage 6) is the meeting point. The approved result is a **cross-cube push** to Financials, where Employee, Job and Property collapse to Account × Entity.

## Flowchart
```mermaid
flowchart LR
  subgraph SRC[Oracle HCM]
    H1[1 Monthly load<br/>employee, job, grade, salary]
  end
  subgraph WF[Workforce cube]
    W2[2 OWP_Calculate_Compensation]
    W3[3 Dept adds TBH]
    W5[5 Sum Dept to BU,<br/>compare with cap]
  end
  subgraph HR[HR]
    C4[4 HC and comp cap per BU]
  end
  subgraph CTRL[BU controller]
    X6{{6 Cut if over cap,<br/>approve}}
  end
  subgraph FIN[Financials cube]
    F7[7 Data map to Account x Entity]
  end
  H1 --> W2 --> W3 --> W5
  C4 --> W5 --> X6 --> F7
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | HCM load | Load | HCM | Load | Forecast / Working | TBD integration | Admin | Dept head | Employee × Job × Dept |
| 2 | Compensation | Driver-based | 1 | Calc | Forecast / Working | OWP_Calculate_Compensation | System | Dept head | + comp accounts × months |
| 3 | TBH | Driver-based | Form | Manual | Forecast / Working | TBD form | Dept head | BU controller | TBH employee × Job × Dept |
| 4 | Caps | Bottom-up with cap | HR | Manual | Forecast / Cap (proposed) | TBD form | HR | BU controller | BU × HC, Total comp |
| 5 | Compare | Meeting point | 3, 4 | Aggregate + compare | Forecast / Working | TBD rule | System | BU controller, HR | BU |
| 6 | Cut / approve | Bottom-up with cap | 5 | Manual edit | Forecast / Working | Approvals (TBD) | BU controller | HR | Employee / TBH |
| 7 | Push to Financials | Cross-cube push | 6 | Data map | Forecast / Working | TBD data map | Admin / on approval | Finance | Account × Entity |

## Grain matrix
| # | Employee | Job | Entity | Account | Property | Period | Years | Scenario | Version |
|---|---|---|---|---|---|---|---|---|---|
| 1 | lvl0 | lvl0 | Dept | lvl0 | lvl0 | Jan–Dec | FY | Forecast | Working |
| 2 | lvl0 | lvl0 | Dept | Comp lvl0 | lvl0 | Jan–Dec | FY | Forecast | Working |
| 3 | TBH members | lvl0 | Dept | Comp lvl0 | lvl0 | Jan–Dec | FY | Forecast | Working |
| 4 | Total | Total | BU | HC, Total comp | n/a | YearTotal? | FY | Forecast | Cap |
| 5 | Total | Total | BU | HC, Total comp | Total | YearTotal? | FY | Forecast | Working |
| 6 | lvl0 | lvl0 | Dept | Comp lvl0 | lvl0 | Jan–Dec | FY | Forecast | Working |
| 7 | n/a | n/a | Dept | lvl0 (mapped) | n/a | Jan–Dec | FY | Forecast | Working |

**Grain breaks**
- 3→5 Employee/Job/Dept → Total/BU: bridged by stage 5 aggregate (TBD rule).
- 4 vs 5 Period: cap grain (annual?) vs plan (monthly) → gap.
- 5→6: breach found at BU, but cuts are made at Employee — no rule bridges this; it's manual → gap (who decides which employees).
- 6→7 Employee, Job, Property → n/a: bridged by data map; unmapped members → gap.

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Cap period grain, cut decision |
| 2 Empty upstream, populated downstream | OK | — |
| 3 Meeting point resolution | Gap | Hard vs soft cap |
| 4 % total 100 | N/A | No allocation |
| 5 Rounding residual | N/A | No allocation |
| 6 Upstream change after work | Gap | Monthly HCM reload vs planner edits |
| 7 Base data | Gap | Which HCM snapshot month |
| 8 Driver / block existence | Gap | TBH needs job/grade defaults |
| 9 Rule sequence | Gap | Compensation calc before compare |
| 10 Version promotion | Gap | Not stated |
| 11 Write access | Gap | Can Dept heads change HCM-loaded salary? |
| 12 Approval grain | Gap | Approval at BU; entry at Dept |
| 13 Locking | Gap | Not stated |
| 14 Currency / units | N/A | Single currency (ASSUMPTION) |
| 15 Cross-cube pushes | Gap | Trigger, Property handling |
| 16 Output fit | OK | Account × Entity matches Financials |
| 17 Audit trail | Gap | Cuts not traceable to cap breach |

## Gap questions
**Blocker**
- Is the cap hard (blocks submission) or soft (flags only), and how is a breach shown — validation rule on save, report, or dashboard?
- When a BU is over the cap, does the BU controller edit individual employees and TBH, or post a top-side adjustment?
- When HCM reloads each month, does it overwrite planner changes to existing employees (salary, end dates)?

**Clarify**
- Is the cap annual or monthly, and on headcount, FTE, or both?
- Which HCM snapshot month is the base for the forecast?
- Must compensation be recalculated before the cap comparison runs — on save or on demand?
- Does the data map run on approval or on a schedule, and which accounts does it include?
- How are Property and Job dropped in Financials — any reporting lost?
- Is the planning unit hierarchy at BU with Dept children?
- Is Working copied to a Final version after approval, and is the Workforce cube locked?

**Nice-to-have**
- Should cuts be tagged with a reason so they can be traced to a cap breach?
- Can Dept heads see the BU cap while planning?

## Assumptions
- ASSUMPTION: Scenario is Forecast; caps stored in a separate Cap version.
- ASSUMPTION: Single currency.
- ASSUMPTION: TBH uses job/grade defaults for compensation.
