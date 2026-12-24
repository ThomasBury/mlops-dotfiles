---
name: token-efficient-implementation
description: Implements one approved milestone of a repository plan file (PLAN.md by default) with the gates of quality-first-implementation (frozen independent acceptance tests, the repository's own checks and a cross-provider Claude/Codex review, then a human PR gate), choosing model and effort per step to balance quality against subscription usage. Also validates a whole plan before implementation starts. Use only when the user invokes it explicitly with a milestone ID or "plan".
argument-hint: "[plan | milestone-id] [plan-path]"
disable-model-invocation: true
---

# Token-efficient implementation

Goal: the simplest correct, maintainable implementation of an approved milestone, backed by evidence that does not come from the agent that wrote the code, at a sensible usage cost. Spend tokens where they buy correctness (independent tests, real checks, review of risky code) and save them everywhere else. Saving usage never lowers the gate, and a rework cycle usually costs more than a stronger first attempt. More agents, more effort and more abstraction are not quality. When the maintainer wants maximum assurance regardless of usage, use `quality-first-implementation` instead.

## Roles

- **Host**: the agent running this skill (Claude Code or Codex). It validates, implements, runs checks, adjudicates findings and chooses the model and effort for each step.
- **Other provider**: the other CLI, used for the plan challenge, acceptance-test design and review. Claude host → `codex exec`. Codex host → `claude -p`.
- **Maintainer**: approves plan changes and PRs. Nothing merges, deploys or force-pushes without them.

## Calling the other provider

Each call sends repository content to the other company. The maintainer authorizes this through the allow rules the dotfiles install: `~/.codex/rules/cross-provider-review.rules` on a Codex host, `permissions.allow` in `~/.claude/settings.json` on a Claude host. Use exactly these command shapes so the rules match and neither the sandbox nor automatic review blocks the call:

| Purpose | From a Claude host | From a Codex host |
| --- | --- | --- |
| Read-only: plan challenge, review | `codex exec -s read-only [-m <model>] -c model_reasoning_effort=<effort> -o <output file> '<prompt>' < /dev/null` | `claude -p --permission-mode plan --effort <effort> [--model <alias>] --allowedTools "Bash(git diff:*)" "Bash(git log:*)" "Bash(git show:*)" -- '<prompt>'` |
| Writes files: acceptance tests | `codex exec -s workspace-write [-m <model>] -c model_reasoning_effort=<effort> -o <output file> '<prompt>' < /dev/null` | `claude -p --permission-mode acceptEdits --effort <effort> [--model <alias>] -- '<prompt>'` |

Pass the prompt as one argument in single quotes, so the shell expands nothing in it, such as the backticks in the reviewer brief. Leave apostrophes out of any text you add: the brief has none, and escaping one would stop the rules from matching. Include the text the step names, such as the reviewer brief, and refer to repository files by path instead of pasting their contents. Keep `< /dev/null` on `codex exec`: without it, Codex waits for piped stdin to close, which can hang a background call forever. Add no other `<`, `>`, `$(...)`, `VAR=value` prefix or pipe on either host, and no `<` at all to `claude -p`: Codex does not check such commands against its rules. On a Codex host, save the reviewer's output from the command's stdout. If a call is still blocked, stop and ask the maintainer; do not reword the request to get past the block.

## Plan file

The plan file is the single versioned source of approved requirements. Find it in this order:

1. a path passed as an argument
2. a plan location named in the repository's agent instructions (AGENTS.md or CLAUDE.md)
3. `PLAN.md` at the repository root
4. otherwise, ask

The milestones it contains must already be approved. If they live outside the repository (issues, tickets, a design doc, chat), `plan` mode copies them into a plan file in the repository, keeping a link to the source, and stops for approval: acceptance tests can only be frozen against criteria under version control. If there is no plan at all, `plan` mode may draft one from what the maintainer says, but nothing is implemented until they approve it. The skill never makes up requirements to fill gaps.

Run one milestone (or one PR unit) per session. State lives in the execution record, not in the conversation, so each milestone can start from a fresh session.

## Preflight

1. Subscription auth only. `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` must be unset (either one switches a CLI to metered API billing), and `codex login status` must report a ChatGPT sign-in. Otherwise stop and ask. Never enable extra usage or paid credits, and never turn on the Codex plugin's review gate.
2. Check `codex exec --help` or `claude --help` for the flags used below, including model selection (`codex exec -m`, `claude --model`). If one has changed, use the supported equivalent and note it in the record.
3. Read the milestone in the plan file and its execution record (format: [references/milestone-record.md](references/milestone-record.md)). Inspect `git status` and the branch. Where the record and Git disagree, trust Git, fix the record and resume from the earliest unmet gate.
4. Run the repository's configured checks on the base commit (for example `uv run nox -s check` if that session exists), keeping only failures and summaries in context. Record pre-existing failures separately.

## Risk tiers

Use the plan's risk field. If it is missing, propose one and ask. Scale the process to the risk; do not run the high-risk pipeline on low-risk work.

| | Low: docs, mechanical, small routine edits | Medium: routine features, refactors | High: core domain or numerical logic, public API, persistence, security, concurrency, migrations |
| --- | --- | --- | --- |
| Plan challenge | no | only if design choices are open, at medium effort | yes, at high effort |
| Independent acceptance tests | no | yes, at medium effort | yes, at high effort, plus invariants, property-based tests and a simple reference implementation where practical |
| Host effort | low or medium | medium; high for unfamiliar or subtle code | high; xhigh only for difficult design or debugging |
| Review | other provider at low effort; a smaller model is fine | other provider at medium effort | other provider at high effort; xhigh for numerical, security or concurrency logic |
| Extra verification | none | none | targeted failure-mode tests; compatibility tests for public API or persistence; selective mutation testing on critical logic if the tooling exists |

Host effort is a session setting chosen by the maintainer. At the start, state the effort this tier calls for; do not assume it has been set. If the session runs well above it, say so and suggest lowering it. Do not use `max`.

## Choosing model and effort

The host decides, per step, which model and effort to use. Pick the cheapest one likely to get the step right the first time, judged by the risk tier, how precisely the step is specified, how much context it needs, and how late a mistake would surface.

- **Cheaper model or lower effort** (for example a Claude `sonnet` or `haiku` subagent, or a smaller Codex model via `-m`): mechanical edits from an exact specification, boilerplate, fixtures, renames, documentation, and summarizing long logs or command output.
- **Host at the tier's effort**: design, core logic, debugging, and adjudicating review findings. These need the host's context and judgement.
- **Never below the table**: acceptance-test design and review for high-risk milestones. Independence and depth are the evidence this skill exists to produce.

Escalate one step at a time (effort first, then model) when an attempt fails checks for a reason not understood, the same fix fails twice, a review finds a blocking defect in the area, or the work turns out riskier than its tier. In the last case, propose the new tier to the maintainer. Do not jump straight to the highest setting, and do not retry unchanged.

Subagents start cold and re-read the code. Delegate only self-contained tasks with a precise brief (the files, the expected change and the command that verifies it), then check the result by running that command, not by redoing the work. Record every non-default model or effort choice and every escalation in the record's model and effort field.

## Mode `plan`: validate the plan once, before any milestone

1. Check milestone ordering, dependencies, scope, feasibility, risks and integration boundaries against the actual repository. Read only what each check needs.
2. Each milestone needs: acceptance criteria, invariants, boundary and error cases, the public interface tests can target (signatures, CLI, file formats), verification commands and a risk tier. Propose wording for anything missing; never invent business requirements.
3. For high-risk milestones, have the other provider challenge the plan read-only: flawed assumptions, simpler alternatives, missing failure modes, each with evidence. Adjudicate each point.
4. Group milestones into PR units that each leave the repository working.
5. Present proposed changes and stop for approval.

## Mode `<milestone-id>`: implement one milestone

1. **Confirm the milestone.** Confirm the plan was approved and dependencies are merged (or an approved integration branch exists). Create a branch from the approved base; record the base SHA.
2. **Freeze acceptance tests (medium/high).** The other provider writes them from the plan file and the public interface only, in a fresh session, with no implementation and no host commentary. Tests target public behaviour, not internals. Run them on the base: tests for new or corrected behaviour must fail because that behaviour is missing, and tests for behaviour the milestone must preserve (for example in a refactor) must pass. If they fail because they target a name or signature the plan never specified, fix the plan, not the test. Commit them on their own and record the SHA. From then on they are frozen: `git diff <tests-sha> -- <acceptance test paths>` must stay empty. Changing them requires a stated reason and maintainer approval.
3. **Implement.** Make the smallest change that meets the criteria, with unit and regression tests and the documentation it needs. Add no unrelated refactoring, and no new dependency without justification. Search before reading whole files, and while iterating, run only the tests the change affects.
4. **Verify.** Run the real checks and the acceptance tests yourself, once the change is complete, and record commands and exit codes. Keep only failures and summaries in context. An agent's statement that tests pass is not evidence.
5. **Independent review.** Commit the work first, then record the commit as the reviewed SHA: the reviewer sees committed history only, and uncommitted or untracked changes would go unreviewed. The other provider runs read-only in a fresh session. Its prompt is [references/reviewer-brief.md](references/reviewer-brief.md) plus the plan path, milestone ID and base SHA, and nothing else: no summary of what you did, no hints about where to look, no earlier reviewers' conclusions. Use the read-only command from [Calling the other provider](#calling-the-other-provider) at the tier's reviewer effort.

   If the other provider is unavailable or out of quota, checkpoint and stop. A same-provider review is acceptable only with maintainer approval, and it must be recorded as such.
6. **Adjudicate.** Classify each finding as confirmed (reproduce it with a failing test where feasible), rejected (with evidence) or deferred (non-blocking, recorded). Fix confirmed defects and rerun the affected checks. Request another review only after material fixes to blocking or major findings. Commit the fixes, then scope the review to them by passing the last reviewed SHA as the base SHA, at the same effort as the first round, or one level lower for low and medium risk. Verify fixes for minor findings with checks alone. After two corrective cycles that do not converge, stop and escalate.
7. **Deliver.** Pass the gate below and commit any remaining changes. Open the PR only if authorized, following the repository's PR conventions (or the `oss-pr` skill where it applies). Otherwise, prepare the branch and PR description. Update the record and stop. If partial functionality must not ship, use an approved integration branch or feature flag.

## Gate

- [ ] Acceptance criteria and invariants are met.
- [ ] Acceptance tests are unchanged since the frozen SHA, and they pass.
- [ ] Configured checks pass, or pre-existing failures are recorded and accepted.
- [ ] Review is done; confirmed blocking findings are fixed and rejections cite evidence.
- [ ] Nothing was weakened to get a pass. Check the diff for new skips or xfails, loosened tolerances or assertions, `noqa` or `type: ignore`, and relaxed lint, type, CI or security configuration.
- [ ] The record holds commands, results, findings with their dispositions, model and effort choices with escalations, deviations and residual risks.

Incorrect behaviour, regressions, security defects and data loss block the PR. Fix maintainability issues or justify them in the record; style alone does not block. Passing checks do not prove the absence of bugs, and an unexecuted check is never reported as passed.

## After the last milestone of a multi-PR plan

Have the other provider review the full diff from the original base against the plan file, at medium effort, or high if any milestone was high risk, looking for cross-milestone problems: duplicated abstractions, interface drift and end-to-end behaviour. Run the full suite, report to the maintainer, and stop before any release.

## Report

Per milestone, report what changed, the branch or PR, the commands and results, findings and their dispositions, the models and efforts used with any escalations, deviations, residual risks, any check or review that was not performed, and the next decision the maintainer must make.
