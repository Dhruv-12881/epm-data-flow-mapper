---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Monthly forecast in Financials. Entity managers (cost centre level) enter forecast, region managers review and approve, then CFO approves the total. After CFO approval data is locked. But sometimes CFO sends one region back after approval to revise. Actuals for closed months come from Oracle ERP Cloud every month end. Dims: Account, Entity (Total > Region > Cost Centre), Scenario, Version, Period, Years, Currency. Map the data flow including who can edit what at each step
