---
name: bts-plan
description: Explicitly start Better Token Saver planning, producing referenced implementation packages for native agents with independent package and overall reviews. Use when the user invokes bts-plan or clearly asks to use BTS.
---

# BTS planning

Use this workflow only on explicit request. Read [the workflow](../../references/workflow.md) and [the planner contract](../../references/planner.md). The user's instructions and the host's mode, permissions and project rules take precedence.

1. Identify the target repository and the installed plugin root from this skill's location. Run `python3 <plugin-root>/scripts/bts.py --repo <repository> doctor`. Read the effective configuration and its provenance. Missing model roles require `$bts-configure`; never choose a substitute silently.
2. Check that the host exposes native subagents, fresh contexts, explicit per-call model selection and independent worktrees. Inspect the actual tool contracts. If required capabilities are missing, explain the exact limitation and stop before implementation. Do not substitute nested CLI processes, API calls or a different model.
3. Start a fresh native **planner** with the configured planner model and supported reasoning effort. Give it the original requirement, established user decisions, target repository and the planner contract. Do not implement or create worktrees yet. Relay its business questions through the main chat and return answers to that planner.
4. Have the planner return the complete version-1 manifest and a readable plan with file/symbol references, impacts, package order, tests and acceptance criteria. Follow the planner contract's impact analysis; don't rely on a path list alone. Technical decisions must be settled before handing packages to implementation agents.
5. Present the entire readable plan and obtain explicit approval. A question or an amendment is not approval. In native Plan Mode, return the plan in the host's required format, keep the manifest in conversation context, and respect the host's prohibition on edits. Do not claim this skill switches modes or changes the main chat's model.
6. After approval, and only when the host permits implementation, save the manifest in an allowed temporary directory. Run `plan validate --file <manifest>` using the helper. Check that the repository is clean and references still match; changes require rechecking the affected plan. Then execute [the coordinator workflow](../../references/workflow.md#execute-an-approved-plan).

Normal Codex tasks outside an explicit BTS run are unaffected. Do not use unrelated skills or a workflow framework unless the user requested them or their applicability follows the current task instructions.
