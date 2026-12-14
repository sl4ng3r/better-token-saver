---
name: bts-resume
description: Explicitly resume a previously approved Better Token Saver run after checking its saved plan, worktrees, tests and review state.
---

# Resume BTS

Read [the coordinator workflow](../../references/workflow.md). Locate the helper relative to this skill at `../../scripts/bts.py`.

Resume only concrete unfinished work packages from the requested saved approved plan. Before starting or replacing any implementation agent, apply the [implementation activation gate](../../references/workflow.md#implementation-agents-are-only-for-approved-work-packages). If no suitable approved package plan exists, explain that `$bts-plan` is needed; do not invent one, infer approval from this command, or delegate the new task directly to the configured implementation model.

Respect the [chat lifecycle](../../references/workflow.md#chat-lifecycle-after-a-completed-run). An explicit resume can continue a genuinely unfinished approved run already associated with this chat. It cannot reopen a completed run, revive a declined new request, or reactivate dormant BTS planning. After a successful completion, arm the one next-work-request offer only for this chat.

1. Inspect `run status`, select the requested run and execute `run check --run <id>`. Never reconstruct approval or passing reviews from memory. Saved plan and config hashes, original HEAD and current worktrees must match the recorded state.
2. A completed or cancelled run cannot resume. If source/worktree checks fail, preserve all work, diagnose the specific inconsistency, and don't reset, stash, overwrite or force-apply. An unexpected commit/branch change needs diagnosis before continuing.
3. Resuming an approved plan is authorized by this explicit request. For `paused`, `blocked` or `needs_input`, resolve the recorded reason first. Relay outstanding business decisions to the user; elapsed time isn't an answer. A model mismatch must be resolved by using the configured model; changing the configured model requires a new run/config snapshot.
4. When resolved, use `run set-status --run <id> --status running --reason <actual-resolution>`. This changes state only; it is not proof a blocker was fixed. Recheck the workspaces. For a lost implementation thread use a fresh configured worker and `package replace-worker`, retaining the same package workspace. For a lost or mutating reviewer, use `review abandon` and a new review agent/worktree.
5. Continue unfinished work through the approved-plan coordinator workflow. Use the [short progress updates](../../references/workflow.md#show-handoffs-in-the-main-chat) to report the resumed stage and each new handoff. Do not redo accepted work unless an upstream correction invalidates it. Every new review uses a fresh agent/context; never reuse an implementer as a reviewer. Re-run tests when code changed or prior execution was interrupted.
6. Before final application repeat current integration verification and ensure the passing overall review matches that exact code digest. Never bypass a failed check or mark partial work completed. After a successful `completed` receipt, carry the [single next-work offer](../../references/workflow.md#chat-lifecycle-after-a-completed-run) forward in this chat's completion reply, just as on an uninterrupted run.
