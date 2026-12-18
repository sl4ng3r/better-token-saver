"""JSON command line interface used by the bundled skills."""

import argparse
import json
from pathlib import Path
import shutil
import sys

from bts import __version__
from bts import core


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise core.BTSError(message)


def parser():
    root = Parser(description="BTS local workflow helper; commands return JSON.")
    root.add_argument("--repo", type=Path, default=Path.cwd(), help="Original target repository root")
    root.add_argument("--version", action="version", version=__version__)
    groups = root.add_subparsers(dest="group", required=True, parser_class=Parser)

    def command(group, name, *, run=False):
        child = group.add_parser(name)
        if run:
            child.add_argument("--run", required=True)
        return child

    config = groups.add_parser("config").add_subparsers(dest="action", required=True, parser_class=Parser)
    show = command(config, "show")
    show.add_argument("--global-file", type=Path)
    save = command(config, "set")
    save.add_argument("--scope", choices=["global", "project"], required=True)
    save.add_argument("--file", required=True, type=Path, help="Complete JSON for the selected BTS configuration layer")
    save.add_argument("--global-file", type=Path)

    plan = groups.add_parser("plan").add_subparsers(dest="action", required=True, parser_class=Parser)
    command(plan, "validate").add_argument("--file", type=Path, required=True)
    artifact = command(plan, "save")
    artifact.add_argument("--file", type=Path, required=True, help="Complete version-1 manifest")
    artifact.add_argument("--notes-file", type=Path, required=True, help="Planning investigation and resolved decisions (UTF-8 Markdown)")

    runs = groups.add_parser("run").add_subparsers(dest="action", required=True, parser_class=Parser)
    start = command(runs, "start")
    start.add_argument("--plan", type=Path, required=True)
    start.add_argument("--config-file", type=Path)
    start.add_argument("--approved", action="store_true")
    start.add_argument("--planner-agent")
    start.add_argument("--planner-model")
    status = command(runs, "status")
    status.add_argument("--run")
    status.add_argument("--full", action="store_true")
    command(runs, "check", run=True)
    context = command(runs, "context", run=True)
    context.add_argument("--package")
    context.add_argument("--review")
    context.add_argument("--compact", action="store_true", help="With --review, reference test logs instead of embedding their output")
    control = command(runs, "set-status", run=True)
    control.add_argument("--status", choices=["running", "paused", "blocked", "needs_input", "cancelled"], required=True)
    control.add_argument("--reason", required=True)
    amend = command(runs, "revise-plan", run=True)
    amend.add_argument("--file", type=Path, required=True)
    amend.add_argument("--planner-agent", required=True)
    amend.add_argument("--model", required=True)
    amend.add_argument("--reason", required=True)
    command(runs, "apply", run=True)

    integration = groups.add_parser("integration").add_subparsers(dest="action", required=True, parser_class=Parser)
    command(integration, "bind", run=True).add_argument("--workspace", required=True, type=Path)
    command(integration, "verify", run=True)

    package = groups.add_parser("package").add_subparsers(dest="action", required=True, parser_class=Parser)
    for action in ("begin", "red", "submit", "integrate", "correct", "replace-worker"):
        child = command(package, action, run=True)
        child.add_argument("--package", required=True)
        if action in {"begin", "replace-worker"}:
            child.add_argument("--agent", required=True)
            child.add_argument("--model", required=True)
        if action in {"begin", "correct"}:
            child.add_argument("--workspace", required=True, type=Path)
        if action in {"correct", "replace-worker"}:
            child.add_argument("--reason", required=True)

    review = groups.add_parser("review").add_subparsers(dest="action", required=True, parser_class=Parser)
    opening = command(review, "open", run=True)
    opening.add_argument("--kind", choices=["package", "overall"], required=True)
    opening.add_argument("--package")
    opening.add_argument("--workspace", required=True, type=Path)
    opening.add_argument("--agent", required=True)
    opening.add_argument("--model", required=True)
    for action in ("finish", "abandon"):
        child = command(review, action, run=True)
        child.add_argument("--review", required=True)
        if action == "finish":
            child.add_argument("--file", type=Path, required=True)
        else:
            child.add_argument("--reason", required=True)

    observation = groups.add_parser("agent").add_subparsers(dest="action", required=True, parser_class=Parser)
    report = command(observation, "observe", run=True)
    report.add_argument("--agent", required=True)
    report.add_argument("--model")
    report.add_argument("--input-tokens", type=int)
    report.add_argument("--output-tokens", type=int)
    groups.add_parser("doctor")
    return root


