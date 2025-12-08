---
id: 001
title: User asked for tasks before spec
stage: general
date: 2025-12-07
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: user
command: /sp.tasks
labels: ["setup", "error"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - null
tests:
  - null
---

## Prompt

```text
/sp.tasks
```

## Response snapshot

The feature specification (spec.md) was not found. Please run `/sp.specify` first to create the feature structure before generating tasks.

## Outcome

- ✅ Impact: Low
- 🧪 Tests: N/A
- 📁 Files: N/A
- 🔁 Next prompts: User runs /sp.specify
- 🧠 Reflection: User attempted to generate tasks before creating a feature specification. Guided user to run /sp.specify.

## Evaluation notes (flywheel)

- Failure modes observed: Missing feature spec
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment: N/A
