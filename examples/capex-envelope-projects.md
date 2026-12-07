# Data flow map — Capex envelope vs requests

## Summary
Two streams meet: the CFO's **envelope** per BU (top-down) and plant managers' **asset requests** (bottom-up at Asset Detail). They meet at stage 3, **envelope vs requests** prioritisation. Approved assets drive **driver-based** depreciation from the in-service month, then a **cross-cube push** to Financials P&L and balance sheet. Some assets also live in the Projects module, so the same cost could reach Financials twice.

## Flowchart
```mermaid
flowchart LR
  subgraph CFO
    E1[1 Envelope per BU]
  end
  subgraph PLANT[Plant managers]
    R2[2 Asset requests]
  end
  subgraph PRJ[Projects module]
    P6[6 Project-linked assets]
  end
  subgraph CAP[Capital cube]
    C3[3 Rank requests vs envelope]
    A4{{4 Finance approves}}
    C5[5 Depreciation from in-service month]
  end
  subgraph FIN[Financials]
    F7[7 P&L and balance sheet]
  end
  Q[? Double-count check]
  E1 --> C3
  R2 --> C3 --> A4 --> C5 --> F7
  P6 -.-> Q -.-> F7
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Envelope | Envelope vs requests | CFO | Manual | Plan / Envelope (proposed) | TBD form | CFO | Finance | BU × total capex |
| 2 | Requests | Envelope vs requests | Form | Manual | Plan / Requested (proposed) | TBD form | Plant manager | Finance | Plant × Asset Class × Asset Detail × in-service month |
| 3 | Rank vs envelope | Meeting point | 1, 2 | Rank + cumulative sum | Plan / Requested | TBD rule | Finance | CFO | BU × Asset Detail |
| 4 | Approve | Approval | 3 | Approve / reject | Plan / Approved (proposed) | Approvals (TBD) | Finance | Plant manager | Asset Detail |
| 5 | Depreciation | Driver-based | 4 | Calc | Plan / Approved | TBD rule | System | Finance | Asset Detail × months |
| 6 | Project assets | Cross-cube push | Projects | Capitalise | Plan / Working | TBD | Project manager | Finance | Project × Asset |
| 7 | Push to Financials | Cross-cube push | 5 (and 6?) | Data map | Plan / Approved | TBD data map | Admin | Finance | Entity × Account (P&L, BS) |

## Grain matrix
| # | Entity | Account | Asset Class | Asset Detail | Project | Period | Years | Scenario | Version |
|---|---|---|---|---|---|---|---|---|---|
| 1 | BU | Total capex | Total | Total | n/a | YearTotal | FY27 | Plan | Envelope |
| 2 | Plant | Cost | lvl0 | lvl0 | No_Project (proposed)? | In-service month | FY27 | Plan | Requested |
| 3 | BU | Cost | lvl0 | lvl0 | ? | YearTotal | FY27 | Plan | Requested |
| 4 | Plant | Cost | lvl0 | lvl0 | ? | In-service month | FY27 | Plan | Approved |
| 5 | Plant | Dep, Accum dep | lvl0 | lvl0 | ? | Jan–Dec | FY27+ | Plan | Approved |
| 6 | Plant | Cost | lvl0 | lvl0 | lvl0 | Months | FY27 | Plan | Working |
| 7 | Plant | Dep, NBV, Capex lvl0 | n/a | n/a | n/a | Jan–Dec | FY27+ | Plan | Approved |

**Grain breaks**
- 1 vs 3 Entity BU vs Plant: requests summed to BU for comparison, bridged by stage 3 (TBD rule).
- 2→3 Period in-service month → YearTotal: envelope compared on annual cost; is it cost or cash? → gap.
- 2→4 Version Requested → Approved: how rejected requests are kept → gap.
- 5 Years FY27 → FY27+: depreciation runs into later years; does Financials hold out-years? → gap.
- 6→7 Project: no rule shows how project assets avoid also coming through stage 5 → gap.

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Project link, out-years |
| 2 Empty upstream, populated downstream | Gap | Project on requests |
| 3 Meeting point resolution | Gap | Requests that don't fit |
| 4 % total 100 | N/A | No allocation |
| 5 Rounding residual | N/A | — |
| 6 Upstream change after work | Gap | Envelope cut after approval |
| 7 Base data | N/A | No history used |
| 8 Driver / block existence | Gap | Dep method per Asset Class |
| 9 Rule sequence | Gap | Depreciation on approval or on save |
| 10 Version promotion | Gap | Requested → Approved copy |
| 11 Write access | Gap | Can plant managers edit after approval? |
| 12 Approval grain | Gap | Approve per asset or per BU |
| 13 Locking | Gap | Not stated |
| 14 Currency / units | N/A | ASSUMPTION single currency |
| 15 Cross-cube pushes | Gap | Projects and Capital both to Financials |
| 16 Output fit | Gap | Cash flow (capex) vs P&L/BS |
| 17 Audit trail | Gap | Why a request was rejected |

## Gap questions
**Blocker**
- How do Projects and Capital avoid sending the same asset to Financials twice — is the asset planned in one place only?
- What happens to requests that don't fit the envelope — deleted, kept in a Rejected version, or moved to next year?
- Is the envelope compared with total cost in FY27, or with cash spend phased by month?

**Clarify**
- How is priority set — score, manual rank by Finance, or first-come?
- What depreciation method and in-service convention (full month, half month) apply per Asset Class?
- If the CFO lowers the envelope after approval, which approved assets are removed?
- Are requests copied from Requested to Approved, or approved in place?
- Can plant managers edit a request after approval?
- Does approval happen per asset or per BU?
- Does Financials hold the depreciation years after FY27?

**Nice-to-have**
- Should rejected requests keep a reason code?
- Should capex also feed the cash flow statement?

## Assumptions
- ASSUMPTION: Plant is a level below BU in Entity.
- ASSUMPTION: Single currency.
- ASSUMPTION: Requests not linked to a project use a No_Project member.
