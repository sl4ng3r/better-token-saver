---
name: bts-status
description: Explicitly inspect Better Token Saver run progress, package and review states, blockers and available host-reported usage without starting or changing work.
---

# BTS status

Status is inspection only. Do not start implementation/review agents or apply the configured implementation model to the main chat or unrelated tasks. An existing run is not permission to execute a new task; use `$bts-resume` only when continuation is explicitly requested and the [implementation activation gate](../../references/workflow.md#implementation-agents-are-only-for-approved-work-packages) is satisfied.

Preserve this chat's [lifecycle mode](../../references/workflow.md#chat-lifecycle-after-a-completed-run). A status question does not trigger, consume or rearm the post-completion offer, reactivate a dormant chat, or create an active run from another chat's repository history.

Run `python3 <plugin-root>/scripts/bts.py --repo <target-repository> run status`, locating the helper relative to this skill at `../../scripts/bts.py`.

If multiple runs exist and the intended run isn't clear, present their IDs and dates or ask the user to select one. For a selected run use `run status --run <id>`. Do not pick a cancelled/completed run as active.

Report the current run state, package progress, running/awaiting agents, tests, latest review findings, any blocker and the next actionable step. Use the [human-readable package labels](../../references/workflow.md#show-handoffs-in-the-main-chat) from the plan and progress updates. Distinguish pending tests from passed tests. A submitted package or individual passing reviews don't mean the full implementation is complete.

Show requested model IDs separately from host-observed IDs. Unknown observations remain unknown. Token totals cover only reported registered-agent data, exclude the coordinator, and must not be described as total BTS cost or savings. Do not read unrelated session logs or credential stores to fill missing values.

Use `run check --run <id>` for worktree/source consistency when useful. Status is read-only with respect to source code; checking captures Git trees with a temporary index and may append Git objects or create the local run lock. Do not resume agents, apply a patch, change status or rerun tests on a status-only request.
