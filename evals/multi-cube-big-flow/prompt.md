---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Big FP&A app: Revenue cube (Product x Customer x Entity), OpEx in Financials cube, Workforce cube, Capital cube, everything consolidates into a reporting ASO cube with currency conversion to USD. Actuals loaded monthly from SAP via EPM Integration Agent. Revenue is driver based (volume x price), opex is trend based on 3 months avg, rolling forecast 18 months. Approval by region. Please map the whole data flow end to end
