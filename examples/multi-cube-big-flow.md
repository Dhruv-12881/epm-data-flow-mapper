# Data flow map — multi-cube FP&A

## Summary
SAP actuals load monthly through EPM Integration Agent into four BSO cubes. Revenue is **driver-based** (volume × price at Product × Customer × Entity), OpEx is **projection/trend** (3-month average), and Workforce and Capital are **driver-based** and push their costs into Financials. Everything is converted to USD, approved by region, and then makes a **cross-cube push** to the reporting ASO cube. The forecast is a **rolling window** of 18 months, so it crosses fiscal years. The weakest points are where currency conversion happens and the order of pushes into ASO.

## Flowchart — overview
```mermaid
flowchart LR
  SAP[1 SAP actuals<br/>Integration Agent]
  REV[Revenue cube 2-4]
  WF[Workforce cube 6]
  CAP[Capital cube 7]
  FIN[Financials cube 5, 10]
  FX[11 Convert to USD]
  APR{{12 Region approves}}
  ASO[13 Reporting ASO]
  SAP --> REV & FIN & WF & CAP
  WF -->|8| FIN
  CAP -->|9| FIN
  REV --> FX
  FIN --> FX --> APR --> ASO
```

## Flowchart — Revenue sub-flow (stages 2–4)
```mermaid
flowchart LR
  subgraph SRC[SAP]
    A1[1 Actual volume and price]
  end
  subgraph USR[Sales]
    U[Driver input form]
  end
  subgraph REV[Revenue cube]
    R2[2 Volume forecast]
    R3[3 Price forecast]
    R4[4 Revenue = volume x price]
  end
  A1 --> R2 & R3
  U --> R2 & R3
  R2 & R3 --> R4
```

