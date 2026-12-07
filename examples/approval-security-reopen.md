# Data flow map — monthly forecast approval with reopen

## Summary
This is a bottom-up forecast with no allocation: cost centre managers enter data, and it moves up through two approval levels (Region, then CFO) before being locked. The patterns are a **projection** seeded from actuals plus a **meeting point** at each approval, where the reviewer accepts or sends back. Two places need design: **reopening** one region after the CFO total is already approved, and the **month-end actuals load** landing in months that may already be locked. Write access changes at every stage, so it is shown per stage.

## Flowchart
```mermaid
flowchart LR
  subgraph ERP[Oracle ERP Cloud]
    S1[1 Month-end actuals]
  end
  subgraph CC[Entity managers]
    E2[2 Seed forecast from actuals]
    E3[3 Enter forecast<br/>cost centre]
  end
  subgraph REG[Region managers]
    R4{{4 Review and approve region}}
  end
  subgraph CFO
    C5{{5 Approve total}}
    L6[6 Lock]
    O7[7 Reopen one region]
  end
  S1 --> E2 --> E3 --> R4 --> C5 --> L6
  R4 -.->|send back| E3
  L6 --> O7 -.->|revise| E3
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Load actuals | Load | ERP Cloud | Month-end load | Actual / Final | TBD DM location | Admin (integration) | All | Cost centre × Account × closed month |
| 2 | Seed forecast | Projection | 1 | Copy / trend | Forecast / Working | TBD rule | System | Entity manager | Cost centre × Account × open months |
| 3 | Enter forecast | Bottom-up | Form | Manual | Forecast / Working | TBD form | Entity manager (own cost centre) | Region manager | Cost centre × Account × open months |
| 4 | Region approval | Meeting point | 3 | Approve / send back | Forecast / Working | Approvals — planning unit = Region (TBD hierarchy) | Region manager (review only, or edit?) | CFO | Region |
| 5 | CFO approval | Meeting point | 4 | Approve / send back | Forecast / Working | Approvals | CFO | All | Total |
| 6 | Lock | Approval | 5 | Lock + copy | Forecast / Final (proposed) | TBD (approval state or rule) | Nobody | All | Total |
| 7 | Reopen region | Approval | 6 | Reject one planning unit | Forecast / Working | Approvals (TBD) | Entity managers of that region again | CFO | One Region |

## Grain matrix
| # | Account | Entity | Period | Years | Currency | Scenario | Version |
|---|---|---|---|---|---|---|---|
| 1 | lvl0 | Cost centre | Closed month | FY | Local | Actual | Final |
| 2 | lvl0 | Cost centre | Open months | FY | Local | Forecast | Working |
| 3 | lvl0 | Cost centre | Open months | FY | Local | Forecast | Working |
| 4 | lvl0 | Region (approval unit) | Open months | FY | Local / reporting? | Forecast | Working |
| 5 | lvl0 | Total | Open months | FY | Reporting? | Forecast | Working |
| 6 | lvl0 | Total | All months | FY | All | Forecast | Final (proposed) |
| 7 | lvl0 | One Region | Open months | FY | Local | Forecast | Working |

**Grain breaks**
- 3→4 Entity Cost centre → Region: bridged by the planning unit hierarchy (stage 4), TBD.
- 4→5 Currency: regions in local currency, CFO sees a total — conversion step not named → gap.
- 1→2 Period: closed months come from actuals, open months from forecast — which month boundary, and who moves it → gap.
- 6→7 Entity Total → one Region: reopening one unit inside an approved total → gap (what happens to Total's status).

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Currency to total, month boundary |
| 2 Empty upstream, populated downstream | OK | — |
| 3 Meeting point resolution | Gap | Can reviewers edit or only send back |
| 4 % total 100 | N/A | No allocation |
| 5 Rounding residual | N/A | — |
| 6 Upstream change after work | Gap | Actuals load into a month in approval |
| 7 Base data | Gap | Seed method for open months |
| 8 Driver / block existence | OK | Cost centre × Account loaded by actuals |
| 9 Rule sequence | Gap | Seed before entry; FX before CFO view |
| 10 Version promotion | Gap | Working → Final at lock, again after reopen |
| 11 Write access | Gap | Region manager edit rights |
| 12 Approval grain | OK | Region planning unit over cost centres |
| 13 Locking | Gap | Lock by approval state or by period |
| 14 Currency / units | Gap | Where conversion happens |
| 15 Cross-cube pushes | N/A | Single cube |
| 16 Output fit | OK | Reporting on Financials |
| 17 Audit trail | Gap | Keep history of what changed after reopen |

## Gap questions
**Blocker**
- When the CFO sends one region back, does the CFO total go back to "not approved", and do the other regions stay locked?
- When month-end actuals load, do they overwrite forecast in a month that is locked or still in approval, and who moves the actual/forecast boundary?
- Can region managers edit cost centre numbers during review, or only approve or send back?

**Clarify**
- Is the open forecast seeded from actuals (copy last month, trend) or entered from blank?
- Is the lock done through approval status only, or also by closing the period for the Forecast scenario?
- After a reopened region is re-approved, is Working copied to Final again for all regions or only that one?
- Where is currency converted to the reporting currency — before region approval or before CFO approval?
- Can entity managers see other cost centres in their region?

**Nice-to-have**
- Should a revision after reopen keep the earlier approved figures in a separate version for comparison?

## Assumptions
- ASSUMPTION: Planning unit hierarchy is Region with cost centres below it.
- ASSUMPTION: Each region has one local currency.
- ASSUMPTION: Forecast covers the open months of the current fiscal year only.