def compact_status(state):
    integration = state["integration"]
    plan = core.plan_for_state(Path(state["repo"]) / core.RUNTIME / state["id"], state)
    integrated = set(integration["integrated"]) if integration else set()
    ready = [package["id"] for package in plan["packages"]
             if state["packages"][package["id"]]["status"] == "pending" and set(package["depends_on"]) <= integrated]
    return {"id": state["id"], "status": state["status"], "reason": state.get("reason"),
            "base_revision": state["base_revision"], "plan_sha256": state["plan_sha256"],
            "models": state["config"]["models"], "max_parallel_agents": state["config"].get("max_parallel_agents", 3),
            "ready_packages": ready if state["status"] == "running" else [],
            "packages": {identity: {key: record.get(key) for key in ("status", "attempt", "workspace", "agent_id", "review_id", "changed_paths")} for identity, record in state["packages"].items()},
            "integration": None if not integration else {key: integration.get(key) for key in ("workspace", "digest", "integrated", "overall_review")},
            "integration_tests_passed": bool(integration and (integration.get("verification") or {}).get("passed")),
            "reviews": {identity: {key: record.get(key) for key in ("kind", "package", "status", "agent_id", "digest", "result")} for identity, record in state["reviews"].items()},
            "usage": state["usage"], "model_observations": state["agents"], "updated_at": state["updated_at"]}


def check_run(repo, identity):
    state = core.load_run(repo, identity)
    issues = []
    try:
        core._base_check(Path(state["repo"]), state)
        if state["status"] != "completed":
            core.clean(Path(state["repo"]))
        if state["integration"]:
            core._integration(state)
        for record in state["packages"].values():
            if record.get("workspace"):
                current = core._candidate(state, record["workspace"])
                if record["status"] in {"awaiting_review", "accepted", "integrated"}:
                    core.require(current.digest == record["digest"], "Submitted package changed after its recorded tests/review")
        for review in state["reviews"].values():
            if review["status"] == "open":
                core.require(core._candidate(state, review["workspace"]).digest == review["digest"], "Open reviewer changed source")
    except (core.BTSError, OSError) as error:
        issues.append(str(error))
    return {"safe_to_resume": not issues and state["status"] not in {"completed", "cancelled"}, "issues": issues, "state": compact_status(state)}


def context(repo, identity, package_id=None, review_id=None, *, compact=False):
    core.require(not compact or (review_id and not package_id), "--compact requires --review only")
    state = core.load_run(repo, identity)
    folder = Path(state["repo"]) / core.RUNTIME / identity
    plan = core.plan_for_state(folder, state)
    output = {"run": identity, "repo": state["repo"], "base_revision": state["base_revision"],
              "decisions": plan["decisions"], "assumptions": plan.get("assumptions", []), "project_rules": plan.get("project_rules", [])}
    if review_id:
        core.require(review_id in state["reviews"], "Unknown review")
        review = state["reviews"][review_id]
        output.update({"review": review, "request": plan["request"], "acceptance_criteria": plan["acceptance_criteria"],
                       "diff_file": str(folder / review["diff"]), "role": state["config"]["models"]["reviewer"]})
        if review["kind"] == "package":
            output["package"] = core._spec(plan, review["package"])
            output["test_evidence"] = state["packages"][review["package"]].get("tests")
            output["red_evidence"] = state["packages"][review["package"]].get("red_evidence")
        else:
            output["packages"] = plan["packages"]
            output["test_evidence"] = state["integration"].get("verification")
        if compact:
            output["run_directory"] = str(folder)
            for key in ("test_evidence", "red_evidence"):
                evidence = output.get(key)
                if evidence is not None:
                    output[key] = {**evidence, "receipts": [
                        {field: value for field, value in receipt.items() if field != "output_tail"}
                        for receipt in evidence["receipts"]
                    ]}
    elif package_id:
        spec = core._spec(plan, package_id)
        record = state["packages"][package_id]
        output.update({"package": spec, "record": {key: value for key, value in record.items() if key not in {"baseline_entries", "history", "tests", "red_evidence"}},
                       "role": state["config"]["models"]["implementer"],
                       "dependency_results": {dependency: {key: state["packages"][dependency].get(key) for key in ("status", "changed_paths", "patch", "patch_sha256")} for dependency in spec["depends_on"]},
                       "findings": [review["result"] for review in state["reviews"].values() if review.get("result") and review["status"] in {"changes_requested", "needs_input"} and (review["package"] == package_id or review["kind"] == "overall")]})
    else:
        output["plan"] = plan
        output["models"] = state["config"]["models"]
    return output


