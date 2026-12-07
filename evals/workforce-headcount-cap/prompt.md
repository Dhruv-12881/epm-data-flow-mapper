---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Workforce project. Employee data comes from Oracle HCM every month (employee, job, grade, salary) into OWP. We run OWP_Calculate_Compensation to get salary, benefits, taxes. Department heads add TBH new hires. HR then gives a headcount cap and total comp cap per Business Unit, and if dept plans go over, BU controller has to cut. Final comp pushes to Financials cube at Account x Entity level via data map. Dims: Employee, Job, Entity (BU > Dept), Account, Scenario, Version, Period, Years, Property (not in financials). Need the full flow mapped with what could go wrong
