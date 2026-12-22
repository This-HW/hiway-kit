"""Read the tier routing policy, agent metadata, opt-in, and diagnostic cache."""

from __future__ import annotations

import argparse
import json
import os
import re
from collections.abc import Callable
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path

TOOLS_DIR = Path(__file__).resolve().parent
_AGENT_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_AGENT_FIELD_KEY = re.compile(r"^(model|effort)[ \t]*:")
_AGENT_FIELD = re.compile(
    r"""^[ \t]*(?:"([a-z]+)"|'([a-z]+)'|([a-z]+))(?:[ \t]+#.*)?[ \t]*$"""
)
_FILE_MODES = {"codex": "pinned", "hermes": "named-options"}
_INVALID_POLICY_REASON = "The tier routing policy is unavailable or invalid."


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.exit(2, "Invalid arguments. Use --help for usage.\n")


def _emit(result: dict | list, *, rc: int = 0) -> int:
    print(json.dumps(result))
    return rc


def _omit(reason: str, *, rc: int = 0) -> int:
    return _emit({"omit": True, "reason": reason}, rc=rc)


def _load_resolver() -> tuple[type[Exception], Callable, Callable]:
    path = (TOOLS_DIR / "model_resolve.py").resolve(strict=True)
    path.relative_to(TOOLS_DIR)
    if not path.is_file():
        raise ValueError
    # Execute the verified file directly, independent of sys.path and bytecode caches.
    # Keep import-time diagnostics out of the CLI's JSON and error streams.
    output = StringIO()
    with redirect_stdout(output), redirect_stderr(output):
        namespace = run_path(str(path))
    invalid_capture = namespace["InvalidSlugCapture"]
    diagnose = namespace["diagnose"]
    resolve_pair = namespace["resolve_pair"]
    if not (
        isinstance(invalid_capture, type)
        and issubclass(invalid_capture, Exception)
        and callable(diagnose)
        and callable(resolve_pair)
    ):
        raise ValueError
    return invalid_capture, diagnose, resolve_pair


def _agent_fields(name: str) -> tuple[str, str]:
    if not _AGENT_NAME.fullmatch(name):
        raise ValueError
    agent_dir = TOOLS_DIR.parent / "agents"
    path = (agent_dir / f"{name}.md").resolve()
    path.relative_to(agent_dir)

    with path.open(encoding="utf-8") as stream:
        if stream.readline().rstrip("\r\n") != "---":
            raise ValueError
        fields = {}
        for raw_line in stream:
            line = raw_line.rstrip("\r\n")
            if line == "---":
                return fields["model"], fields["effort"]
            key = _AGENT_FIELD_KEY.match(line)
            if key is not None:
                match = _AGENT_FIELD.fullmatch(line[key.end() :])
                if match is None or key[1] in fields:
                    raise ValueError
                fields[key[1]] = next(value for value in match.groups() if value)
    raise ValueError


