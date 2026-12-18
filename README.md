# Better Token Saver (BTS)

**Plan carefully with a strong model. Build with simpler models. Review with a model you choose.**

Better Token Saver is a plugin for Codex Desktop. Its goal is to use a strong model to create a clear, detailed plan, split into small implementation packages. Each package explains what to change, where to change it, which other parts are affected, and how to test the result.

The packages should be prepared well enough that simpler models can implement them without having to work out the whole solution themselves.

After implementation, separate agents review each package. A final review checks the complete result. You choose the review model too, depending on how thorough you want the review to be.

## What does BTS help with?

- **Better preparation:** investigate the change before starting to code.
- **Clear work packages:** give each implementation agent a focused task with useful references.
- **Different models for different jobs:** choose models for planning, implementation, and review.
- **Independent checks:** have another agent check each package and the complete result.
- **Work you can continue:** inspect progress or resume an interrupted task.

The aim is to use model capacity where it helps most. Token savings depend on the task and models; extra planning and reviews also use tokens.

## Getting started

1. Install **Better Token Saver** in Codex Desktop, from a configured marketplace or by uploading a provided plugin ZIP under **Plugins → Add → Upload plugin archive**.
2. Open a **new chat in the project you want to change**.
3. Run `$bts-configure` to choose your models.
4. Run `$bts-plan` followed by what you want to build or fix.
5. Read the plan and approve it when you are happy with it.

Enter these commands **in the chat**, not in a terminal. You can also select the matching BTS skill from the skill menu.

## Commands

### `$bts-configure` — Choose your models

Choose a model for each job:

| Job | What it does |
| --- | --- |
| Planning | Understands the request and prepares the work packages. |
| Implementation | Builds the packages and runs their tests. |
| Review | Checks packages, the complete result, or anything you request with `$bts-review`. |

For each job, select the **model first**, then its **reasoning effort**, such as `low`, `medium`, or `high`. This tells the model how much effort to spend thinking. The available choices depend on Codex and the selected model. You can also choose the model's default.

The first setup starts directly with these choices. If settings already exist, BTS shows them and asks what you want to do.

- **Global:** your usual choices across projects.
- **Project:** choices that apply to this project instead of your global choices.
- **Change nothing:** view your saved settings and finish.

If you edit the settings, BTS goes through all three jobs. For existing settings, **Keep** is the default. Choose **Change** to select a model and reasoning effort again. Missing settings are filled in directly.

You can use the same model for several jobs. Your main chat keeps the model selected in Codex.

### `$bts-plan` — Plan a change and start the workflow

Describe the result you want:

```text
$bts-plan Add a CSV export to the order overview.
```

BTS examines the project, traces affected workflows and neighboring features, and checks for missing decisions, failure cases, security, data and deployment effects. It asks about material ambiguities, then checks the drafted plan for gaps and contradictions before presenting it.

In chat you get an easy-to-understand, business-complete plan grouped by package. It includes all agreed behavior from your original request and later clarifications: rules, concrete values and limits, relevant success/error/edge cases, data handling and explicit exclusions, plus acceptance and order. The length follows the scope; a short package teaser is insufficient if it omits agreed points. The link labeled “Technischer Detailplan (plan.md)” opens the complete detailed implementation plan, saved locally under `.bts/plans/` together with its machine-readable manifest. The detailed plan is a technical working contract for the agents, optimized for correct execution rather than simplified reading. It contains all necessary technical information: exact source references, types/interfaces, algorithms, data and error contracts, code examples, ordered implementation steps, fixtures/assertions, regression tests, boundaries and escalation conditions so smaller models need fewer new decisions. Revisions preserve earlier files.

The full plan is saved before you approve implementation, when the host permits plan-file writes. If native Plan Mode prohibits saving an artifact, BTS explains that restriction and preserves the full plan in context until persistent delivery is possible. Saving a plan never starts implementation.

You can add information or ask questions along the way. BTS answers briefly and continues planning. When it needs a decision from you, it uses a question dialog with clear choices and a recommendation where useful, if your Codex version supports it.

