---
name: bts-configure
description: Explicitly configure Better Token Saver's planning, implementation and review models, with personal defaults and optional project overrides.
---

# Configure BTS

Use the helper at `../../scripts/bts.py` relative to this skill's directory. Resolve its absolute path before running it; don't depend on the current working directory being the plugin repository.

1. Run `python3 <plugin-root>/scripts/bts.py --repo <target-repository> config show`. Show global values, project overrides, effective values and any missing roles.
2. Ask for the scope to change and the model IDs for `planner`, `implementer`, and `reviewer`. Use native question UI when available. If the host exposes a model catalog, offer actual available IDs. Otherwise let the user supply IDs and explain that availability is checked at dispatch. Do not invent a catalog or imply all provider models are supported by Codex. Existing selections needn't be asked again.
3. Offer optional reasoning effort per role and `max_parallel_agents` (default 3, further limited by the host). Exactly three model roles exist. The current main chat's model is controlled by Codex, not this setting. A missing reasoning effort uses the selected model's host default; don't silently remove an explicitly unsupported effort.
4. Build the complete JSON for the selected layer in an allowed temporary file, preserving its other BTS values. Use [configuration syntax](../../references/formats.md#configuration). Do not edit Codex's config, agents or unrelated plugin settings.
5. Persist it with `config set --scope global|project --file <json>`. The chosen personal location honors `XDG_CONFIG_HOME`, otherwise `~/.config/better-token-saver/config.json`; the project layer is `.bts/config.json`. Respect host permissions. In native read-only Plan Mode, show the proposed configuration and explain that saving requires leaving that mode; do not attempt writes.
6. Read back with `config show` and report the effective settings and written path. Project configuration is a normal, potentially versioned project file; it must be committed or otherwise resolved before a BTS implementation can start from a clean checkout.

Configuration changes affect future runs. Active runs retain their configuration snapshot. No API keys or credentials belong in BTS config. Normal source-project environment and deployment policies still apply.
