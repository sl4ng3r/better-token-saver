"""Local, dependency-free workflow mechanics. Native agents are controlled by skills.

No model calls, commits, resets, stashes, pushes, or worktree deletion happen here.
The helper is a cooperative correctness layer, not an agent security sandbox.
"""

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import subprocess
import tempfile
import threading
import uuid


ROLES = ("planner", "implementer", "reviewer")
EFFORTS = {"minimal", "low", "medium", "high", "xhigh", "max", "ultra"}
RUN_ID = re.compile(r"^[a-f0-9]{16}$")
IDENTIFIER = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")
CASE_RESULT = re.compile(rb"BTS_CASE ([A-Za-z][A-Za-z0-9_-]{0,63}) (passed|failed|skipped)")
RUNTIME = ".bts/runs"


class BTSError(Exception):
    def __init__(self, message, *, details=None):
        super().__init__(message)
        self.details = details


class TerminationRequested(BaseException):
    def __init__(self, signum):
        self.signum = signum
        super().__init__(f"Terminated by signal {signum}; inspect run status before resuming")


def require(condition, message):
    if not condition:
        raise BTSError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def digest_bytes(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), f"Expected a regular JSON file: {path}")
    require(path.stat().st_size <= 16 * 1024 * 1024, f"JSON file too large: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs,
                          parse_constant=lambda value: (_ for _ in ()).throw(BTSError(f"Invalid JSON number: {value}")))
    except (ValueError, UnicodeError) as error:
        raise BTSError(f"Invalid JSON in {path}: {error}") from error


