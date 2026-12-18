# Thorough standalone application review

This contract supplements `$bts-review` when the user asks for a comprehensive review of the application. It inspects the current application, rather than a package plan. Use the one fresh configured reviewer already assigned by the skill. No additional reviewer agents, BTS run, worktrees or plan approval are needed.

## Map the application

Read applicable project instructions, architecture documentation, manifests, entry points, configuration, routes/commands, data models and tests. If authentication is present, read the project's required authentication/integration contract completely before judging that integration. Inspect actual source to build a compact inventory of first-party components, user-facing capabilities, services, trust boundaries, data stores, background jobs and external integrations. Include relevant staged, unstaged and new files; a diff is orientation, not the boundary of this review. Identify generated/vendor files and unavailable external systems as exclusions with reasons.

Use the inventory as a coverage checklist. Review every applicable functional area and inspect its high-risk paths in depth. A repeated complete review calls for an independent inspection of the current application; earlier findings and tests are navigation aids, not an exhaustive checklist. Opening every file or passing a test suite does not establish understanding of application behavior.

## Trace behavior across boundaries

For each major capability, follow its actual entry point through validation, permissions, business logic, persistence or external calls, and response/UI state. Inspect both callers and callees. Trace important user journeys end to end, including state transitions, cancellation, retry and recovery. Check API/frontend agreement, defaults, configuration interactions, stale state, empty/boundary inputs and error propagation. Compare behavior with explicit requirements and documented contracts; distinguish unspecified business choices from confirmed defects.

Inspect test assertions and fixtures against these paths. Look for untested behavior and tests that can pass while production is broken. Passing tests support only their actual assertions. A missing test alone is a coverage gap, not proof of a product bug.

## Challenge failure and security paths

Use concrete scenarios for each applicable area, and inspect shared causes across features:

| Area | Questions to trace in actual code |
| --- | --- |
| Authentication and authorization | Are identity, session/token expiry, logout, callbacks, resource ownership, tenant boundaries and privileged actions enforced at the server boundary? Can a user bypass a UI restriction? |
| Input and secrets | Can untrusted input reach SQL, shell, file paths, templates, redirects or network destinations unsafely? Check injection, traversal, SSRF, browser XSS/CSRF where applicable, configuration defaults and secret exposure in responses/logs. Do not print secret values. |
| Data and concurrency | Are writes atomic, constraints effective, transactions correct, concurrent updates safe and retries/idempotency handled? Check imports/exports, deletion, partial failure, background jobs, corruption and recovery. |
| Integrations | Check timeouts, unavailable services, malformed responses, pagination, rate limits, retries and duplicate delivery. Distinguish locally proven behavior from assumptions about external systems. |
| UI and user journeys | Check loading/empty/error/success states, feedback, navigation/state restoration and applicable keyboard/mobile behavior. Trace displayed values to actual persisted state. |
| Deployment and migrations | Inspect Compose, image/build inputs, environment examples, ports, healthchecks, restart policies, volumes, migration ordering, compatibility and update/data-preservation behavior. Check the project's deployment/Cockpit contract where applicable. Honor documented local-plugin exceptions. |
| Resource use | Trace bounded inputs, large data sets, pagination, query growth, blocking operations and resource cleanup. Support performance findings with a concrete code path or measurement. |

This table guides inspection, not a claim that every application uses each mechanism. Mark irrelevant areas with a source-based reason. Do not invent findings to fill a category or impose an arbitrary finding count.

## Verify evidence safely

Use safe existing checks and focused reproductions where available. First inspect test setup, commands and environment for side effects. Run checks only when they leave the reviewed checkout, persistent services and production data unchanged; isolate disposable output outside the checkout when supported. Do not edit source or tests, install dependencies, apply fixes, start migrations, deploy, restart application services, send real messages or perform destructive browser actions. Read-only browser inspection may corroborate code when already available and authorized. If a meaningful check needs a prohibited mutation or unavailable capability, report it as not executed with the reason; never imply that it passed.

For suspected bugs, verify the failing condition in actual source, callers and relevant tests. Supply path/symbol/line, trigger, expected versus actual behavior, impact and reproducible evidence. A static trace can establish a finding; label it as such instead of claiming execution. Discard disproven suspicions. Separate open questions and coverage gaps from confirmed findings, and order confirmed findings by severity. No style-only or hypothetical issues presented as bugs.

## Report coverage and limits

Do not stop after the first findings or a green suite. Finish the inventory checklist, cross-component traces and applicable risk checks before returning the final report. If context is tight, send a compact checkpoint with inspected areas, evidence paths, open hypotheses and remaining areas so the coordinator can continue the same reviewer. This continues the original inspection; it is not a new review after implementation. The coordinator must request missing coverage from that same reviewer before presenting a complete review. If continuation is blocked, return an explicitly partial report and preserve the remaining checklist.

Return confirmed findings first, then a compact coverage table: area, representative inspected paths and journeys, checks/evidence, and remaining gaps. Distinguish `statically inspected`, `executed`, `not reviewed`, and `not applicable` with a reason where needed. List actual commands and outcomes, unexecuted checks, inaccessible systems and relevant snapshot/change limitations. An inventory-only area is not reviewed in depth. Do not call a partial inspection a complete application review, or generalize “no findings” beyond the inspected scope. No assurance of universal correctness or security.

The standalone review ends with this report and does not authorize fixes or automatic follow-up reviews. Later fix requests use ordinary implementation and tests under the standalone skill's lifecycle boundary.