**You approve the plan before implementation begins.** For example:

```text
I approve this plan. Please implement it.
```

BTS then assigns the packages to implementation agents, runs tests, and requests independent reviews. Confirmed technical problems are sent back for correction and another review. Questions that need your decision are brought back to you.

Short updates in the main chat highlight the active role and model, for example Package 1: 🤖 **Implementation (Luna 6 High)**. They also show when work goes to review or comes back for a fix.

After all packages are combined, the final review checks how everything works together. The result is left as local changes in your project for you to inspect. BTS does not automatically commit, push, or deploy them.

### `$bts-review` — Ask for a separate review

```text
$bts-review
```

Tell BTS what you want checked, such as your current changes, a particular file, a commit, or a plan. You can also say what to focus on: “Review my current changes and check whether the error messages are clear.”

Ask in your own words for a thorough review of the whole application, for example “Go over the entire app again.” BTS then maps its components, traces important user journeys across layers, and checks security, error paths, data handling, integrations and deployment. The report lists findings plus inspected areas, actual checks and remaining gaps. Equivalent wording works; a review explicitly limited to a file or diff keeps that scope.

A separate agent uses the review model you selected in `$bts-configure` and reports its findings. You can ask for a review at any time, without a BTS plan. The reviewer leaves your files as they are. The standalone review ends with its report. If you then ask the main chat to fix the findings, it implements and tests the fixes without automatically starting another BTS review. Ask explicitly if you want another review. Automatic reviews after fixes belong to the approved workflow starting with `$bts-plan` (also when continued with `$bts-resume`).

### `$bts-status` — See how things are going

```text
$bts-status
```

Shows what is finished, what is still running, and whether tests, reviews, or a question are holding up progress. It checks the status without restarting the work.

### `$bts-resume` — Continue unfinished work

```text
$bts-resume
```

Use this after an interruption or pause. BTS checks the saved progress and continues the unfinished parts of an approved plan. If something needs your attention first, it explains what to resolve.

## After a task is finished

After BTS completes a task, it asks **once, when you give it your next new work request**, whether you want another BTS plan. That includes asking for a change to the same feature. Saying thanks or asking how something works does not trigger the question.

- **Yes:** BTS plans the new request. You still approve the new plan before implementation starts.
- **No:** Codex handles the request normally. BTS stays quiet in this chat until you explicitly invoke `$bts-plan` again.

The question uses a dialog when available, with No preselected. Your models stay saved, and other chats are unaffected. `$bts-configure`, `$bts-status`, and `$bts-review` do not turn planning back on. A new chat starts without this follow-up question until you have used BTS there.

## Requirements and activation

BTS currently targets **Codex Desktop** with support for separate agents, per-agent model choices, and separate working copies. It needs **Python 3.11+** and **Git 2.31+** on macOS or Linux. No separate Codex CLI installation or API key is needed.

Your project must use Git. Before implementation starts, commit or otherwise resolve existing changes so the project has a clean starting point.

BTS starts when you explicitly invoke it. It does not replace Codex's built-in `/plan` command. If Codex is in its read-only Plan Mode, leave that mode before implementation.

**The implementation model is used only for work packages from a plan you have approved.** It is not the default for normal chat tasks. Choosing a model with `$bts-configure`, checking progress, or asking a question does not start implementation agents. Use `$bts-plan` to prepare new work, or `$bts-resume` to continue an existing approved package plan.

GitHub Copilot support is planned and is not available yet.

## Local development and updates

For this project's local setup, the marketplace is called **BTS Lokal (Entwicklung)** and the plugin is called **Better Token Saver**.

We edit the original project folder, then reload the local installation and restart Codex. Open a new chat to use the updated skills. There is no need to upload another ZIP for this local setup.

## Further details

For development and troubleshooting, see [project guidance](AGENTS.md), [validation notes](VALIDATION.md), and the [workflow reference](references/workflow.md).
