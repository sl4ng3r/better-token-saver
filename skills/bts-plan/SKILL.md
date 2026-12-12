---
name: bts-plan
description: Explicitly start Better Token Saver planning, producing referenced implementation packages for native agents with independent package and overall reviews. Use when the user invokes bts-plan or clearly asks to use BTS.
---

# BTS planning

Use this workflow only on explicit request, including a submitted Yes to the single post-completion offer described below. Read [the workflow](../../references/workflow.md) and [the planner contract](../../references/planner.md). The user's instructions and the host's mode, permissions and project rules take precedence.

## One offer after completion, then respect dormancy

Follow the [chat lifecycle](../../references/workflow.md#chat-lifecycle-after-a-completed-run). Remember its mode, current repository/run and pending request in this chat and its summaries, not in shared configuration. After this chat's own run reaches `completed`, wait for the next new work request before asking once whether to start a new BTS plan. Thanks and explanation/status questions don't trigger that offer. Prefer the native dialog; No is preselected and actual submission is required. While the question is open, preserve the request and do not start agents or implement it.

Yes starts a new plan for the stored request, with a new implementation-approval step. No continues that request normally and leaves BTS `dormant` for later ordinary messages. Only an explicit `$bts-plan` invocation or unambiguous request to start BTS planning reactivates it; references to the command in explanations, saved model settings, Configure and Status do not. New chats start inactive even if the repository has completed runs. Never confuse this chat-local behavior with disabling the installed plugin. The existing continuity rules apply to the active task, not indefinitely to new tasks after completion or a declined offer.

The implementation model is reserved for executing a specific work package from a complete, explicitly approved plan. During planning, only the planner role may start: no implementation agents for research, clarification, writing the plan, or early workspace setup. Before any worker starts, apply the [implementation activation gate](../../references/workflow.md#implementation-agents-are-only-for-approved-work-packages). A saved model choice or a prior BTS invocation does not make that model the default for later chat tasks.

1. Identify the target repository and the installed plugin root from this skill's location. Run `python3 <plugin-root>/scripts/bts.py --repo <repository> doctor`. Read the effective configuration and its provenance. Missing model roles require `$bts-configure`; never choose a substitute silently.
2. Check that the host exposes native subagents, fresh contexts, explicit per-call model selection and independent worktrees. Inspect the actual tool contracts. If required capabilities are missing, explain the exact limitation and stop before implementation. Do not substitute nested CLI processes, API calls or a different model.
3. Start a fresh native **planner** with the configured planner model and supported reasoning effort. Give it the original requirement, established user decisions, target repository and the planner contract. Do not implement or create worktrees yet. Relay its business questions through the main chat using the host's native question dialog, then return actual answers to that same planner. Follow the conversation rules below throughout planning.
4. Have the planner return the complete version-1 manifest and a readable plan with file/symbol references, impacts, package order, tests and acceptance criteria. Follow the planner contract's impact analysis; don't rely on a path list alone. Technical decisions must be settled before handing packages to implementation agents.
5. Present the entire readable plan and obtain explicit approval. A question or an amendment is not approval. In native Plan Mode, return the plan in the host's required format, keep the manifest in conversation context, and respect the host's prohibition on edits. Do not claim this skill switches modes or changes the main chat's model.
6. After approval, and only when the host permits implementation, save the manifest in an allowed temporary directory. Run `plan validate --file <manifest>` using the helper. Check that the repository is clean and references still match; changes require rechecking the affected plan. Then execute [the coordinator workflow](../../references/workflow.md#execute-an-approved-plan).

## Keep planning through questions and new information

The original planning task stays active across user messages, including side questions, status requests, screenshots and additional facts. Briefly answer side questions in commentary, incorporate relevant information, send it to the existing planner, and immediately continue the unfinished analysis. Do not finish the turn with only the side answer or a promise to continue. The user does not need to repeat `$bts-plan` or say "continue" after each message. If the planner already returned a draft, send the new information as a follow-up to that planner and obtain the revised complete plan; preserve unaffected decisions and evidence instead of starting over.

Use the native question dialog for decisions requiring the user's answer. Prefer the synchronous question tool when allowed in the current mode; otherwise use the asynchronous dialog tool. Offer 2–3 concrete alternatives where meaningful, with an evidence-based recommendation first and a short explanation of the tradeoff. See [planning questions](../../references/planner.md#ask-decisions-in-native-dialogs). Don't replace available dialogs with prose questions. If the host genuinely provides no usable dialog tool, explain this and ask the specific question in chat.

An asynchronous question being displayed is not an answer. Keep it pending with supported bounded waits/yields; don't immediately emit a final response that dismisses the form. Continue independent planning while waiting, but wait for the actual answer before dependent decisions. A preselected recommendation is not approval. If the host cannot keep a dialog pending, preserve the question in chat and report that limitation rather than silently closing it.

Stop planning only for an explicit pause/cancellation or replacement of the task, a necessary unresolved answer/permission/capability, or delivery of the complete plan awaiting approval. Name the actual blocker and continue any independent analysis. A casual question or an additional fact is not a stop instruction. This continuity applies in native read-only Plan Mode too; it never authorizes implementation or prohibited writes before approval.

Normal Codex tasks outside an explicit BTS run are unaffected. Do not use unrelated skills or a workflow framework unless the user requested them or their applicability follows the current task instructions.
