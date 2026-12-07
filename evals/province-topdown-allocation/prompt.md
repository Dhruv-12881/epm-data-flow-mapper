---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our state govt client: approved budget comes from their treasury system at Province level by Account only (no sector). We project baseline from last year actuals x growth % at Province. Then baseline has to match the approved budget. After that district finance officers enter allocation % to split each province budget across districts and across Sector (Health, Education, Infra, Agri). Then it gets spread monthly using last year phasing. Province head approves, then state finance locks. Dimensions: Account, Entity (State > Province > District), Sector, Fund, Scenario, Version, Period, Years. map the data flow for me, i keep losing track
