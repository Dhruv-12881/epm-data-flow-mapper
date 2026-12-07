---
name: epm-data-flow-mapper
description: Map how budget/forecast data flows through an Oracle EPM (EPBCS/PBCS) application end to end — source loads, top-down targets, projections, reconciliation, allocation %, spreads, caps, cross-cube pushes, approval and locking — as a flowchart, stage ledger, grain matrix and gap questions. Use whenever the user is losing track of an EPM process, asks where a number comes from or goes, wants the data flow visualised, is onboarding to a new EPM project, or describes a multi-step budget process, even if they don't say "data flow".
---

# EPM Data Flow Mapper

Most missing points in an EPM design are not missing features — they are places where one stage writes data at one level and the next stage expects another level, with nobody owning the step in between. This skill follows the numbers through every stage so those places become visible. Other pipeline skills (solution design, dimensions, rules, integration, security) each design one component; this one checks how they join.

## Step 0 — Decide how much is known
Read the input (requirements, solution design, rule list, or the user's own words).
- **Enough known** (most stages have an input, a method and a level): go straight to the full map.
- **Mostly unknown** (the user is unsure how data moves between key stages): use **skeleton mode**. Put 3–5 Blocker questions at the very top of the answer, before any diagram, then give a skeleton map in which every unknown step is a `?` node with dashed edges and every guess is marked `ASSUMPTION`. A skeleton that shows the holes is more useful than a confident guess that later turns out wrong — and the questions come first because answering them is the user's next action.

Do not add dimensions the user did not mention, beyond the standard Account, Entity, Scenario, Version, Period, Years. If you think one is likely, put it in Assumptions rather than in the matrix.

## Step 1 — Recognise the flow pattern(s)
Each stream of data follows a pattern, and each pattern has its own typical traps. Read `references/flow-patterns.md` and name the pattern(s) at play (e.g. top-down allocation, bottom-up with cap, envelope vs requests, driver-based, trend, cross-cube push, approval chain and reopen, actual/forecast boundary). Where a top-down stream meets a bottom-up stream, that **meeting point** is usually where the design is weakest. Make it an explicit stage.

## Step 2 — Stage ledger
Number stages in the order the data actually moves (1, 2, 3 …). Use the same numbers in the ledger, the grain matrix and every diagram, so the reader can move between them. If you add a stage late, renumber rather than appending `12` after `11` for something that happens at step 6.

One row per stage. Columns:

| # | Stage | Pattern | Input | Method | Scenario / Version | Artifact | Writes (role) | Reads (role) | Output grain |
|---|---|---|---|---|---|---|---|---|---|

- Artifact = Data Management location, rule, Groovy, form, data map, pipeline. Use names the user gave; otherwise write `TBD rule` / `TBD form`. Invented names look real and get copied into designs.
- The same goes for members and versions you introduce (a target version, a `No_Sector` member): mark them `(proposed)` the first time they appear, e.g. `Target (proposed)`.
- Writes/Reads = which role can change / see this stage's data. One short entry each. Full security design belongs to epbcs-security-workflow; here it only needs to show who touches each stage.

## Step 3 — Grain matrix (the core check)
Rows = every stage in the ledger, same numbers. Columns = every dimension the user named, plus Scenario, Version, Period and Years even if not named. If the app has several cubes, keep one matrix and write `n/a` where a dimension is not in that cube — leaving a column out hides exactly the breaks this table exists to find.

Cell = the level used: `Province`, `District (lvl0)`, `No_Sector`, `Total`, `YearTotal`, `Jan–Dec`, `FY27–FY28` (for rolling windows), `n/a`.

Under the table, list every **grain break**: each place where a dimension's level changes between a stage and the stage that consumes it. For each, give the bridging step (`stage 6 — TBD push-down rule`) or send it to the gap list. A dimension that is `—`/empty in an upstream stage and populated downstream is a break too (e.g. Fund appears from nowhere).

## Step 4 — Flowchart(s)
Mermaid `flowchart LR` with swimlane subgraphs by system or actor.
- One node per ledger stage, labelled `#` + short name. Approval/lock points as `{{…}}`. Unknown steps as `?` nodes with dashed edges (`-.->`).
- Loops that go back to an earlier stage (send back, reopen, rerun after a change) are drawn as dashed, labelled edges (`R4 -.->|send back| E3`), so the forward path stays readable.
- Draw each data movement once. Label an edge with the artifact only when it adds information.
- **Size limit**: at most 12 stage nodes and about 1.5 edges per node in one diagram. If the flow is bigger, or spans more than one cube, draw an **overview** (one node per cube/module, labelled with the stage range it contains, e.g. `Revenue cube 2–4`; edges = pushes, labelled with their stage number) and then one sub-flow per cube. Large single diagrams look complete but nobody can read them in a meeting.
- Check that every path follows the real order: if currency conversion happens before the push to reporting, no edge may bypass it.

## Step 5 — Gap checks, with coverage
Run every check in the list below and show the result in a coverage table, so the reader can see what was checked and not only what failed:

| Check | Result | Note |
|---|---|---|
| 1 Grain breaks without a bridge | Gap / OK / N/A | … |

Checks:
1. Grain breaks without a bridging step (from Step 3)
2. Dimensions empty upstream but populated downstream — which member holds the data before (No_X)?
3. Meeting point of top-down and bottom-up: how is a mismatch resolved (scale, plug, send back, cut)?
4. Allocation % — must they total 100 per parent? Default when blank?
5. Rounding / residual after allocation or spread — where does it land?
6. Upstream change after downstream work — target/load changes: rerun? overwrite user input?
7. Base data — which scenario/version/periods is history taken from? One-offs excluded?
8. Driver and block existence — will the intersections exist (valid intersections, #Missing)?
9. Rule sequence — what must run before what; on-save vs on-demand vs scheduled?
10. Version promotion — Working → Final/Approved copy: when and by whom?
11. Write access — can lower-level users overwrite the target or each other's data?
12. Approval grain — is the planning unit hierarchy at the same dimension/level as data entry and push-down?
13. Locking — what is frozen after approval, at what grain?
14. Currency / units — consistent across stages and cubes? Where is conversion done?
15. Cross-cube pushes — timing, trigger, dimensions dropped by data maps, reopening after push
16. Output fit — does the final grain match the report or the writeback target?
17. Audit trail — can a final number be traced back to target, % and driver?

Every `Gap` becomes a question in the gap list, grouped:
- **Blocker** — the answer changes the design or the build
- **Clarify** — needed before build, but design survives either answer
- **Nice-to-have** — improvement, not required

Write each as a question the client or team can answer, ending with `?`.

## Output order
In skeleton mode, put the Blocker questions first (under a heading `Answer these first`), then continue with the order below.

1. Summary — 3–4 sentences, naming the pattern(s) and the meeting point
2. Flowchart(s) — overview first if split
3. Stage ledger
4. Grain matrix + grain breaks
5. Gap check coverage table
6. Gap questions (Blocker / Clarify / Nice-to-have)
7. Assumptions — each line starts `ASSUMPTION:`

## Self-check (when a shell is available)
Save the answer as markdown and run `python3 scripts/check_output.py <file.md> "<dimensions>"` (add `--skeleton` in skeleton mode). It checks that diagrams render, size limits, a grain column for every dimension, a grain row for every stage, stage numbering, the 17-row coverage table, grouped questions and the assumptions section. Fix anything it reports before replying. It cannot judge whether the questions are the right ones — that is still your job.

## Notes
- Use the user's own terms for levels and stages (Province, District, Sector).
- Keep client names out unless the user wants them kept.
- If the user wants to edit the diagram with the team, offer to put it on a Whiteboard.
