# Milestone record format

Approved requirements live in the plan file. Execution state lives in a companion file next to it (`PLAN.md` → `PLAN.progress.md`, `docs/roadmap.md` → `docs/roadmap.progress.md`), unless the repository already has a convention for it. Keeping state out of the plan file means any diff to it is a requirements change for the maintainer to review, and never a side effect of a status update.

Never rewrite approved criteria to match the implementation.

```markdown
## M01 — Milestone title

Status: pending | in-progress | blocked | ready-for-review | merged
Risk: low | medium | high
Depends on: none
PR unit: M01 (or M01+M02)

- Base SHA / branch:
- Acceptance tests SHA and paths:
- Host model and effort; reviewer model and effort:
- Checks run (command → exit code):
- Pre-existing failures:
- Review rounds (reviewed SHA → output file → summary):
- Findings and dispositions (confirmed / rejected with evidence / deferred):
- Approved deviations from the plan:
- Residual risks and blockers:
- Commit / PR:
- Next action:
```

On resume, Git is authoritative: reconcile the record with the actual branch state and start again from the earliest unmet gate.
