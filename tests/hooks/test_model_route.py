"""Exercise the tier routing CLI in isolated homes and plugin trees."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[2] / "plugins" / "common"
OPT_IN = "HIWAY_TIER_ROUTING"
PIN = "gpt-9.2-sol"
PAIR = {"model": PIN, "reasoning_effort": "medium", "verified_by": "spawn"}


@pytest.fixture
def route(tmp_path):
    """Run the packaged script with a temporary user home."""
    script = PLUGIN / "tools" / "model_route.py"

    def run(*args, env=None, cli=script, python=sys.executable):
        return subprocess.run(
            [python, str(cli), *map(str, args)],
            env={"HOME": str(tmp_path), "USERPROFILE": str(tmp_path), **(env or {})},
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )

    return run


def _json_file(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(contents), encoding="utf-8")
    return path


@pytest.fixture
def settings(tmp_path):
    def write(**fields):
        return _json_file(
            tmp_path / ".config" / "hiway-kit" / "tier-routing.json", fields
        )

    return write


@pytest.fixture
def packaged(tmp_path):
    plugin = tmp_path / "isolated-plugin"
    tools = plugin / "tools"
    tools.mkdir(parents=True)
    for filename in ("model_route.py", "model_resolve.py", "model_tiers.json"):
        shutil.copyfile(PLUGIN / "tools" / filename, tools / filename)
    (plugin / "agents").mkdir()
    return plugin


def _assert_omission(result, reason, *, rc=0):
    assert result.returncode == rc
    assert result.stderr == ""
    payload = json.loads(result.stdout)
    assert payload.keys() == {"omit", "reason"}
    assert payload["omit"] is True
    assert reason in payload["reason"]


def test_opt_in_off_by_default(route):
    _assert_omission(route("--agent", "implement-code"), "routing is disabled")


def test_env_opt_in_requires_a_pin(route):
    _assert_omission(
        route("--agent", "implement-code", env={OPT_IN: "codex"}), "No Codex pin"
    )


def test_env_opt_in_uses_a_pin_from_the_file(route, settings):
    settings(pins={"sol": PIN})
    result = route(
        "--agent", "implement-code", "--json", env={OPT_IN: "hermes, \t codex \t "}
    )
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout.count("\n") == 1
    assert json.loads(result.stdout) == PAIR


def test_safe_path_mode_loads_the_packaged_resolver(route, settings, tmp_path):
    if sys.version_info < (3, 11):
        pytest.skip("PYTHONSAFEPATH requires Python 3.11")
    settings(codex="pinned", pins={"sol": PIN})
    foreign = tmp_path / "foreign-imports"
    foreign.mkdir()
    (foreign / "model_resolve.py").write_text("raise RuntimeError(__file__)\n")
    result = route(
        "--agent",
        "implement-code",
        env={"PYTHONSAFEPATH": "1", "PYTHONPATH": str(foreign)},
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert json.loads(result.stdout) == PAIR


@pytest.mark.parametrize("defect", ["missing", "outside", "syntax", "load", "exports"])
def test_resolver_load_failures_have_a_fixed_omission(
    route, packaged, tmp_path, defect
):
    tools = packaged / "tools"
    resolver = tools / "model_resolve.py"
    if defect == "missing":
        resolver.unlink()
    elif defect == "outside":
        foreign = tmp_path / "foreign-resolver.py"
        resolver.rename(foreign)
        resolver.symlink_to(foreign)
    else:
        resolver.write_text(
            {
                "syntax": "private-marker(\n",
                "load": "print(__file__); raise RuntimeError(__file__)\n",
                "exports": "diagnose = None\n",
            }[defect],
            encoding="utf-8",
        )
    result = route("--check", cli=tools / "model_route.py")
    _assert_omission(result, "tier routing resolver is unavailable or invalid", rc=1)
    assert str(tmp_path) not in result.stdout + result.stderr
    assert "private-marker" not in result.stdout + result.stderr


def test_file_opt_in_and_deny(route, settings):
    settings(codex="pinned", pins={"sol": PIN}, deny=["gpt-8-sol"])
    result = route("--agent", "implement-code", "--host", "codex")
    assert result.returncode == 0
    assert json.loads(result.stdout) == PAIR

    settings(codex="pinned", pins={"sol": PIN}, deny=[PIN])
    _assert_omission(route("--agent", "implement-code"), "is excluded")


@pytest.mark.parametrize("deny", ["gpt-8-sol", [False], [PIN, {}], [1], None])
def test_invalid_deny_is_a_settings_error(route, settings, deny):
    settings(codex="pinned", pins={"sol": PIN}, deny=deny)
    _assert_omission(
        route("--agent", "implement-code"), "opt-in file is unreadable or invalid"
    )


@pytest.mark.parametrize("mode", [False, True, "latest-visible", "private-mode"])
def test_unrecognized_file_modes_do_not_grant_opt_in(route, settings, mode):
    settings(codex=mode, pins={"sol": PIN})
    _assert_omission(route("--agent", "implement-code"), "routing is disabled")


def test_agent_mode_defers_validation_even_when_a_cache_is_present(
    route, settings, tmp_path
):
    settings(codex="pinned", pins={"sol": PIN})
    _json_file(
        tmp_path / ".codex" / "models_cache.json",
        {
            "models": [
                {"slug": PIN, "supported_reasoning_levels": [{"effort": "low"}]},
                {
                    "slug": "gpt-99-sol",
                    "supported_reasoning_levels": [{"effort": "medium"}],
                },
            ],
        },
    )
    result = route("--agent", "implement-code")
    assert result.returncode == 0
    assert json.loads(result.stdout) == PAIR


@pytest.mark.parametrize(
    ("agent", "option"),
    [("review-code", "deep"), ("implement-code", "standard"), ("verify-code", "fast")],
)
def test_hermes_options_from_agent_tier(route, agent, option):
    result = route("--agent", agent, "--host", "hermes", env={OPT_IN: "hermes"})
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"option": option}


def test_hermes_file_opt_in_is_host_specific(route, settings):
    settings(hermes="named-options")
    result = route("--agent", "verify-code", "--host", "hermes")
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"option": "fast"}
    _assert_omission(route("--agent", "verify-code"), "Codex tier routing is disabled")


def test_hermes_requires_opt_in(route, settings):
    settings(codex="pinned")
    _assert_omission(
        route("--agent", "verify-code", "--host", "hermes"), "routing is disabled"
    )


def _catalog(tmp_path):
    return _json_file(
        tmp_path / "models_cache.json",
        {
            "identity": "private-identity-marker",
            "account": "private-account-marker",
            "models": [
                {
                    "slug": PIN,
                    "upgrade": {"retirement_at": "private-retirement-marker"},
                },
                {"slug": "gpt-9.10-sol", "visibility": "list"},
            ],
        },
    )


@pytest.mark.parametrize("home_source", ["argument", "environment", "default"])
def test_check_observes_cache_without_echoing_values(
    route, settings, tmp_path, home_source
):
    cache_dir = tmp_path / (
        ".codex" if home_source == "default" else "private-home-marker"
    )
    cache = _catalog(cache_dir)
    settings(pins={"sol": PIN, "astra": "gpt-9-astra"})
    snapshot = cache.read_bytes(), cache.stat().st_mtime_ns
    args = ["--codex-home", cache_dir] if home_source == "argument" else []
    env = {OPT_IN: "codex,private-env-marker"}
    if home_source in {"argument", "environment"}:
        env["CODEX_HOME"] = str(tmp_path / "ignored-home") if args else str(cache_dir)
    result = route("--check", *args, env=env)
    assert result.returncode == 0
    assert result.stderr == ""
    assert [note["kind"] for note in json.loads(result.stdout)] == [
        "pin_missing",
        "pin_retirement",
        "higher_generation",
    ]
    assert "private-" not in result.stdout
    assert str(tmp_path) not in result.stdout
    assert PIN not in result.stdout
    assert (cache.read_bytes(), cache.stat().st_mtime_ns) == snapshot


def test_check_without_pins_emits_an_empty_list(route, tmp_path):
    _catalog(tmp_path / ".codex")
    result = route("--check")
    assert result.returncode == 0
    assert json.loads(result.stdout) == []


def test_check_refuses_a_cache_symlink_outside_the_selected_home(
    route, settings, tmp_path
):
    cache = _catalog(tmp_path / "private-outside")
    home = tmp_path / "private-home"
    home.mkdir()
    (home / cache.name).symlink_to(cache)
    settings(pins={"sol": PIN})

    result = route("--check", "--codex-home", home)
    _assert_omission(result, "cache is unavailable or invalid", rc=1)
    assert str(tmp_path) not in result.stdout


def test_check_accepts_a_cache_symlink_inside_the_resolved_home(route, tmp_path):
    home = tmp_path / "home"
    cache = _catalog(home / "nested")
    (home / cache.name).symlink_to(cache)
    alias = tmp_path / "home-alias"
    alias.symlink_to(home, target_is_directory=True)

    result = route("--check", "--codex-home", alias)
    assert result.returncode == 0
    assert result.stderr == ""
    assert json.loads(result.stdout) == []


@pytest.mark.parametrize("kind", ["directory", "fifo"])
def test_check_refuses_a_nonregular_cache(route, tmp_path, kind):
    cache = tmp_path / "models_cache.json"
    if kind == "directory":
        cache.mkdir()
    else:
        if not hasattr(os, "mkfifo"):
            pytest.skip("Filesystem FIFO support is unavailable")
        os.mkfifo(cache)
    result = route("--check", "--codex-home", tmp_path)
    _assert_omission(result, "cache is unavailable or invalid", rc=1)


@pytest.mark.parametrize("corrupt_cache", [None, "{private-marker", "[]", "{}"])
def test_unusable_cache_has_a_fixed_reason(route, tmp_path, corrupt_cache):
    if corrupt_cache is not None:
        cache = tmp_path / "models_cache.json"
        cache.write_text(corrupt_cache, encoding="utf-8")
    result = route("--check", "--codex-home", tmp_path)
    _assert_omission(result, "cache is unavailable or invalid", rc=1)
    assert str(tmp_path) not in result.stdout
    assert "private-marker" not in result.stdout


@pytest.mark.parametrize("which", ["traversal", "absolute", "symlink"])
def test_agent_path_escapes_are_rejected(route, packaged, tmp_path, which):
    external = tmp_path / "private-agent.md"
    external.write_text("---\nmodel: opus\neffort: high\n---\n", encoding="utf-8")
    (packaged / "agents" / "linked-agent.md").symlink_to(external)
    name = {
        "traversal": "../../private-agent",
        "absolute": str(external.with_suffix("")),
        "symlink": "linked-agent",
    }[which]
    result = route("--agent", name, cli=packaged / "tools" / "model_route.py")
    _assert_omission(result, "packaged agent name or metadata", rc=1)
    assert str(tmp_path) not in result.stdout
    assert name not in result.stdout


def test_agent_frontmatter_reads_only_top_level_fields(route, packaged, settings):
    agent = packaged / "agents" / "valid-agent.md"
    agent.write_text(
        "---\ndescription: |\n  model: opus\nmodel: 'sonnet' # sample\n"
        'effort: "medium"\n---\nmodel: haiku\n',
        encoding="utf-8",
    )
    settings(codex="pinned", pins={"sol": PIN})
    result = route("--agent", agent.stem, cli=packaged / "tools" / "model_route.py")
    assert result.returncode == 0
    assert json.loads(result.stdout) == PAIR


def test_check_leaves_plugin_tree_untouched(route, tmp_path, packaged):
    cache = _catalog(tmp_path / ".codex")
    cache_dir_contents = sorted(cache.parent.iterdir())
    plugin_contents = sorted(packaged.rglob("*"))
    result = route("--check", cli=packaged / "tools" / "model_route.py")
    assert result.returncode == 0
    assert result.stderr == ""
    assert sorted(cache.parent.iterdir()) == cache_dir_contents
    assert sorted(packaged.rglob("*")) == plugin_contents
    assert not (tmp_path / ".config").exists()


def test_bad_arguments_do_not_echo_values(route):
    result = route("--agent", "verify-code", "--host", "private-host-marker")
    assert result.returncode == 2
    assert "private-host-marker" not in result.stdout + result.stderr
    assert "Invalid arguments." in result.stderr


def test_invalid_settings_do_not_echo_contents_or_path(route, settings, tmp_path):
    config = settings(codex="pinned", pins="private-settings-marker")
    result = route("--agent", "verify-code", env={OPT_IN: "codex,private-env-marker"})
    _assert_omission(result, "opt-in file is unreadable or invalid")
    assert "private-" not in result.stdout
    assert str(tmp_path) not in result.stdout
    assert (
        json.loads(config.read_text(encoding="utf-8"))["pins"]
        == "private-settings-marker"
    )


@pytest.mark.parametrize(
    "override",
    [
        None,
        {"families": ["sol", False]},
        {"tiers": []},
        {"tiers": {"sonnet": {"codex_family": "sol"}}},
        {"effort": {"codex": [False]}},
        {"slug_pattern": "private-marker("},
        {"slug_pattern": "private-marker"},
        {"slug_pattern": "(a{4294967296})(b)"},
        {"_optin": {"file": []}},
        {"_optin": {"file": "~/.config/hiway-kit/tier-routing.json", "environment": 1}},
    ],
)
def test_invalid_policy_has_a_fixed_reason(route, packaged, tmp_path, override):
    policy_path = packaged / "tools" / "model_tiers.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    _json_file(policy_path, {} if override is None else {**policy, **override})
    result = route("--check", cli=packaged / "tools" / "model_route.py")
    _assert_omission(result, "tier routing policy is unavailable or invalid", rc=1)
    assert str(tmp_path) not in result.stdout + result.stderr
    assert "private-marker" not in result.stdout + result.stderr


@pytest.mark.parametrize(
    ("pattern", "slug"),
    [
        (r"^gpt-(?:(\d+(?:\.\d+)*)-)?(astra|sol|luna)$", "gpt-astra"),
        (r"^gpt-(.*)-(astra|sol|luna)$", "gpt-6..1-astra"),
        (r"^gpt-(\d+)-([a-z]+)$", "gpt-6-terra"),
    ],
)
@pytest.mark.parametrize("args", [("--agent", "review-code"), ("--check",)])
def test_invalid_slug_captures_have_fixed_omissions(
    route, packaged, settings, tmp_path, args, pattern, slug
):
    policy_path = packaged / "tools" / "model_tiers.json"
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    policy["slug_pattern"] = pattern
    _json_file(policy_path, policy)
    cli = packaged / "tools" / "model_route.py"
    shutil.copyfile(
        PLUGIN / "agents" / "review-code.md", packaged / "agents" / "review-code.md"
    )
    settings(codex="pinned", pins={"astra": slug})
    _json_file(
        tmp_path / ".codex" / "models_cache.json",
        {"models": [{"slug": slug, "visibility": "list"}]},
    )

    result = route(*args, cli=cli)
    _assert_omission(result, "tier routing policy is unavailable or invalid", rc=1)
    assert str(tmp_path) not in result.stdout + result.stderr


@pytest.mark.parametrize("pin", ["gpt-9-astra", "gpt-9-sol-preview"])
def test_pin_mismatches_keep_the_pin_specific_omission(route, settings, pin):
    settings(codex="pinned", pins={"sol": pin})
    result = route("--agent", "implement-code")
    _assert_omission(result, "pin does not match the policy syntax and family")


def test_cli_loads_and_routes_on_python_39(route, settings):
    python = shutil.which("python3.9")
    if python is None:
        pytest.skip("Python 3.9 executable is unavailable")
    settings(codex="pinned", pins={"sol": PIN})
    result = route("--agent", "implement-code", python=python)
    assert result.returncode == 0
    assert result.stderr == ""
    assert json.loads(result.stdout) == PAIR