## Flowchart — cost sub-flow (stages 5–10)
```mermaid
flowchart LR
  subgraph SRC[SAP]
    A1[1 Actual OpEx]
  end
  subgraph WF[Workforce cube]
    W6[6 Compensation calc]
  end
  subgraph CAP[Capital cube]
    C7[7 Depreciation]
  end
  subgraph FIN[Financials cube]
    F5[5 OpEx = 3-month avg]
    F10[10 Total cost]
  end
  A1 --> F5 --> F10
  W6 -->|8 data map| F10
  C7 -->|9 data map| F10
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Load actuals | Load | SAP | Monthly load | Actual / Final | EPM Integration Agent (TBD integration names) | Admin | All | Each cube's lvl0 |
| 2 | Volume forecast | Driver-based | 1, user input | Input + seed from actuals | Forecast / Working | TBD form | Sales | Region head | Product × Customer × Entity × month |
| 3 | Price forecast | Driver-based | 1, user input | Input | Forecast / Working | TBD form | Sales / pricing | Region head | Product × Customer × Entity × month |
| 4 | Revenue | Driver-based | 2, 3 | Volume × price | Forecast / Working | TBD rule | System | Region head | Product × Customer × Entity × month |
| 5 | OpEx trend | Projection | 1 | 3-month average | Forecast / Working | TBD rule | System | Cost centre owners | Account × Entity × month |
| 6 | Compensation | Driver-based | HR data | Calc | Forecast / Working | TBD rule | System | HR | Employee × Job × Entity |
| 7 | Depreciation | Driver-based | Assets | Calc | Forecast / Working | TBD rule | System | Finance | Asset × Entity |
| 8 | Workforce → Financials | Cross-cube push | 6 | Data map | Forecast / Working | TBD data map | Admin | Finance | Account × Entity |
| 9 | Capital → Financials | Cross-cube push | 7 | Data map | Forecast / Working | TBD data map | Admin | Finance | Account × Entity |
| 10 | Total cost in Financials | Aggregate | 5, 8, 9 | Aggregate | Forecast / Working | — | System | Finance | Account × Entity |
| 11 | Convert to USD | Currency | 4, 10 | FX rule | Forecast / Working | TBD rule | System | Finance | + USD |
| 12 | Region approval | Approval | 11 | Approve | Forecast / Working → Final (proposed) | Approvals (TBD) | Region head | CFO | Region |
| 13 | Push to ASO | Cross-cube push | 12 | Data map | Forecast / Final | TBD data maps | Admin | All | ASO lvl0 |

## Grain matrix
| # | Account | Entity | Product | Customer | Currency | Period | Years | Scenario | Version |
|---|---|---|---|---|---|---|---|---|---|
| 1 | lvl0 | lvl0 | lvl0 | lvl0 | Local | Jan–Dec | Actual years | Actual | Final |
| 2 | Volume | lvl0 | lvl0 | lvl0 | n/a | Months | 18-month window (crosses FY) | Forecast | Working |
| 3 | Price | lvl0 | lvl0 | lvl0 | Local | Months | 18-month window | Forecast | Working |
| 4 | Revenue | lvl0 | lvl0 | lvl0 | Local | Months | 18-month window | Forecast | Working |
| 5 | OpEx lvl0 | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 6 | Comp lvl0 | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 7 | Dep lvl0 | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 8 | Comp mapped | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 9 | Dep mapped | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 10 | lvl0 | lvl0 | n/a | n/a | Local | Months | 18-month window | Forecast | Working |
| 11 | lvl0 | lvl0 | lvl0 / n/a | lvl0 / n/a | USD | Months | 18-month window | Forecast | Working |
| 12 | — | Region | — | — | USD | — | — | Forecast | Working→Final |
| 13 | lvl0 | lvl0 | lvl0 or No_Product (proposed) | lvl0 or No_Customer | USD | Months | 18-month window | Forecast | Final |

**Grain breaks**
- 10→13 Product and Customer: Financials has none, ASO has both → which members hold OpEx in ASO (No_Product / No_Customer)? → gap.
- 6/7→8/9 Employee, Job, Asset collapse to Account: bridged by data maps 8 and 9.
- Revenue (stage 4) does not go to Financials: is revenue in the Financials P&L, or only in ASO? → gap.
- 11 Currency Local→USD: bridged by stage 11, but the order with stages 8/9 must be confirmed (convert once, not twice) → gap.
- Years: 18-month window crosses the FY boundary in every stage → gap on Years × Period handling.

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Product/Customer for OpEx in ASO |
| 2 Empty upstream, populated downstream | Gap | Same |
| 3 Meeting point resolution | Gap | Revenue in P&L or only ASO |
| 4 % total 100 | N/A | No allocation |
| 5 Rounding residual | N/A | — |
| 6 Upstream change after work | Gap | Actuals reload mid-forecast |
| 7 Base data | Gap | Which 3 months for the average |
| 8 Driver / block existence | Gap | Product × Customer × Entity sparsity |
| 9 Rule sequence | Gap | 8, 9 before 10 before 11 before 13 |
| 10 Version promotion | Gap | Working→Final at approval |
| 11 Write access | Gap | Sales vs region heads |
| 12 Approval grain | Gap | Region vs Entity lvl0 entry |
| 13 Locking | Gap | Lock per region or all |
| 14 Currency / units | Gap | Convert in BSO or ASO |
| 15 Cross-cube pushes | Gap | Push order, reopen after push |
| 16 Output fit | OK | ASO is the reporting target |
| 17 Audit trail | Gap | Trace USD back to local and drivers |

## Gap questions
**Blocker**
- Is currency converted in each BSO cube before the push to ASO, or once inside ASO?
- In what order do the cubes push into ASO, who triggers it, and what happens if a cube is reopened after its push?
- Which members hold OpEx, compensation and depreciation for Product and Customer in ASO (No_Product / No_Customer)?
- How are Years × Period handled for an 18-month window that crosses fiscal years, and how does the window move each month?

**Clarify**
- Does revenue also go into the Financials P&L, or only into ASO?
- Which three months feed the OpEx average, and are one-off items removed?
- When actuals reload during the forecast cycle, is the trend recalculated?
- Are volume and price both entered at Product × Customer × Entity, or is price at a higher level?
- Does region approval cover all four cubes together or each cube separately?
- Is Working copied to Final on approval?

**Nice-to-have**
- Should FX rates be loaded from SAP automatically?
- Can every USD number in ASO be traced back to local currency and drivers?

## Assumptions
- ASSUMPTION: Workforce and Capital costs reach ASO only through Financials, not directly.
- ASSUMPTION: Region is a parent level in Entity.
- ASSUMPTION: Volume is in units and has no currency.