def _read_object(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError
    return value


def _is_string_list(value: object) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _read_policy(path: Path) -> dict:
    policy = _read_object(path)
    families = policy.get("families")
    pattern = policy.get("slug_pattern")
    tiers = policy.get("tiers")
    effort = policy.get("effort")
    opt_in = policy.get("_optin")
    if (
        not _is_string_list(families)
        or not families
        or not isinstance(pattern, str)
        or re.compile(pattern, re.ASCII).groups != 2
        or not isinstance(tiers, dict)
        or not tiers
        or not isinstance(effort, dict)
        or not _is_string_list(effort.get("codex"))
        or not effort["codex"]
        or not isinstance(opt_in, dict)
        or opt_in.get("file") != "~/.config/hiway-kit/tier-routing.json"
        or opt_in.get("environment") != "HIWAY_TIER_ROUTING"
    ):
        raise ValueError
    if any(
        not isinstance(tier, dict)
        or tier.get("codex_family") not in families
        or tier.get("hermes_option") not in ("deep", "standard", "fast")
        for tier in tiers.values()
    ):
        raise ValueError
    return policy


def _opt_in(path: Path) -> dict:
    try:
        settings = _read_object(path)
    except FileNotFoundError:
        return {}
    if not isinstance(settings.get("pins", {}), dict) or not _is_string_list(
        settings.get("deny", [])
    ):
        raise ValueError
    return settings


def _enabled(host: str, settings: dict, env_opt_in: str) -> bool:
    return settings.get(host) == _FILE_MODES[host] or any(
        entry.strip() == host for entry in env_opt_in.split(",")
    )


def _check(
    policy: dict, pins: dict, codex_home: Path | None, diagnose: Callable
) -> int:
    try:
        if codex_home is None:
            env_home = os.environ.get("CODEX_HOME")
            codex_home = Path(env_home) if env_home else Path.home() / ".codex"
        home = codex_home.expanduser().resolve(strict=True)
        cache = (home / "models_cache.json").resolve(strict=True)
        cache.relative_to(home)
        if not cache.is_file():
            raise ValueError
        catalog = _read_object(cache)
        if not isinstance(catalog.get("models"), list):
            raise ValueError
    except (OSError, ValueError, RuntimeError):
        return _omit("The Codex catalog cache is unavailable or invalid.", rc=1)
    return _emit(diagnose(policy, pins=pins, catalog=catalog))


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(prog="model_route.py", description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--agent", help="Resolve a packaged agent's routing arguments.")
    mode.add_argument(
        "--check",
        action="store_true",
        help="Report observations from the local Codex cache.",
    )
    parser.add_argument(
        "--host", choices=_FILE_MODES, help="Routing host (default: codex)."
    )
    parser.add_argument(
        "--codex-home", type=Path, help="Codex cache directory for --check."
    )
    parser.add_argument(
        "--json", action="store_true", help="Emit JSON (already the default)."
    )
    args = parser.parse_args(argv)
    if (args.check and args.host is not None) or (
        not args.check and args.codex_home is not None
    ):
        parser.error("Incompatible arguments.")

    try:
        invalid_capture, diagnose, resolve_pair = _load_resolver()
    except (Exception, SystemExit):
        return _omit("The tier routing resolver is unavailable or invalid.", rc=1)

    if not args.check:
        try:
            tier, effort = _agent_fields(args.agent)
        except (OSError, ValueError, RuntimeError, KeyError):
            return _omit(
                "The packaged agent name or metadata is invalid or unavailable.", rc=1
            )

    try:
        policy = _read_policy(TOOLS_DIR / "model_tiers.json")
    except (OSError, ValueError, RuntimeError, OverflowError, re.error):
        return _omit(_INVALID_POLICY_REASON, rc=1)
    opt_in = policy["_optin"]
    try:
        settings = _opt_in(Path(opt_in["file"]).expanduser())
    except (OSError, ValueError, RuntimeError):
        return _omit(
            "The tier routing opt-in file is unreadable or invalid.", rc=int(args.check)
        )

    pins = settings.get("pins", {})
    try:
        if args.check:
            return _check(policy, pins, args.codex_home, diagnose)

        host = args.host or "codex"
        enabled = _enabled(host, settings, os.environ.get(opt_in["environment"], ""))
        if host == "hermes":
            if not enabled:
                return _omit("Hermes tier routing is disabled.")
            if tier not in policy["tiers"]:
                return _omit("The agent tier is outside the tier policy.")
            return _emit({"option": policy["tiers"][tier]["hermes_option"]})
        return _emit(
            resolve_pair(
                policy,
                tier=tier,
                effort=effort,
                pins=pins,
                deny=settings.get("deny", ()),
                opt_in_codex=enabled,
            )
        )
    except invalid_capture:
        return _omit(_INVALID_POLICY_REASON, rc=1)


if __name__ == "__main__":
    raise SystemExit(main())
