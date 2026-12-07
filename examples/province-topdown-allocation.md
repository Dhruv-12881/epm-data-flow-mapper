# Data flow map — Province top-down budget

## Summary
Two streams meet at Province: the **approved budget** (top-down, from treasury, Province × Account only) and the **baseline** (projection: LY actuals × growth %). The meeting point is stage 4, where the baseline must match the approved figure. After that the flow is a **top-down allocation**: District officers enter % across District × Sector, a rule pushes the Province amount down, and a spread phases it monthly. Approval sits at Province head, but entry and push-down happen at District × Sector, so the approval grain needs checking.

## Flowchart
```mermaid
flowchart LR
  subgraph SRC[Treasury / GL]
    S1[1 Approved budget<br/>Province x Account]
    S2[2 LY actuals]
  end
  subgraph CUBE[Plan cube]
    P3[3 Baseline<br/>LY x growth %]
    P4[4 Reconcile<br/>baseline vs approved]
    P6[6 Push-down by %]
    P7[7 Monthly spread<br/>LY phasing]
  end
  subgraph USR[District officers]
    U5[5 Enter % District x Sector]
  end
  subgraph APR[Approval]
    A8{{8 Province head approves}}
    A9{{9 State finance locks}}
  end
  F0[? Fund source]
  S2 --> P3 --> P4
  S1 --> P4 --> U5 --> P6 --> P7 --> A8 --> A9
  F0 -.-> P6
```

## Stage ledger
| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Load approved budget | Top-down | Treasury | Load | Plan / Approved_Target (proposed) | TBD DM location | Admin | All | Province × Account |
| 2 | Load LY actuals | Projection base | GL | Load | Actual / Final | TBD DM location | Admin | All | District × Account (ASSUMPTION) |
| 3 | Baseline | Projection | 2, growth % | LY × growth | Plan / Working | TBD rule | Admin (growth %) | State finance | Province × Account |
| 4 | Reconcile | Meeting point | 1, 3 | Compare + resolve | Plan / Working | TBD rule | State finance | Province head | Province × Account |
| 5 | Allocation % | Top-down allocation | Form | Manual entry | Plan / Working | TBD form | District officer | Province head | District × Sector (%) |
| 6 | Push-down | Top-down allocation | 4, 5 | Province × % | Plan / Working | TBD rule | System | District officer | District × Sector × Account |
| 7 | Monthly spread | Projection | 6, LY phasing | Spread | Plan / Working | TBD rule | System | District officer | + Jan–Dec |
| 8 | Approve | Approval | 7 | Promote | Plan / Working | Approvals (TBD planning unit hierarchy) | Province head | State finance | Province |
| 9 | Lock | Approval | 8 | Lock / copy | Plan / Final | TBD | State finance | All | State |

## Grain matrix
| # | Account | Entity | Sector | Fund | Period | Years | Scenario | Version |
|---|---|---|---|---|---|---|---|---|
| 1 | lvl0 | Province | — (none) | — (none) | YearTotal | FY | Plan | Approved_Target |
| 2 | lvl0 | District | ? | ? | Jan–Dec | FY-1 | Actual | Final |
| 3 | lvl0 | Province | — | — | YearTotal | FY | Plan | Working |
| 4 | lvl0 | Province | — | — | YearTotal | FY | Plan | Working |
| 5 | n/a (one % for all accounts?) | District | lvl0 | — | YearTotal | FY | Plan | Working |
| 6 | lvl0 | District | lvl0 | ? | YearTotal | FY | Plan | Working |
| 7 | lvl0 | District | lvl0 | ? | Jan–Dec | FY | Plan | Working |
| 8 | lvl0 | Province (approval unit) | lvl0 | ? | Jan–Dec | FY | Plan | Working |
| 9 | lvl0 | State | lvl0 | ? | Jan–Dec | FY | Plan | Final |

**Grain breaks**
- 2→3 Entity District→Province: bridged by stage 3 (aggregate then project), TBD rule.
- 1→4 Sector and Fund empty on the approved budget: which member holds them (No_Sector / No_Fund)? → gap.
- 4→6 Entity Province→District, Sector none→lvl0: bridged by stage 6 push-down (TBD rule).
- 5→6 Account: % is not by Account, so one % applies to all accounts? → gap.
- 6 Fund appears with no source stage → gap.
- 6→7 Period YearTotal→Jan–Dec: bridged by stage 7 spread.
- 7→8 Entity District→Province: approval unit is coarser than entry grain → gap (check 12).

## Gap check coverage
| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without bridge | Gap | Fund, Account in % |
| 2 Empty upstream, populated downstream | Gap | Sector, Fund on approved budget |
| 3 Meeting point resolution | Gap | Baseline vs approved method unknown |
| 4 % total 100 | Gap | Not stated |
| 5 Rounding residual | Gap | Not stated |
| 6 Upstream change after work | Gap | Approved budget revision |
| 7 Base data | Gap | LY actuals vs LY final budget for phasing |
| 8 Driver / block existence | Gap | % at District × Sector needs blocks for every Account |
| 9 Rule sequence | Gap | 3→4→6→7 on-demand or on-save? |
| 10 Version promotion | Gap | Working→Final at lock |
| 11 Write access | Gap | Can District officers edit Province target? |
| 12 Approval grain | Gap | Entry at District, approval at Province |
| 13 Locking | Gap | Lock at State level only? |
| 14 Currency / units | N/A | Single currency (ASSUMPTION) |
| 15 Cross-cube pushes | N/A | Single cube |
| 16 Output fit | Gap | Does treasury need data back? |
| 17 Audit trail | Gap | Keep % and target to trace |

## Gap questions
**Blocker**
- Which members hold the approved budget for Sector and Fund before allocation (No_Sector / No_Fund)?
- How is Fund filled in at District × Sector — a separate %, a mapping, or a fixed member?
- If baseline and approved budget differ, do we scale the baseline, plug the difference to one account, or send it back to Province?
- Is the allocation % one value per District × Sector for all accounts, or by account group?
- Should the planning unit hierarchy be Province (with District as children) so the Province head approves what District officers entered?

**Clarify**
- Must District × Sector % total 100 per Province, and what happens if a District leaves it blank?
- Which member absorbs the rounding residual after push-down and spread?
- If treasury revises the approved budget after allocation, is the push-down rerun, and does it keep the entered %?
- Is phasing based on LY actuals or LY budget, and are one-off months removed?
- In what order do rules 3, 4, 6 and 7 run, and who triggers them?
- Can District officers see and change only their own District, with the Province target read-only?
- At lock, is Working copied to Final, and what is locked — the whole State or Province by Province?

**Nice-to-have**
- Does treasury need the final District × Sector budget sent back?
- Should % and target be stored so any District number can be traced back?

## Assumptions
- ASSUMPTION: LY actuals are available at District × Account.
- ASSUMPTION: Single currency, single cube.
- ASSUMPTION: Allocation % is annual, not monthly.
