# EPM Data Flow Mapper

A Claude skill that maps how budget and forecast data moves through an Oracle EPM (EPBCS / PBCS) application, from source load to approval and reporting, and finds the missing points before build or UAT.

Most design gaps in an EPM project are not missing features. They are places where one stage writes data at one level (Province, No Sector, YearTotal) and the next stage expects another (District × Sector, monthly), with no rule or person owning the step in between. This skill follows the numbers through every stage so those places become visible.

## What it produces

1. **Summary**: the flow patterns involved and where top-down and bottom-up data meet
2. **Mermaid flowchart(s)**: swimlanes by system or role; an overview plus sub-flows for multi-cube apps
3. **Stage ledger**: input, method, scenario/version, artifact, who writes and who reads, output grain
4. **Grain matrix**: stages × dimensions, with every change of level listed and bridged or flagged
5. **Gap check coverage**: 17 standard checks, each marked Gap / OK / N/A
6. **Gap questions**: grouped Blocker / Clarify / Nice-to-have, ready to send to the client
7. **Assumptions**: everything not stated, labelled

When the input is vague, it switches to **skeleton mode**: the questions come first, and unknown steps show as `?` boxes instead of guesses.

## Flow patterns covered

Top-down allocation · bottom-up with cap · envelope vs requests · projection / trend · driver-based · reconciliation · cross-cube push · rolling window · approval chain and reopen · actual / forecast boundary. See [`references/flow-patterns.md`](references/flow-patterns.md).

## Repository layout

```
SKILL.md                       skill instructions
references/flow-patterns.md    patterns and their typical traps
scripts/check_output.py        structural self-check for an output
evals/                         6 test scenarios with graders
examples/                      output produced for each scenario
```

## Self-check

```bash
python3 scripts/check_output.py examples/province-topdown-allocation.md \
  "Account,Entity,Sector,Fund,Scenario,Version,Period,Years"
```

It checks that the Mermaid diagrams render (if `mmdc` is installed) and stay readable, that every dimension and every stage appears in the grain matrix, stage numbering, the 17-row coverage table, grouped questions and the assumptions section. It does not judge whether the questions are the right ones.

## Testing

Built over three test iterations on six scenarios (province top-down allocation, workforce headcount cap, capex envelope vs requests, vague input, multi-cube FP&A, approval with reopen). Pass rate went 52% → 90% → 100% (79/79 checks); the last scenario was held out until the final round. The tests were run and the judgement-based checks graded by the same model that wrote the skill, so they are a sanity check rather than an independent benchmark.

## Install

Download `SKILL.md`, `references/` and `scripts/` into a folder named `epm-data-flow-mapper`, zip it, and upload it as a skill in Claude, or place it in `~/.claude/skills/` for Claude Code.

All scenarios and examples are client-neutral.
