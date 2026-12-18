# Version 1 formats and helper commands

JSON is UTF-8. Duplicate keys, non-JSON numbers, unknown config/plan fields, unsupported versions and invalid paths are rejected. Paths are normalized repository-relative POSIX paths. Native workspace paths in local run state are absolute paths supplied by the host, never portable configuration defaults.

## Configuration

```json
{
  "schema_version": 1,
  "models": {
    "planner": {"model": "HOST_MODEL_ID", "reasoning_effort": "high"},
    "implementer": {"model": "HOST_MODEL_ID"},
    "reviewer": {"model": "HOST_MODEL_ID", "reasoning_effort": "high"}
  },
  "max_parallel_agents": 3
}
```

Model IDs are chosen from the user's host capabilities, not these placeholders. All roles are required in effective config; a project file can provide only selected overrides. An omitted effort uses the host/model default. Config writes replace the selected BTS layer atomically; assemble the complete intended layer before `config set`. The helper doesn't probe model endpoints.

## Plan manifest

See [the annotated example by field content](../examples/plan.example.json). Its example revision/hash must be replaced with actual evidence before validation. Top-level fields:

- Required: `schema_version: 1`, `title`, original `request`, full `base_revision`, nonempty `acceptance_criteria`, nonempty `decisions`, nonempty `packages`, nonempty `integration_tests`.
- Optional string arrays: `assumptions`, `risks`, `project_rules` (applicable instructions/contract paths).
- Each package requires `id`, `title`, `objective`, `acceptance_criteria`, `depends_on`, `write_paths`, `references`, `impacts`, `implementation_steps`, `tests`, `escalation_conditions`. IDs match `[A-Za-z][A-Za-z0-9_-]{0,63}`.
- `test_paths` is a subset of `write_paths` and required for runtime TDD. `exclusive_resources` lists semantic resources needing dependency order. A nonempty `tdd_exception` is permitted only for non-runtime work; its justification is reviewed, not inferred by code.
- A reference has `path`, `symbol`, exact UTF-8 `excerpt`, SHA-256 of raw file bytes and optional positive `line`. References must exist and match when the plan is validated. Each package must have at least one.
- An impact has `path`, `symbol`, and `reason`; its path may be a new file. Trace the actual related code even if it is unchanged.
- A test command has unique `id`, nonempty string-array `argv`, optional `cwd` (default `.`), optional `timeout_seconds` (integer 1–3600, default 300). Direct executable arguments are required. Tests are user-approved code execution, not a sandbox.
- A package or integration test that checks multiple mandatory scenarios can declare `"required_cases": ["scenario-id", "another-id"]`. The list must be nonempty and contain unique IDs with the same syntax as test IDs. The runner emits exactly one plain line per required case after running its assertions: `BTS_CASE scenario-id passed`, `BTS_CASE scenario-id failed`, or `BTS_CASE scenario-id skipped`. Commands with this field pass only with exit 0 and exactly one `passed` per required ID. Missing, skipped, failed or duplicate cases and malformed marker lines block the corresponding gate. Other well-formed case IDs do not satisfy the requirement. Receipts retain `case_results` and `invalid_case_markers` from the full command log, even if the output preview no longer includes those lines. During RED, a command with required cases needs a nonzero exit and a reported failure for a required case, with no malformed or duplicate evidence. A valid RED may stop before other cases run. Commands without `required_cases` keep their existing exit-code behavior.

## Saved planning documents

`plan save --file MANIFEST --notes-file NOTES` validates the version-1 manifest and creates `.bts/plans/<id>/plan.md` plus `plan.json` in the original target checkout. NOTES is a nonempty UTF-8 planning investigation following [planning depth and delivery](planning-quality.md). The readable document is generated from every manifest field plus those notes. No new schema fields, configuration or run state are introduced.

The JSON receipt contains `status: awaiting_approval`, absolute `document_path` and `manifest_path`, canonical `plan_sha256`, raw `document_sha256` and `package_order`. Saving is a write, not execution approval. Respect native Plan Mode restrictions. Storage is self-ignored, rejects symlinks/tracked planning files, preserves earlier versions and never stages source. `.bts/plans/` is reserved from package references/write paths and excluded from source snapshots. Do not delete these user-reviewable documents without instruction.

Before execution, revalidate the linked manifest, compare its canonical hash and the document hash with the retained save receipt for the version the user approved, and use that exact manifest for `run start`. Neither validation nor saving assesses semantic completeness; that remains the planner/coordinator's responsibility.

## Review result

```json
{
  "verdict": "changes_requested",
  "summary": "One confirmed regression in empty-input handling.",
  "findings": [{
    "id": "F1",
    "path": "src/parser.py",
    "symbol": "parse",
    "severity": "medium",
    "category": "technical",
    "problem": "Empty input raises an uncaught exception.",
    "scenario": "Call parse('') through the existing public entry point.",
    "expected": "Return the approved validation error.",
    "evidence": "The guard was removed; the new index access raises before validation."
  }]
}
```

`verdict`: `pass`, `changes_requested`, `needs_input`. A pass has no findings; other verdicts require findings. `severity`: `critical`, `high`, `medium`, `low`. `category`: `technical` or `business`; business findings require `needs_input`. Evidence must be concrete, not a preference. Helper attestation doesn't prove a model actually reviewed: the native coordinator must dispatch and inspect real agents.

## State and errors

Run states: `running`, `paused`, `blocked`, `needs_input`, `cancelled`, `completed`.
Package states: `pending`, `implementing`, `awaiting_review`, `changes_requested`, `accepted`, `integrated`.
Review states: `open`, `pass`, `changes_requested`, `needs_input`, `abandoned` (historical passes may be marked `superseded`).

The helper prints `{"ok": true, "data": ...}` with exit 0 or `{"ok": false, "error": "...", "kind": "..."}` with nonzero exit. Some failures include `details` with actual test receipts. Use `--help` at each command level for exact flags. `run status` is compact; `--full` includes internal baselines and logs and should be read only for diagnosis. `run context` emits role-specific inputs to avoid flooding the main chat.

The run lock serializes state and test commands. Interrupted commands can leave unreferenced artifact files or a prepared worktree; state/evidence remains available for diagnosis. Never repair state by hand or mark a failed transition successful.
