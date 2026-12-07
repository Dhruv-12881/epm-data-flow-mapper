# Data flow map — skeleton (first pass)

## Answer these first
These four answers decide the whole design; the map below is a skeleton until then.
- How does the approved Excel budget get into EPM — file load through Data Management, Smart View submit, or typed into a form?
- How is the Region budget pushed to cost centres — LY actual weights, % entered by someone, or cost centre owners plan bottom-up up to the Region total?
- Is the Excel budget by account and month, or one total per Region?
- Does approval happen only in Excel, or also in EPM after the push-down?


## Summary
Only two stages are known: GL actuals load from Fusion, and the budget is approved in Excel at Region level. How the Excel budget gets into EPM and how it reaches cost centres are both unknown, so this is a skeleton. The likely pattern is a **top-down allocation** from Region to cost centre, but that is not confirmed. Answer the Blocker questions first; the map will fill in from there.

## Flowchart
```mermaid
flowchart LR
  subgraph SRC[Sources]
    S1[1 GL actuals - Fusion]
    S2[2 Approved budget - Excel, Region]
  end
  subgraph EPM[Plan cube]
    P3[3 Load actuals]
    P4[4 ? Excel budget into EPM]
    P5[5 ? Region to cost centre]
  end
  S1 --> P3
  S2 -.-> P4 -.-> P5
  P3 -.-> P5
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | GL actuals | Load | Fusion | — | — | — | — | — | — |
| 2 | Approved budget | Top-down | Excel | — | — | — | Client finance | — | Region |
| 3 | Load actuals | Load | 1 | Load | Actual / Final (ASSUMPTION) | TBD DM location | Admin | ? | Cost centre × Account (ASSUMPTION) |
| 4 | Budget into EPM | ? | 2 | ? (file load / Smart View / form) | Plan / ? | TBD | ? | ? | Region × ? |
| 5 | Region → cost centre | Top-down allocation? | 4 (and 3?) | ? (LY weights / manual % / entry) | Plan / ? | TBD rule | ? | ? | Cost centre |

## Grain matrix
| # | Account | Entity | Period | Years | Scenario | Version |
|---|---|---|---|---|---|---|
| 1 | lvl0 | Cost centre (ASSUMPTION) | Months | FY-1 | n/a | n/a |
| 2 | ? (total or by account) | Region | ? | FY | n/a | n/a |
| 3 | lvl0 | Cost centre | Months | FY-1 | Actual | Final |
| 4 | ? | Region | ? | FY | Plan | ? |
| 5 | ? | Cost centre | ? | FY | Plan | ? |

**Grain breaks**
- 4→5 Entity Region → Cost centre: no known bridge → gap.
- 2→4 Account and Period: unknown whether Excel is by account/month → gap.

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Region → cost centre |
| 2 Empty upstream, populated downstream | Gap | Account / Period on Excel |
| 3 Meeting point resolution | Gap | Unknown if bottom-up exists |
| 4 % total 100 | Gap | If % used |
| 5 Rounding residual | Gap | If allocated |
| 6 Upstream change after work | Gap | Revised Excel budget |
| 7 Base data | Gap | If LY weights used |
| 8 Driver / block existence | N/A | Too early |
| 9 Rule sequence | N/A | Too early |
| 10 Version promotion | Gap | Not stated |
| 11 Write access | Gap | Who enters what |
| 12 Approval grain | Gap | Is approval only in Excel? |
| 13 Locking | N/A | Too early |
| 14 Currency / units | Gap | Multi-currency regions? |
| 15 Cross-cube pushes | N/A | Unknown |
| 16 Output fit | Gap | Writeback to Fusion? |
| 17 Audit trail | N/A | Too early |

## Gap questions
**Blocker**
- See *Answer these first* above — are those four answered?
**Clarify**
- Is Region a parent of cost centres in the Entity hierarchy, or a separate dimension?
- If % or weights are used, must they total 100 per Region, and where does the rounding go?
- If the Excel budget is revised, is the push-down rerun?
- Are any regions in other currencies?
- Who can enter or change data at cost centre level?

**Nice-to-have**
- Should the final budget be written back to Fusion?

## Assumptions
- ASSUMPTION: GL actuals are at cost centre × account, monthly.
- ASSUMPTION: Region is a parent of cost centres in Entity.
- ASSUMPTION: Only the standard dimensions exist so far; no custom dimensions were mentioned.
