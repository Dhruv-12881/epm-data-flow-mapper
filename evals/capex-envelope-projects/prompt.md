---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Capital module design. CFO gives capex envelope per Business Unit for FY27. Plant managers request new assets (asset class, cost, in-service month). Finance prioritises requests and approves until the envelope is used. Approved assets drive depreciation which flows to Financials P&L and balance sheet. Some assets are tied to projects in Projects module too. Dims: Entity, Account, Asset Class, Asset Detail, Project, Scenario, Version, Period, Years. map it