def atomic_write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.is_symlink(), f"Refusing symlink destination: {path}")
    fd, name = tempfile.mkstemp(prefix=".bts-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def write_json(path, value):
    atomic_write(path, json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n")


def _object(value, label, allowed=None):
    require(isinstance(value, dict), f"{label} must be an object")
    if allowed is not None:
        require(not (set(value) - set(allowed)), f"Unknown {label} fields: {sorted(set(value) - set(allowed))}")


def _string(value, label):
    require(isinstance(value, str) and value.strip() and "\x00" not in value, f"{label} must be a nonempty string")


def _strings(value, label, *, nonempty=False):
    require(isinstance(value, list), f"{label} must be a list")
    require(not nonempty or bool(value), f"{label} must not be empty")
    for item in value:
        _string(item, label)
    require(len(value) == len(set(value)), f"{label} contains duplicates")


def global_config_path():
    location = os.environ.get("XDG_CONFIG_HOME")
    root = Path(location) if location else Path.home() / ".config"
    require(root.is_absolute(), "XDG_CONFIG_HOME must be absolute")
    return root / "better-token-saver/config.json"


def validate_config(value, *, complete=False):
    _object(value, "config", {"schema_version", "models", "max_parallel_agents"})
    require(type(value.get("schema_version")) is int and value["schema_version"] == 1, "Unsupported config schema_version")
    models = value.get("models", {})
    _object(models, "models", ROLES)
    for role, settings in models.items():
        _object(settings, role, {"model", "reasoning_effort"})
        require(bool(settings), f"Empty role configuration: {role}")
        if "model" in settings:
            _string(settings["model"], f"{role}.model")
            require(settings["model"] == settings["model"].strip(), "Model ID must not contain surrounding whitespace")
        if "reasoning_effort" in settings:
            require(isinstance(settings["reasoning_effort"], str) and settings["reasoning_effort"] in EFFORTS, f"Invalid reasoning effort for {role}")
    if "max_parallel_agents" in value:
        limit = value["max_parallel_agents"]
        require(type(limit) is int and 1 <= limit <= 16, "max_parallel_agents must be an integer from 1 to 16")
    if complete:
        require(all(models.get(role, {}).get("model") for role in ROLES), "Configure all three model roles first")
    return value


def save_config(path, value):
    validate_config(value)
    write_json(path, value)
    return value


def resolve_config(repo, global_path=None):
    root = Path(repo).resolve()
    personal = Path(global_path) if global_path is not None else global_config_path()
    project = root / ".bts/config.json"
    require(not (root / ".bts").is_symlink(), "Project .bts directory must not be a symlink")
    effective = {"schema_version": 1, "models": {}, "max_parallel_agents": 3}
    sources = {"schema_version": "default", "max_parallel_agents": "default"}
    layers = {}
    for name, path in (("global", personal), ("project", project)):
        data = read_json(path) if path.exists() or path.is_symlink() else None
        layers[name] = data
        if data is None:
            continue
        validate_config(data)
        for key, value in data.items():
            if key == "models":
                for role, settings in value.items():
                    effective["models"].setdefault(role, {}).update(settings)
                    sources.update({f"models.{role}.{field}": name for field in settings})
            else:
                effective[key] = value
                sources[key] = name
    return {"effective": effective, "sources": sources, "layers": layers,
            "paths": {"global": str(personal), "project": str(project)},
            "missing_roles": [role for role in ROLES if not effective["models"].get(role, {}).get("model")]}


def _git(root, *args, input=None, env=None):
    # Ignore ambient Git routing/index variables: each operation names its root.
    environment = {key: value for key, value in os.environ.items()
                   if not key.startswith("GIT_")}
    environment.update({"GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1"})
    if env:
        environment.update(env)
    result = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-C", str(root), *args],
                            input=input, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environment)
    if result.returncode:
        raise BTSError(f"git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def common_dir(root):
    return str(Path(os.fsdecode(_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")).strip()).resolve())


def repository(path):
    root = Path(path).resolve()
    top = Path(os.fsdecode(_git(root, "rev-parse", "--show-toplevel")).strip()).resolve()
    require(root == top, "Pass the repository/worktree root, not a subdirectory")
    _git(root, "rev-parse", "--verify", "HEAD")
    return root


def head(root):
    return _git(root, "rev-parse", "HEAD").decode().strip()


def safe_path(root, value, *, dot=False):
    _string(value, "path")
    require("\\" not in value and "\n" not in value and "\r" not in value, f"Nonportable path: {value!r}")
    if dot and value == ".":
        return Path(root)
    parts = PurePosixPath(value).parts
    require(not value.startswith("/") and parts and all(part not in {"..", "."} for part in value.split("/")), f"Expected a normalized repository-relative path: {value}")
    lowered = tuple(part.casefold() for part in parts)
    require(".git" not in lowered and not (len(parts) >= 2 and lowered[0] == ".bts" and lowered[1] in {"runs", "plans"}), f"Reserved BTS/Git path: {value}")
    result = Path(root) / value
    require(result.resolve().is_relative_to(Path(root).resolve()), f"Path escapes repository through a symlink: {value}")
    return result


def _test_specs(root, tests, label):
    require(isinstance(tests, list) and tests, f"{label} needs at least one test command")
    ids = set()
    for test in tests:
        _object(test, "test", {"id", "argv", "cwd", "timeout_seconds", "required_cases"})
        _string(test.get("id"), "test.id")
        require(IDENTIFIER.fullmatch(test["id"]) and test["id"] not in ids, "Test IDs must be unique identifiers")
        ids.add(test["id"])
        args = test.get("argv")
        require(isinstance(args, list) and args, "test.argv must be a nonempty argument array, never a shell command string")
        for arg in args:
            require(isinstance(arg, str) and "\x00" not in arg, "Test arguments must be strings without NUL")
        _string(args[0], "test executable")
        require(Path(args[0]).name.casefold() not in {"sh", "bash", "zsh", "dash", "ksh", "fish", "cmd", "cmd.exe", "powershell", "powershell.exe", "pwsh", "pwsh.exe"}, "Use direct test executable arguments, not a shell interpreter")
        safe_path(root, test.get("cwd", "."), dot=True)
        timeout = test.get("timeout_seconds", 300)
        require(type(timeout) is int and 1 <= timeout <= 3600, "Test timeout must be an integer from 1 to 3600 seconds")
        if "required_cases" in test:
            cases = test["required_cases"]
            require(isinstance(cases, list) and bool(cases) and
                    all(isinstance(case, str) and IDENTIFIER.fullmatch(case) for case in cases) and
                    len(set(cases)) == len(cases),
                    "test.required_cases must be a nonempty array of unique identifiers")


def validate_plan(repo, plan):
    root = repository(repo)
    _object(plan, "plan", {"schema_version", "title", "request", "base_revision", "acceptance_criteria", "decisions", "assumptions", "risks", "project_rules", "integration_tests", "packages"})
    require(type(plan.get("schema_version")) is int and plan["schema_version"] == 1, "Unsupported plan schema_version")
    for field in ("title", "request", "base_revision"):
        _string(plan.get(field), field)
    require(plan["base_revision"] == head(root), "Plan base_revision differs from repository HEAD; recheck the plan")
    for field in ("acceptance_criteria", "decisions"):
        _strings(plan.get(field), field, nonempty=True)
    for field in ("assumptions", "risks", "project_rules"):
        _strings(plan.get(field, []), field)
    _test_specs(root, plan.get("integration_tests"), "integration_tests")
    packages = plan.get("packages")
    require(isinstance(packages, list) and packages, "Plan must contain packages")
    by_id = {}
    fields = {"id", "title", "objective", "acceptance_criteria", "depends_on", "write_paths", "test_paths", "exclusive_resources", "references", "impacts", "implementation_steps", "tests", "escalation_conditions", "tdd_exception"}
    for package in packages:
        _object(package, "package", fields)
        for field in ("id", "title", "objective"):
            _string(package.get(field), f"package.{field}")
        identity = package["id"]
        require(IDENTIFIER.fullmatch(identity) and identity not in by_id, "Package IDs must be unique identifiers")
        by_id[identity] = package
        for field in ("acceptance_criteria", "implementation_steps", "escalation_conditions", "write_paths"):
            _strings(package.get(field), f"{identity}.{field}", nonempty=True)
        for field in ("depends_on", "test_paths", "exclusive_resources"):
            _strings(package.get(field, [] if field != "depends_on" else None), f"{identity}.{field}")
        for path in package["write_paths"]:
            destination = safe_path(root, path)
            require(not destination.is_dir(), f"write_paths must name exact files, not directories: {path}")
        require(set(package.get("test_paths", [])) <= set(package["write_paths"]), "test_paths must be included in write_paths")
        if "tdd_exception" in package:
            _string(package["tdd_exception"], "tdd_exception")
        else:
            require(bool(package.get("test_paths")), f"{identity} needs test_paths for TDD or an explicit non-runtime tdd_exception")
        refs = package.get("references")
        require(isinstance(refs, list) and refs, f"{identity} needs existing code references, including for new files")
        for reference in refs:
            _object(reference, "reference", {"path", "symbol", "excerpt", "sha256", "line"})
            path = safe_path(root, reference.get("path"))
            require(path.is_file() and not path.is_symlink(), f"Reference is not a regular existing file: {path}")
            for field in ("symbol", "excerpt", "sha256"):
                _string(reference.get(field), f"reference.{field}")
            content = path.read_bytes()
            require(digest_bytes(content) == reference["sha256"], f"Stale reference hash: {reference['path']}")
            require(reference["excerpt"].encode() in content, f"Reference excerpt not found: {reference['path']}")
            if "line" in reference:
                require(type(reference["line"]) is int and reference["line"] > 0, "Reference line must be a positive integer")
        impacts = package.get("impacts")
        require(isinstance(impacts, list) and impacts, f"{identity} needs explicit impact references")
        for impact in impacts:
            _object(impact, "impact", {"path", "symbol", "reason"})
            safe_path(root, impact.get("path"))
            _string(impact.get("symbol"), "impact.symbol")
            _string(impact.get("reason"), "impact.reason")
        _test_specs(root, package.get("tests"), identity)
    ancestors = {}
    order = []

    def visit(identity, active):
        require(identity in by_id, f"Unknown dependency: {identity}")
        require(identity not in active, f"Dependency cycle at {identity}")
        if identity in ancestors:
            return ancestors[identity]
        parents = set()
        for dependency in by_id[identity].get("depends_on", []):
            parents.add(dependency)
            parents.update(visit(dependency, active | {identity}))
        ancestors[identity] = parents
        order.append(identity)
        return parents

    for identity in by_id:
        visit(identity, set())
    for index, left in enumerate(packages):
        for right in packages[index + 1:]:
            ordered = left["id"] in ancestors[right["id"]] or right["id"] in ancestors[left["id"]]
            writes_left, writes_right = set(left["write_paths"]), set(right["write_paths"])
            reads_left = {r["path"] for r in left["references"]}
            reads_right = {r["path"] for r in right["references"]}
            shared = writes_left & (writes_right | reads_right) or writes_right & reads_left
            resources = set(left.get("exclusive_resources", [])) & set(right.get("exclusive_resources", []))
            require(ordered or not (shared or resources), f"Packages {left['id']} and {right['id']} share writes/reads/resources; declare their dependency order")
            # A parent/child path pair cannot be edited concurrently or represented as two files.
            for a in writes_left:
                for b in writes_right:
                    overlap = a.startswith(b + "/") or b.startswith(a + "/")
                    require(not overlap, f"Conflicting file/directory paths: {a}, {b}")
    return {"package_order": order, "plan_sha256": digest_bytes(canonical(plan))}


@dataclass(frozen=True)
class Snapshot:
    tree: str
    digest: str
    patch: bytes
    entries: dict


def tree_patch(root, before, after):
    return _git(root, "diff", "--binary", "--full-index", "--no-ext-diff", "--no-textconv", "--no-renames", before, after, "--")


def snapshot(repo):
    root = repository(repo)
    with tempfile.TemporaryDirectory(prefix="bts-index-") as temporary:
        index = str(Path(temporary) / "index")
        env = {"GIT_INDEX_FILE": index}
        _git(root, "read-tree", "HEAD", env=env)
        _git(root, "add", "--all", "--", ".", ":(exclude).bts/runs/**", ":(exclude).bts/plans/**", env=env)
        entries = {}
        for record in _git(root, "ls-files", "--stage", "-z", env=env).split(b"\0"):
            if record:
                metadata, name = record.split(b"\t", 1)
                mode, oid, stage = metadata.decode().split()
                require(stage == "0" and mode != "160000", "Unmerged files and submodules are not supported in BTS v1")
                entries[os.fsdecode(name)] = {"mode": mode, "oid": oid}
        tree = _git(root, "write-tree", env=env).decode().strip()
    patch = tree_patch(root, "HEAD", tree)
    return Snapshot(tree, digest_bytes(patch), patch, entries)


def changed_paths(before, after):
    return sorted(name for name in set(before) | set(after) if before.get(name) != after.get(name))


def clean(root):
    require(not _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"), "Repository/worktree has staged, unstaged, or untracked changes; preserve them and start from a clean Git state")


def _runtime(root, create=False):
    for part in (root / ".bts", root / RUNTIME):
        require(not part.is_symlink(), f"Runtime directory must not be a symlink: {part}")
    folder = root / RUNTIME
    if create:
        folder.mkdir(parents=True, exist_ok=True)
        ignore = folder / ".gitignore"
        if not ignore.exists():
            atomic_write(ignore, b"*\n")
        require(not _git(root, "ls-files", "--", RUNTIME), "BTS runtime files must never be tracked")
    return folder


def _run_dir(root, identity):
    require(isinstance(identity, str) and RUN_ID.fullmatch(identity), "Invalid run ID")
    folder = _runtime(root) / identity
    require(folder.is_dir() and not folder.is_symlink(), f"Run does not exist: {identity}")
    return folder


def _load(root, identity):
    folder = _run_dir(root, identity)
    state = read_json(folder / "state.json")
    require(state.get("schema_version") == 1 and state.get("id") == identity and state.get("repo") == str(root), "Run state identity/version mismatch")
    plan = plan_for_state(folder, state)
    require(digest_bytes(canonical(state["config"])) == state.get("config_sha256"), "Run configuration snapshot changed")
    return folder, state, plan


def plan_for_state(folder, state):
    initial = read_json(folder / "plan.json")
    require(digest_bytes(canonical(initial)) == state.get("approved_plan_sha256", state["plan_sha256"]), "Saved approved plan changed")
    if state.get("plan_artifact"):
        plan = json.loads(_artifact(folder, state["plan_artifact"]), object_pairs_hook=_pairs)
    else:
        plan = initial
    require(digest_bytes(canonical(plan)) == state["plan_sha256"], "Saved current plan changed after approval/amendment")
    return plan


def _save(folder, state, event, **details):
    state["updated_at"] = now()
    state["events"].append({"time": state["updated_at"], "event": event, **details})
    write_json(folder / "state.json", state)


@contextmanager
def _transaction(repo, identity, *, running=True):
    root = repository(repo)
    folder = _run_dir(root, identity)
    lock_path = folder / ".lock"
    require(not lock_path.is_symlink(), "Run lock must not be a symlink")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        folder, state, plan = _load(root, identity)
        if running:
            require(state["status"] == "running", f"Run is {state['status']}; inspect status and explicitly resume first")
            _base_check(root, state)
        yield root, folder, state, plan


def load_run(repo, identity):
    with _transaction(repo, identity, running=False) as (_, _, state, _):
        return state


def list_runs(repo):
    root = repository(repo)
    folder = _runtime(root)
    if not folder.exists():
        return []
    return [load_run(root, path.name) for path in sorted(folder.iterdir()) if RUN_ID.fullmatch(path.name) and path.is_dir()]


def start_run(repo, plan, config, *, approved=False, planner_agent=None, planner_model=None):
    root = repository(repo)
    require(approved is True, "Explicit user plan approval is required")
    validate_config(config, complete=True)
    validate_plan(root, plan)
    clean(root)
    runtime = _runtime(root, create=True)
    lock_path = runtime / ".start.lock"
    require(not lock_path.is_symlink(), "Startup lock must not be a symlink")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _start_run_locked(root, plan, config, approved=approved,
                                 planner_agent=planner_agent, planner_model=planner_model)


def _start_run_locked(repo, plan, config, *, approved=False, planner_agent=None, planner_model=None):
    root = repository(repo)
    require(approved is True, "Explicit user plan approval is required")
    validate_config(config, complete=True)
    validated = validate_plan(root, plan)
    clean(root)
    require(all(run["status"] in {"completed", "cancelled"} for run in list_runs(root)), "Another unfinished BTS run exists in this checkout; resume or cancel it")
    if planner_model is not None:
        require(planner_model == config["models"]["planner"]["model"], "Planner model differs from configuration")
    folder = _runtime(root, create=True) / uuid.uuid4().hex[:16]
    folder.mkdir(mode=0o700)
    state = {"schema_version": 1, "id": folder.name, "repo": str(root), "base_revision": head(root),
             "plan_sha256": validated["plan_sha256"], "approved_plan_sha256": validated["plan_sha256"], "plan_artifact": None, "config": config,
             "config_sha256": digest_bytes(canonical(config)), "status": "running", "created_at": now(),
             "integration": None, "packages": {package["id"]: {"status": "pending", "attempt": 0} for package in plan["packages"]},
             "reviews": {}, "agents": {}, "events": [], "stagnation": {}, "retired_workspaces": [],
             "git_common_dir": common_dir(root), "usage": {"tokens": None, "source": "not_reported_by_host"}}
    if planner_agent:
        _agent(state, planner_agent, "planner", planner_model or config["models"]["planner"]["model"])
    write_json(folder / "plan.json", plan)
    _save(folder, state, "run_approved", plan_sha256=state["plan_sha256"])
    return state


def _agent(state, identity, role, model):
    _string(identity, "agent ID")
    require(model == state["config"]["models"][role]["model"], f"Wrong model for {role}; no fallback is allowed")
    require(identity not in state["agents"], "Agent ID already used; use a fresh independent agent")
    state["agents"][identity] = {"role": role, "requested_model": model, "observed_model": None}
    state["usage"]["tokens"] = None
    state["usage"]["complete_for_registered_agents"] = False


def _spec(plan, identity):
    for package in plan["packages"]:
        if package["id"] == identity:
            return package
    raise BTSError(f"Unknown package: {identity}")


def _base_check(root, state):
    require(head(root) == state["base_revision"], "Original repository HEAD changed; do not apply or continue against a different revision")


def _workspace(root, state, path):
    target = repository(path)
    require(target != root and not target.is_relative_to(root / RUNTIME), "Use a separate native worktree, not the source checkout or BTS storage")
    require(common_dir(root) == common_dir(target), "Workspace must be a worktree of the same repository")
    require(head(target) == state["base_revision"], "Workspace must start at the approved base revision")
    used = {state["repo"]}
    if state.get("integration"):
        used.add(state["integration"]["workspace"])
    used.update(package["workspace"] for package in state["packages"].values() if package.get("workspace"))
    used.update(review["workspace"] for review in state["reviews"].values())
    used.update(state.get("retired_workspaces", []))
    require(str(target) not in used, "Workspace is already assigned to another role")
    clean(target)
    return target


def _candidate(state, path):
    root = repository(path)
    require(str(root) == str(path), "Assigned workspace path was redirected through a symlink")
    require(common_dir(root) == state["git_common_dir"] and head(root) == state["base_revision"],
            "Workspace repository or HEAD changed; agents must not create commits or switch branches")
    return snapshot(root)


def _apply(root, patch):
    if patch:
        _git(root, "apply", "--check", "--binary", "-", input=patch)
        _git(root, "apply", "--binary", "-", input=patch)


def _put_artifact(folder, suffix, data):
    name = f"artifacts/{uuid.uuid4().hex}{suffix}"
    atomic_write(folder / name, data)
    return name


def _artifact(folder, name):
    require(isinstance(name, str) and re.fullmatch(r"artifacts/[a-f0-9]{32}\.(patch|json|log)", name), "Invalid artifact name")
    path = folder / name
    require(not (folder / "artifacts").is_symlink() and not path.is_symlink() and path.is_file(), "Artifact missing or symlinked")
    return path.read_bytes()


def bind_integration(repo, identity, workspace):
    with _transaction(repo, identity) as (root, folder, state, _):
        _base_check(root, state)
        require(state["integration"] is None, "Integration workspace already assigned")
        target = _workspace(root, state, workspace)
        current = _candidate(state, str(target))
        state["integration"] = {"workspace": str(target), "digest": current.digest, "tree": current.tree,
                                "integrated": [], "verification": None, "overall_review": None}
        _save(folder, state, "integration_bound", workspace=str(target))
        return state["integration"]


def _integration(state):
    require(state["integration"] is not None, "Bind an integration workspace first")
    info = state["integration"]
    current = _candidate(state, info["workspace"])
    require(current.digest == info["digest"], "Integration workspace changed outside recorded integration; inspect before continuing")
    return info, current


def _active_count(state):
    workers = sum(package["status"] in {"implementing", "changes_requested"} for package in state["packages"].values())
    reviewers = sum(review["status"] == "open" for review in state["reviews"].values())
    return workers + reviewers


def begin_package(repo, identity, package_id, workspace, agent_id, model):
    with _transaction(repo, identity) as (root, folder, state, plan):
        _base_check(root, state)
        package = _spec(plan, package_id)
        record = state["packages"][package_id]
        require(record["status"] == "pending", "Package already started; resume its existing worker instead")
        info, baseline = _integration(state)
        require(all(dependency in info["integrated"] for dependency in package["depends_on"]), "Package dependencies must be accepted and integrated first")
        require(_active_count(state) < state["config"].get("max_parallel_agents", 3), "BTS concurrency limit reached")
        _agent(state, agent_id, "implementer", model)
        target = _workspace(root, state, workspace)
        _apply(target, baseline.patch)
        record.update({"status": "implementing", "workspace": str(target), "agent_id": agent_id,
                       "baseline_tree": baseline.tree,
                       "baseline_digest": baseline.digest, "baseline_integrated": list(info["integrated"]),
                       "red_evidence": None, "tests": None, "review_id": None})
        _save(folder, state, "package_started", package=package_id, agent=agent_id)
        return {"package": package, "record": record, "role": state["config"]["models"]["implementer"]}


def _scope(package, record, current):
    raw = _git(record["workspace"], "diff", "--name-only", "-z", "--no-renames", "--no-ext-diff", "--no-textconv", record["baseline_tree"], current.tree, "--")
    changes = sorted(os.fsdecode(path) for path in raw.split(b"\0") if path)
    require(set(changes) <= set(package["write_paths"]), f"Changes outside package write_paths: {sorted(set(changes) - set(package['write_paths']))}")
    return changes


def execute_tests(workspace, specs, output_dir):
    require(threading.current_thread() is threading.main_thread(), "Run test commands in a helper process main thread for reliable signal cleanup")
    previous = signal.getsignal(signal.SIGTERM)

    def terminate(signum, _frame):
        raise TerminationRequested(signum)

    signal.signal(signal.SIGTERM, terminate)
    try:
        return _execute_tests(workspace, specs, output_dir)
    finally:
        signal.signal(signal.SIGTERM, previous)


def _execute_tests(workspace, specs, output_dir):
    root = repository(workspace)
    receipts = []
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    for test in specs:
        cwd = safe_path(root, test.get("cwd", "."), dot=True)
        require(cwd.is_dir(), f"Test working directory does not exist: {cwd}")
        log = Path(output_dir) / f"{uuid.uuid4().hex}.log"
        timed_out = False
        launch_error = None
        with log.open("wb") as output:
            try:
                environment = dict(os.environ)
                # Independent Python test runs must not consume bytecode from a prior
                # red phase when source changes retain the same size and timestamp.
                environment.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": str(Path(output_dir) / (log.stem + "-pycache"))})
                process = subprocess.Popen(test["argv"], cwd=cwd, stdout=output, stderr=subprocess.STDOUT,
                                           stdin=subprocess.DEVNULL, start_new_session=True, env=environment)
                try:
                    code = process.wait(timeout=test.get("timeout_seconds", 300))
                except subprocess.TimeoutExpired:
                    timed_out = True
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    code = process.wait()
                except BaseException:
                    # Keep the run lock until detached test descendants are stopped.
                    # In particular, Ctrl-C must not leave tests mutating a worktree.
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    raise
            except OSError as error:
                launch_error = str(error)
                code = None
                output.write(str(error).encode())
        evidence = {}
        with log.open("rb") as output:
            if "required_cases" in test:
                evidence = _case_evidence(output, test["required_cases"])
            output.seek(max(0, log.stat().st_size - 12000))
            tail = output.read().decode(errors="replace")
        receipts.append({"id": test["id"], "argv": test["argv"], "cwd": test.get("cwd", "."),
                         "returncode": code, "timed_out": timed_out, "launch_error": launch_error,
                         "log": f"artifacts/{log.name}", "output_tail": tail, "finished_at": now(), **evidence})
    return receipts


def _case_evidence(output, required_cases):
    results = dict.fromkeys(required_cases, "missing")
    invalid = 0
    for raw in output:
        line = raw.rstrip(b"\r\n")
        if line != b"BTS_CASE" and not line.startswith((b"BTS_CASE ", b"BTS_CASE\t")):
            continue
        match = CASE_RESULT.fullmatch(line)
        if not match:
            invalid += 1
            continue
        case, result = (value.decode("ascii") for value in match.groups())
        if case in results:
            results[case] = result if results[case] == "missing" else "duplicate"
    return {"case_results": results, "invalid_case_markers": invalid}


def _passed(receipts):
    return bool(receipts) and all(
        item["returncode"] == 0 and not item["timed_out"] and not item["launch_error"]
        and not item.get("invalid_case_markers")
        and all(result == "passed" for result in item.get("case_results", {}).values())
        for item in receipts
    )


def _observed_failure(receipt):
    code = receipt["returncode"]
    if code is None or code <= 0 or receipt["timed_out"] or receipt["launch_error"]:
        return False
    results = receipt.get("case_results")
    return results is None or (
        not receipt["invalid_case_markers"] and "duplicate" not in results.values()
        and "failed" in results.values()
    )


def test_package(repo, identity, package_id, *, phase="red"):
    require(phase == "red", "Use package submit for green tests")
    with _transaction(repo, identity) as (_, folder, state, plan):
        package = _spec(plan, package_id)
        record = state["packages"][package_id]
        require(record["status"] == "implementing", "Red test evidence must precede the first submission")
        before = _candidate(state, record["workspace"])
        changes = _scope(package, record, before)
        require(bool(changes) and set(changes) <= set(package.get("test_paths", [])), "Red phase may change only planned test_paths, before production edits")
        receipts = execute_tests(record["workspace"], package["tests"], folder / "artifacts")
        require(_candidate(state, record["workspace"]).digest == before.digest, "Tests modified source files; inspect and rerun")
        met = any(_observed_failure(item) for item in receipts)
        record["red_evidence"] = {"digest": before.digest, "tree": before.tree, "receipts": receipts, "expectation_met": met}
        _save(folder, state, "red_tests", package=package_id, expectation_met=met)
        require(met, "Red phase needs an expected failing regression test, not a successful test, launch failure or timeout")
        return record["red_evidence"]


def submit_package(repo, identity, package_id):
    with _transaction(repo, identity) as (_, folder, state, plan):
        package = _spec(plan, package_id)
        record = state["packages"][package_id]
        require(record["status"] in {"implementing", "changes_requested"}, "Package cannot be submitted in its current state")
        require(package.get("tdd_exception") or (record.get("red_evidence") or {}).get("expectation_met"), "Run the failing regression tests before implementing production changes")
        current = _candidate(state, record["workspace"])
        changes = _scope(package, record, current)
        require(changes, "Empty package: do not submit or create an empty commit")
        receipts = execute_tests(record["workspace"], package["tests"], folder / "artifacts")
        require(_candidate(state, record["workspace"]).digest == current.digest, "Tests modified source files; inspect and rerun")
        record["tests"] = {"digest": current.digest, "receipts": receipts, "passed": _passed(receipts)}
        if not _passed(receipts):
            _stagnation(state, f"tests:{package_id}", current.digest)
            _save(folder, state, "package_tests_failed", package=package_id)
            raise BTSError("Package tests failed", details=record["tests"])
        delta = tree_patch(record["workspace"], record["baseline_tree"], current.tree)
        record.update({"status": "awaiting_review", "attempt": record["attempt"] + 1, "digest": current.digest,
                       "tree": current.tree, "patch": _put_artifact(folder, ".patch", delta),
                       "patch_sha256": digest_bytes(delta), "changed_paths": changes, "review_id": None})
        _save(folder, state, "package_submitted", package=package_id, digest=current.digest)
        return record


def open_review(repo, identity, kind, workspace, agent_id, model, package_id=None):
    with _transaction(repo, identity) as (root, folder, state, plan):
        require(kind in {"package", "overall"}, "Review kind must be package or overall")
        require(_active_count(state) < state["config"].get("max_parallel_agents", 3), "BTS concurrency limit reached")
        if kind == "package":
            _spec(plan, package_id)
            record = state["packages"][package_id]
            require(record["status"] == "awaiting_review" and record.get("review_id") is None, "Package must be submitted with passing tests and no active review")
            candidate = _candidate(state, record["workspace"])
            require(candidate.digest == record["digest"], "Package changed after tests/submission")
            diff_artifact = record["patch"]
        else:
            info, candidate = _integration(state)
            require(all(record["status"] == "integrated" for record in state["packages"].values()), "Integrate all accepted packages before the overall review")
            require((info.get("verification") or {}).get("digest") == candidate.digest and info["verification"]["passed"], "Run integration verification before overall review")
            require(not info.get("overall_review"), "Overall review already exists; invalidate it through a correction first")
            diff_artifact = _put_artifact(folder, ".patch", candidate.patch)
        _agent(state, agent_id, "reviewer", model)
        target = _workspace(root, state, workspace)
        _apply(target, candidate.patch)
        require(_candidate(state, str(target)).digest == candidate.digest, "Review workspace does not reproduce the candidate")
        review_id = uuid.uuid4().hex[:16]
        review = {"id": review_id, "kind": kind, "package": package_id, "agent_id": agent_id,
                  "workspace": str(target), "digest": candidate.digest, "status": "open", "diff": diff_artifact,
                  "created_at": now(), "result": None}
        state["reviews"][review_id] = review
        if kind == "package":
            record["review_id"] = review_id
        else:
            info["overall_review"] = review_id
        _save(folder, state, "review_started", review=review_id, agent=agent_id)
        return review


def validate_review(result):
    _object(result, "review result", {"verdict", "findings", "summary"})
    require(result.get("verdict") in {"pass", "changes_requested", "needs_input"}, "Invalid review verdict")
    _string(result.get("summary"), "review.summary")
    findings = result.get("findings")
    require(isinstance(findings, list), "Review findings must be a list")
    ids = set()
    for finding in findings:
        _object(finding, "finding", {"id", "path", "symbol", "severity", "category", "problem", "scenario", "expected", "evidence"})
        for field in ("id", "path", "symbol", "severity", "category", "problem", "scenario", "expected", "evidence"):
            _string(finding.get(field), f"finding.{field}")
        require(finding["id"] not in ids, "Duplicate finding ID")
        ids.add(finding["id"])
        require(finding["severity"] in {"critical", "high", "medium", "low"}, "Invalid finding severity")
        require(finding["category"] in {"technical", "business"}, "Invalid finding category")
    require((result["verdict"] == "pass") == (not findings), "A pass must have no open findings; other verdicts need concrete findings")
    require(result["verdict"] != "needs_input" or any(f["category"] == "business" for f in findings), "needs_input requires a business decision")
    require(not any(f["category"] == "business" for f in findings) or result["verdict"] == "needs_input", "Business uncertainty must request user input")
    return result


def finish_review(repo, identity, review_id, result):
    validate_review(result)
    with _transaction(repo, identity) as (_, folder, state, _):
        require(review_id in state["reviews"], "Unknown review ID")
        review = state["reviews"][review_id]
        require(review["status"] == "open", "Review already completed/abandoned")
        require(_candidate(state, review["workspace"]).digest == review["digest"], "Reviewer modified reviewed source; discard this review and inspect changes")
        if review["kind"] == "package":
            record = state["packages"][review["package"]]
            require(record["review_id"] == review_id and _candidate(state, record["workspace"]).digest == review["digest"], "Review is stale; the candidate changed")
            record["status"] = "accepted" if result["verdict"] == "pass" else "changes_requested"
        else:
            info, candidate = _integration(state)
            require(candidate.digest == review["digest"] and info["overall_review"] == review_id, "Overall review is stale")
        review.update({"status": result["verdict"], "result": result, "finished_at": now()})
        if result["verdict"] == "needs_input":
            state["status"] = "needs_input"
        if result["verdict"] == "changes_requested":
            key = review["package"] if review["kind"] == "package" else "overall"
            stable_findings = [{field: item[field] for field in ("path", "symbol", "category", "problem", "scenario", "expected")} for item in result["findings"]]
            fingerprint = digest_bytes(canonical(sorted(stable_findings, key=lambda item: canonical(item))))
            _stagnation(state, f"review:{key}", fingerprint)
        _save(folder, state, "review_finished", review=review_id, verdict=result["verdict"])
        return review


def integrate_package(repo, identity, package_id):
    with _transaction(repo, identity) as (_, folder, state, _):
        record = state["packages"].get(package_id)
        require(record is not None and record["status"] == "accepted", "Package needs an independent passing review before integration")
        require(_candidate(state, record["workspace"]).digest == record["digest"], "Accepted worker source changed after review")
        review = state["reviews"][record["review_id"]]
        require(review["status"] == "pass" and review["digest"] == record["digest"], "Passing review does not match the package")
        info, _ = _integration(state)
        patch = _artifact(folder, record["patch"])
        require(digest_bytes(patch) == record["patch_sha256"], "Package patch was changed after review")
        _apply(info["workspace"], patch)
        current = _candidate(state, info["workspace"])
        info.update({"digest": current.digest, "tree": current.tree, "verification": None, "overall_review": None})
        info["integrated"].append(package_id)
        record["status"] = "integrated"
        _save(folder, state, "package_integrated", package=package_id, digest=current.digest)
        return info


def verify_integration(repo, identity):
    with _transaction(repo, identity) as (_, folder, state, plan):
        require(all(package["status"] == "integrated" for package in state["packages"].values()), "All packages must be integrated first")
        info, current = _integration(state)
        receipts = execute_tests(info["workspace"], plan["integration_tests"], folder / "artifacts")
        require(_candidate(state, info["workspace"]).digest == current.digest, "Integration tests modified source files")
        info["verification"] = {"digest": current.digest, "receipts": receipts, "passed": _passed(receipts)}
        _save(folder, state, "integration_tested", passed=info["verification"]["passed"])
        require(info["verification"]["passed"], "Integration tests failed; correct the responsible package and verify again")
        return info["verification"]


def apply_result(repo, identity):
    with _transaction(repo, identity) as (root, folder, state, _):
        _base_check(root, state)
        clean(root)
        info, current = _integration(state)
        require(all(record["status"] == "integrated" for record in state["packages"].values()), "Not all packages are integrated")
        verification = info.get("verification") or {}
        require(verification.get("passed") and verification.get("digest") == current.digest, "Missing passing integration tests for current source")
        review = state["reviews"].get(info.get("overall_review"), {})
        require(review.get("status") == "pass" and review.get("digest") == current.digest, "Missing independent passing overall review for current source")
        _apply(root, current.patch)
        require(snapshot(root).digest == current.digest, "Applied output differs from reviewed source; preserve work and inspect")
        state.update({"status": "completed", "result_digest": current.digest, "completed_at": now()})
        _save(folder, state, "result_applied", digest=current.digest)
        return state


def set_run_status(repo, identity, status, reason):
    require(status in {"running", "paused", "blocked", "needs_input", "cancelled"}, "Unsupported run status")
    _string(reason, "status reason")
    with _transaction(repo, identity, running=False) as (_, folder, state, _):
        require(state["status"] not in {"completed", "cancelled"}, "Finished runs cannot resume")
        if status == "running":
            require(not any(agent.get("observed_model") is not None and agent["observed_model"] != agent["requested_model"] for agent in state["agents"].values()),
                    "A host-observed model mismatch requires cancellation and a correctly configured new run")
        state.update({"status": status, "reason": reason})
        _save(folder, state, "run_status_changed", status=status, reason=reason)
        return state


def _stagnation(state, key, fingerprint):
    previous = state["stagnation"].get(key, {})
    count = previous.get("count", 0) + 1 if previous.get("fingerprint") == fingerprint else 0
    state["stagnation"][key] = {"fingerprint": fingerprint, "count": count}
    if count >= 3:
        state["status"] = "blocked"
        state["reason"] = "Three consecutive correction attempts made no progress; diagnose before resuming"


def abandon_review(repo, identity, review_id, reason):
    _string(reason, "abandon reason")
    with _transaction(repo, identity) as (_, folder, state, _):
        review = state["reviews"].get(review_id)
        require(review is not None and review["status"] == "open", "Only open reviews can be abandoned")
        review.update({"status": "abandoned", "reason": reason, "finished_at": now()})
        if review["kind"] == "package":
            record = state["packages"][review["package"]]
            record["review_id"] = None
            if _candidate(state, record["workspace"]).digest != record["digest"]:
                record["status"] = "changes_requested"
        else:
            state["integration"]["overall_review"] = None
        _save(folder, state, "review_abandoned", review=review_id, reason=reason)
        return review


def request_correction(repo, identity, package_id, replacement_workspace, reason):
    """Retain prior worktrees; rebuild an integration snapshot without invalidated work."""
    _string(reason, "correction reason")
    with _transaction(repo, identity) as (root, folder, state, plan):
        _spec(plan, package_id)
        require(state["packages"][package_id]["status"] == "integrated", "Use normal package corrections before integration")
        require(_active_count(state) == 0, "Finish/abandon active agents before rebuilding integration")
        info, _ = _integration(state)
        affected = {package_id}
        while True:
            expanded = affected | {p["id"] for p in plan["packages"] if set(p["depends_on"]) & affected}
            if expanded == affected:
                break
            affected = expanded
        target = _workspace(root, state, replacement_workspace)
        retained = [p for p in info["integrated"] if p not in affected]
        for keep in retained:
            record = state["packages"][keep]
            patch = _artifact(folder, record["patch"])
            require(digest_bytes(patch) == record["patch_sha256"], "Retained package patch changed")
            _apply(target, patch)
        rebuilt = _candidate(state, str(target))
        state["retired_workspaces"].append(info["workspace"])
        state["integration"] = {"workspace": str(target), "digest": rebuilt.digest, "tree": rebuilt.tree,
                                "integrated": retained, "verification": None, "overall_review": None}
        for affected_id in affected:
            record = state["packages"][affected_id]
            if record.get("review_id"):
                state["reviews"][record["review_id"]]["superseded"] = True
            if affected_id == package_id:
                record["status"] = "changes_requested"
                record["review_id"] = None
            else:
                if record.get("workspace"):
                    state["retired_workspaces"].append(record["workspace"])
                history = record.get("history", []) + [{key: value for key, value in record.items() if key != "history"}]
                state["packages"][affected_id] = {"status": "pending", "attempt": 0, "history": history}
        _save(folder, state, "correction_requested", package=package_id, invalidated=sorted(affected), reason=reason)
        return {"invalidated": sorted(affected), "retained": retained, "integration": state["integration"]}


def replace_worker(repo, identity, package_id, agent_id, model, reason):
    _string(reason, "replacement reason")
    with _transaction(repo, identity) as (_, folder, state, _):
        record = state["packages"].get(package_id)
        require(record is not None and record["status"] in {"implementing", "changes_requested"}, "Only an implementation in progress can replace its worker")
        _candidate(state, record["workspace"])
        _agent(state, agent_id, "implementer", model)
        record["agent_id"] = agent_id
        _save(folder, state, "worker_replaced", package=package_id, agent=agent_id, reason=reason)
        return record


def observe_agent(repo, identity, agent_id, *, model=None, input_tokens=None, output_tokens=None):
    """Only record values actually supplied by host metadata; unknown stays unknown."""
    with _transaction(repo, identity, running=False) as (_, folder, state, _):
        require(agent_id in state["agents"], "Unknown agent")
        agent = state["agents"][agent_id]
        if model is not None:
            _string(model, "observed model")
            require(agent["observed_model"] in {None, model}, "Host model observations cannot be overwritten with a different model")
            agent["observed_model"] = model
        for key, value in (("input_tokens", input_tokens), ("output_tokens", output_tokens)):
            if value is not None:
                require(type(value) is int and value >= 0, "Token observations must be nonnegative integer totals")
                agent[key] = value
        mismatch = model is not None and model != agent["requested_model"]
        if mismatch:
            state["status"] = "blocked"
            state["reason"] = f"Host reported model {model} instead of requested {agent['requested_model']}"
        known = list(state["agents"].values())
        complete = bool(known) and all("input_tokens" in item and "output_tokens" in item for item in known)
        partial = sum(item.get("input_tokens", 0) + item.get("output_tokens", 0) for item in known)
        state["usage"] = {"tokens": partial if complete else None, "reported_agent_tokens": partial,
                          "source": "host_observations", "complete_for_registered_agents": complete,
                          "includes_coordinator": False}
        _save(folder, state, "agent_observed", agent=agent_id, model=model)
        require(not mismatch, state.get("reason", "Model mismatch"))
        return agent


def revise_plan(repo, identity, revised, planner_agent, model, reason):
    """Allow technical amendments only for idle, unfinished packages, preserving intent."""
    _string(reason, "amendment reason")
    with _transaction(repo, identity) as (root, folder, state, previous):
        require(not any(review["status"] == "open" for review in state["reviews"].values()), "Stop reviews before revising the plan")
        require(not any(p["status"] == "implementing" for p in state["packages"].values()), "Stop initial implementation before revising the plan")
        validated = validate_plan(root, revised)
        # These fields represent the user-approved product contract.
        for field in ("request", "acceptance_criteria", "decisions", "base_revision"):
            require(previous.get(field) == revised.get(field), f"Technical amendment cannot change {field}; obtain a new user-approved plan")
        old_packages = {p["id"]: p for p in previous["packages"]}
        new_packages = {p["id"]: p for p in revised["packages"]}
        require(set(old_packages) == set(new_packages), "New/removed packages require a new user-approved plan in v1")
        for package_id, old in old_packages.items():
            new = new_packages[package_id]
            for field in ("objective", "acceptance_criteria", "tdd_exception"):
                require(old.get(field) == new.get(field), f"Technical amendment cannot change {package_id}.{field}")
            if old != new:
                require(state["packages"][package_id]["status"] in {"pending", "changes_requested"}, "Reopen integrated packages before changing their technical plan")
        _agent(state, planner_agent, "planner", model)
        old_artifact = _put_artifact(folder, ".json", canonical(previous))
        state.setdefault("plan_history", []).append({"sha256": state["plan_sha256"], "artifact": old_artifact,
                                                      "reason": reason, "planner": planner_agent})
        # Write the new immutable artifact first; the single state replacement is
        # the commit point. An interruption cannot corrupt the previous plan.
        state["plan_artifact"] = _put_artifact(folder, ".json", canonical(revised))
        state["plan_sha256"] = validated["plan_sha256"]
        if state["integration"]:
            old_review = state["integration"].get("overall_review")
            if old_review:
                state["reviews"][old_review]["superseded"] = True
            state["integration"]["verification"] = None
            state["integration"]["overall_review"] = None
        _save(folder, state, "technical_plan_amended", reason=reason, planner=planner_agent)
        return {"plan_sha256": state["plan_sha256"], "history": state["plan_history"]}