def dispatch(args):
    repo = args.repo
    if args.group == "doctor":
        return {"version": __version__, "python": sys.version.split()[0], "git": shutil.which("git"),
                "platform": sys.platform, "native_agents": "must_be_checked_by_coordinator", "configuration": core.resolve_config(repo)}
    if args.group == "config":
        if args.action == "show":
            return core.resolve_config(repo, args.global_file)
        path = (args.global_file or core.global_config_path()) if args.scope == "global" else Path(repo).resolve() / ".bts/config.json"
        core.require(not (Path(repo) / ".bts").is_symlink(), "Project .bts must not be a symlink")
        core.save_config(path, core.read_json(args.file))
        return {"written": str(path), "configuration": core.resolve_config(repo, args.global_file)}
    if args.group == "plan":
        if args.action == "save":
            from bts.planning import save_plan
            core.require(args.notes_file.is_file() and not args.notes_file.is_symlink(), "Expected a regular planning notes file")
            core.require(args.notes_file.stat().st_size <= 16 * 1024 * 1024, "Planning investigation too large")
            return save_plan(repo, core.read_json(args.file), args.notes_file.read_text(encoding="utf-8"))
        return core.validate_plan(repo, core.read_json(args.file))
    if args.group == "run":
        if args.action == "start":
            settings = core.read_json(args.config_file) if args.config_file else core.resolve_config(repo)["effective"]
            return compact_status(core.start_run(repo, core.read_json(args.plan), settings, approved=args.approved,
                                                 planner_agent=args.planner_agent, planner_model=args.planner_model))
        if args.action == "status":
            if args.run:
                state = core.load_run(repo, args.run)
                return state if args.full else compact_status(state)
            states = core.list_runs(repo)
            return states if args.full else [compact_status(state) for state in states]
        if args.action == "check":
            result = check_run(repo, args.run)
            core.require(not result["issues"], "; ".join(result["issues"]))
            return result
        if args.action == "context":
            return context(repo, args.run, args.package, args.review, compact=args.compact)
        if args.action == "set-status":
            return compact_status(core.set_run_status(repo, args.run, args.status, args.reason))
        if args.action == "revise-plan":
            return core.revise_plan(repo, args.run, core.read_json(args.file), args.planner_agent, args.model, args.reason)
        if args.action == "apply":
            return compact_status(core.apply_result(repo, args.run))
    if args.group == "integration":
        if args.action == "bind":
            return core.bind_integration(repo, args.run, args.workspace)
        return core.verify_integration(repo, args.run)
    if args.group == "package":
        if args.action == "begin":
            result = core.begin_package(repo, args.run, args.package, args.workspace, args.agent, args.model)
            return {"package": result["package"]["id"], "workspace": result["record"]["workspace"], "role": result["role"]}
        if args.action == "red":
            return core.test_package(repo, args.run, args.package)
        if args.action == "submit":
            record = core.submit_package(repo, args.run, args.package)
            return {key: record.get(key) for key in ("status", "digest", "patch", "changed_paths", "tests")}
        if args.action == "integrate":
            return core.integrate_package(repo, args.run, args.package)
        if args.action == "correct":
            return core.request_correction(repo, args.run, args.package, args.workspace, args.reason)
        if args.action == "replace-worker":
            record = core.replace_worker(repo, args.run, args.package, args.agent, args.model, args.reason)
            return {"agent_id": record["agent_id"], "workspace": record["workspace"]}
    if args.group == "review":
        if args.action == "open":
            return core.open_review(repo, args.run, args.kind, args.workspace, args.agent, args.model, args.package)
        if args.action == "finish":
            return core.finish_review(repo, args.run, args.review, core.read_json(args.file))
        if args.action == "abandon":
            return core.abandon_review(repo, args.run, args.review, args.reason)
    if args.group == "agent":
        return core.observe_agent(repo, args.run, args.agent, model=args.model, input_tokens=args.input_tokens, output_tokens=args.output_tokens)
    raise core.BTSError("Unknown command")


def main(argv=None):
    try:
        args = parser().parse_args(argv)
        result = dispatch(args)
        print(json.dumps({"ok": True, "data": result}, ensure_ascii=False, indent=2))
        return 0
    except (core.BTSError, OSError, ValueError) as error:
        response = {"ok": False, "error": str(error), "kind": type(error).__name__}
        if isinstance(error, core.BTSError) and error.details is not None:
            response["details"] = error.details
        print(json.dumps(response, ensure_ascii=False, indent=2))
        return 1
    except core.TerminationRequested as error:
        print(json.dumps({"ok": False, "error": str(error), "kind": "Terminated"}))
        return 128 + error.signum
    except KeyboardInterrupt:
        print(json.dumps({"ok": False, "error": "Interrupted; inspect run status before resuming", "kind": "Interrupted"}))
        return 130
