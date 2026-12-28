"""context_inventory.py CLI contracts — synthetic project trees, real subprocess.

These prove the tool's inventory, containment and redaction. They are not
evidence that any harness actually loads the files the way the reference
table says — that table is checked against host documentation, not here.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[2] / "plugins/common/tools/context_inventory.py"


def run(tmp_path, *args):
    home = tmp_path / "isolated-home"
    home.mkdir(exist_ok=True)
    env = {**os.environ, "HOME": str(home), "PYTHONPATH": "", "PYTHONNOUSERSITE": "1"}
    p = subprocess.run(
        [sys.executable, "-B", str(TOOL), *map(str, args)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=15,
    )
    assert not p.stderr, p.stderr
    return p.returncode, p.stdout


def kinds(doc):
    return {(f["kind"], f["harness"], f["path"]) for f in doc["findings"]}


def test_inventory_flags_dropped_shadowed_and_ignored_files(tmp_path):
    root = tmp_path / "proj"
    (root / ".cursor/rules").mkdir(parents=True)
    (root / ".claude/skills/bad").mkdir(parents=True)
    (root / "CLAUDE.md").write_text("# project\n")
    (root / "AGENTS.md").write_text("same text\n")
    (root / "GEMINI.md").write_text("same text\n")
    (root / ".cursor/rules/plain.md").write_text("ignored by cursor\n")
    (root / ".cursor/rules/bare.mdc").write_text("no frontmatter\n")
    (root / ".claude/skills/bad/SKILL.md").write_text("no frontmatter at all\n")
    (root / ".hermes.md").write_text("x" * 20001)
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    doc = json.loads(out)
    found = kinds(doc)
    assert ("shadowed", "claude-code", "AGENTS.md") in found
    assert ("silently_ignored", "cursor", ".cursor/rules/plain.md") in found
    assert ("missing_frontmatter", "cursor", ".cursor/rules/bare.mdc") in found
    assert (
        "missing_frontmatter",
        "claude-code",
        ".claude/skills/bad/SKILL.md",
    ) in found
    assert ("duplicate_content", "*", "AGENTS.md, GEMINI.md") in found
    assert ("shadowed", "hermes", "AGENTS.md") in found
    assert ("may_truncate", "hermes", ".hermes.md") in found
    assert doc["root"] == "." and str(tmp_path) not in out


def test_codex_chain_sums_to_cwd_and_antigravity_file_limit(tmp_path):
    root = tmp_path / "proj"
    (root / "pkg").mkdir(parents=True)
    (root / "AGENTS.md").write_text("a" * 20000)
    (root / "pkg/AGENTS.override.md").write_text("b" * 13000)
    (root / "pkg/AGENTS.md").write_text("c" * 25000)
    rc, out = run(tmp_path, "--root", root, "--cwd", root / "pkg")
    assert rc == 0
    found = kinds(json.loads(out))
    assert (
        "truncated_over_limit",
        "codex",
        "AGENTS.md + pkg/AGENTS.override.md",
    ) in found
    assert ("shadowed", "codex", "pkg/AGENTS.md") in found
    assert ("truncated_over_limit", "antigravity", "pkg/AGENTS.md") in found


def test_outside_symlink_and_setting_values_are_never_printed(tmp_path):
    root = tmp_path / "proj"
    (root / ".claude").mkdir(parents=True)
    outside = tmp_path / "outside.md"
    outside.write_text("OUTSIDE-MARKER\n")
    (root / "CLAUDE.md").symlink_to(outside)
    (root / ".env").write_text("API_TOKEN=ENV-VALUE-MARKER\n")
    (root / ".mcp.json").write_text(
        json.dumps(
            {"mcpServers": {"search": {"env": {"SEARCH_KEY": "MCP-VALUE-MARKER"}}}}
        )
    )
    (root / ".claude/settings.json").write_text(
        json.dumps(
            {"env": {"SOME_KEY": "SETTINGS-VALUE-MARKER"}, "hooks": {"Stop": []}}
        )
    )
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    for marker in (
        "OUTSIDE-MARKER",
        "ENV-VALUE-MARKER",
        "MCP-VALUE-MARKER",
        "SETTINGS-VALUE-MARKER",
        ".env",
    ):
        assert marker not in out
    doc = json.loads(out)
    assert ("outside_root", "*", "CLAUDE.md") in kinds(doc)
    settings = {s["path"]: s for s in doc["settings"]}
    assert settings[".mcp.json"]["mcp_servers"] == ["search"]
    assert settings[".claude/settings.json"]["env_keys"] == ["SOME_KEY"]
    assert settings[".claude/settings.json"]["hook_events"] == ["Stop"]


def test_cwd_outside_root_is_refused(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    rc, out = run(tmp_path, "--root", root, "--cwd", tmp_path)
    assert rc == 2
    assert json.loads(out) == {"error": "cwd_outside_root"}


def test_project_without_context_files_is_empty_not_error(tmp_path):
    root = tmp_path / "proj"
    (root / "src").mkdir(parents=True)
    (root / "src/main.py").write_text("print('x')\n")
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    doc = json.loads(out)
    assert doc["files"] == [] and doc["findings"] == [] and doc["settings"] == []
    assert doc["not_inspected"]


def _load_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("context_inventory_t", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_antigravity_rules_without_valid_trigger_are_flagged(tmp_path):
    root = tmp_path / "proj"
    rules = root / ".agents/rules"
    (rules / "nested").mkdir(parents=True)
    (rules / "none.md").write_text("# no frontmatter\n")
    (rules / "camel.md").write_text("---\ntrigger: alwaysOn\n---\nx\n")
    (rules / "nodesc.md").write_text("---\ntrigger: model_decision\n---\nx\n")
    (rules / "ok.md").write_text("---\ntrigger: always_on\n---\nx\n")
    (rules / "nested/deep.md").write_text("---\ntrigger: always_on\n---\nx\n")
    plugin = root / "plugins/p"
    (plugin / "rules").mkdir(parents=True)
    (plugin / "plugin.json").write_text("{}")
    (plugin / "rules/tiered.md").write_text("---\ntier: core\n---\nx\n")
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    found = kinds(json.loads(out))
    for name in ("none", "camel", "nodesc"):
        assert ("silently_discarded", "antigravity", f".agents/rules/{name}.md") in found
    assert not any(p == ".agents/rules/ok.md" for _, _, p in found)
    assert ("silently_ignored", "antigravity", ".agents/rules/nested/deep.md") in found
    assert ("silently_discarded", "antigravity", "plugins/p/rules/tiered.md") in found


def test_claude_imports_are_measured_inside_root_only(tmp_path):
    root = tmp_path / "proj"
    (root / "docs").mkdir(parents=True)
    (root / "docs/rule.md").write_text("r" * 1000)
    (root / "docs/fenced.md").write_text("f" * 5000)
    (tmp_path / "outside.md").write_text("OUTSIDE-IMPORT-MARKER")
    (root / "CLAUDE.md").write_text(
        "intro\n@docs/rule.md\n```\n@docs/fenced.md\n```\n`@docs/fenced.md`\n@../outside.md\n")
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0 and "OUTSIDE-IMPORT-MARKER" not in out
    entry = next(f for f in json.loads(out)["files"] if f["path"] == "CLAUDE.md")
    assert entry["imports"] == [{"path": "docs/rule.md", "bytes": 1000}]
    assert entry["imports_unmeasured"] == 1 and entry["imports_bytes"] == 1000


def test_symlink_to_sensitive_file_and_symlinked_dirs_are_not_read(tmp_path):
    root = tmp_path / "proj"
    root.mkdir()
    (root / ".env").write_text("TOKEN=SENSITIVE-MARKER\n")
    (root / "CLAUDE.md").symlink_to(root / ".env")
    outside = tmp_path / "outdir"
    outside.mkdir()
    (outside / "AGENTS.md").write_text("OUTDIR-MARKER\n")
    (root / "linked").symlink_to(outside, target_is_directory=True)
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    assert "SENSITIVE-MARKER" not in out and "OUTDIR-MARKER" not in out and "linked/" not in out
    assert ("sensitive_target", "*", "CLAUDE.md") in kinds(json.loads(out))


def test_intermediate_directory_swapped_to_symlink_is_refused(tmp_path):
    """TOCTOU: a path listed as inside, then its parent swapped for a symlink, is not followed."""
    mod = _load_module()
    root = (tmp_path / "proj").resolve()
    (root / "sub").mkdir(parents=True)
    (root / "sub/CLAUDE.md").write_text("inside\n")
    outside = tmp_path / "evil"
    outside.mkdir()
    (outside / "CLAUDE.md").write_text("SWAPPED-MARKER\n")
    (root / "sub/CLAUDE.md").unlink()
    (root / "sub").rmdir()
    (root / "sub").symlink_to(outside, target_is_directory=True)
    fd = os.open(str(root), os.O_RDONLY)
    try:
        for rel in ("sub/CLAUDE.md", "../evil/CLAUDE.md"):
            try:
                mod._open_contained(fd, tuple(rel.split("/")), 1024)
            except mod.Refused as why:
                assert why.args[0] in ("symlink_refused", "outside_root")
            else:
                raise AssertionError(f"read through {rel}")
    finally:
        os.close(fd)


def test_fifo_and_malformed_settings_do_not_hang_or_crash(tmp_path):
    root = tmp_path / "proj"
    (root / ".claude").mkdir(parents=True)
    os.mkfifo(root / "AGENTS.md")
    (root / ".mcp.json").write_text("[" * 100000 + "]" * 100000)
    (root / ".claude/settings.json").write_text("not json")
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0
    doc = json.loads(out)
    assert ("not_regular_file", "*", "AGENTS.md") in kinds(doc)
    assert all(s.get("parse_error") for s in doc["settings"]) and len(doc["settings"]) == 2


def test_tool_source_parses_as_python39():
    import ast

    ast.parse(TOOL.read_text(encoding="utf-8"), feature_version=(3, 9))


# ── release-511 T2: 설치한 사람의 프로젝트에서 틀리거나 말없이 빠지던 것 ─────────────


def _write(root, files):
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _found(report, kind):
    return [(f["harness"], f["path"]) for f in report["findings"] if f["kind"] == kind]


def _report(root, *args):
    done = subprocess.run([sys.executable, "-B", str(TOOL), "--root", str(root), *args],
                          capture_output=True, text=True, encoding="utf-8", check=False)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_rules_folder_registered_in_manifest_is_not_called_ignored(tmp_path):
    rule = "---\ntrigger: always_on\n---\nx\n"
    _write(tmp_path, {".agents/rules/sub/a.md": rule})
    assert _found(_report(tmp_path), "silently_ignored") == [("antigravity", ".agents/rules/sub/a.md")]
    _write(tmp_path, {".agents/rules.json": "{}"})
    assert _found(_report(tmp_path), "silently_ignored") == []


def test_dot_claude_instruction_file_is_reported_once(tmp_path):
    _write(tmp_path, {".claude/CLAUDE.md": "x\n" * 250})
    assert _found(_report(tmp_path), "over_advisory") == [("claude-code", ".claude/CLAUDE.md")]


def test_agents_file_is_shadowed_by_an_ancestor_claude_file(tmp_path):
    _write(tmp_path, {"CLAUDE.md": "a\n", "pkg/AGENTS.md": "b\n", "pkg/deep/x/AGENTS.md": "c\n"})
    assert ("claude-code", "pkg/AGENTS.md") in _found(_report(tmp_path), "shadowed")
    assert ("claude-code", "pkg/deep/x/AGENTS.md") in _found(_report(tmp_path), "shadowed")
    (tmp_path / "CLAUDE.md").unlink()
    assert _found(_report(tmp_path), "shadowed") == []


def test_linked_worktrees_are_counted_not_inventoried(tmp_path):
    """서브에이전트 격리는 `.claude/worktrees/` 에 체크아웃을 만든다 — 그 사본은 중복 결함이 아니다.
    루트 자신이 워크트리인 것과 서브모듈(`.git/modules/`)은 그대로 본다."""
    _write(tmp_path, {
        ".git": "gitdir: /repo/.git/worktrees/me\n",
        "CLAUDE.md": "a\n",
        ".claude/worktrees/w1/.git": "gitdir: /repo/.git/worktrees/w1\n",
        ".claude/worktrees/w1/CLAUDE.md": "a\n",
        "vendor/sub/.git": "gitdir: ../../.git/modules/sub\n",
        "vendor/sub/CLAUDE.md": "b\n",
    })
    report = _report(tmp_path)
    assert [f["path"] for f in report["files"]] == ["CLAUDE.md", "vendor/sub/CLAUDE.md"]
    assert _found(report, "duplicate_content") == []
    assert report["scan"]["linked_worktrees"] == 1


def test_scan_says_what_it_did_not_look_at(tmp_path):
    _write(tmp_path, {
        "a/b/c/d/e/f/g/h/i/CLAUDE.md": "deep\n",
        ".claude/agents/secret-scanner.md": "---\nname: x\n---\n",
        "notes/secret-plan.md": "카탈로그 밖 — 세지 않는다\n",
    })
    report = _report(tmp_path)
    assert report["files"] == []
    assert report["scan"]["dirs_beyond_depth"] == 1
    assert report["scan"]["sensitive_names_skipped"] == 1
    assert report["scan"]["unreadable_dirs"] == 0
    assert "secret-scanner" not in json.dumps(report)
    assert "node_modules" in report["scan"]["skipped_dir_names"]


@pytest.mark.skipif(os.name != "posix" or os.geteuid() == 0, reason="permission bits do not bind")
def test_unreadable_directory_is_counted(tmp_path):
    _write(tmp_path, {"CLAUDE.md": "a\n", "locked/CLAUDE.md": "b\n"})
    (tmp_path / "locked").chmod(0)
    try:
        assert _report(tmp_path)["scan"]["unreadable_dirs"] == 1
    finally:
        (tmp_path / "locked").chmod(0o755)


def test_missing_markdown_import_is_reported_but_handles_are_not(tmp_path):
    _write(tmp_path, {
        "CLAUDE.md": "See @docs/a.md and @docs/gone.md first. Ask @someone about @types/node\n", "docs/a.md": "x\n",
    })
    report = _report(tmp_path)
    entry = next(f for f in report["files"] if f["path"] == "CLAUDE.md")
    assert entry["imports"] == [{"path": "docs/a.md", "bytes": 2}]
    assert entry["imports_unmeasured"] == 0
    missing = [f for f in report["findings"] if f["kind"] == "import_target_missing"]
    assert [f["path"] for f in missing] == ["CLAUDE.md"] and "docs/gone.md" in missing[0]["detail"]


def test_output_is_utf8_json_whatever_the_console_encoding(tmp_path):
    _write(tmp_path, {"CLAUDE.md": "a\n"})
    done = subprocess.run([sys.executable, "-B", str(TOOL), "--root", str(tmp_path)], capture_output=True,
                          env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}, check=False)
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout.decode("utf-8"))["files"][0]["path"] == "CLAUDE.md"


def test_platform_without_dir_fd_gets_a_reason_not_a_traceback(tmp_path, monkeypatch, capsys):
    mod = _load_module()
    monkeypatch.setattr(mod.os, "supports_dir_fd", frozenset())
    assert mod.main(["--root", str(tmp_path)]) == 2
    assert json.loads(capsys.readouterr().out) == {"error": "unsupported_platform"}


# ── 2026-12-22 공식 문서 재열람에서 표·도구와 달랐던 것 ─────────────────────────────


def _harnesses(report, path):
    return [x["harness"] for f in report["files"] if f["path"] == path for x in f["loads"]]


def test_agents_file_a_claude_file_brings_in_is_not_called_unread(tmp_path):
    """`@AGENTS.md` import 와 심링크는 공식 문서가 권하는 구성이다 — «읽지 않는다» 는 거짓이다."""
    imported, linked, reverse = tmp_path / "i", tmp_path / "l", tmp_path / "r"
    _write(imported, {"CLAUDE.md": "@AGENTS.md\n\nextra\n", "AGENTS.md": "a\n", "pkg/AGENTS.md": "b\n"})
    assert ("claude-code", "AGENTS.md") not in _found(_report(imported), "shadowed")
    assert ("claude-code", "pkg/AGENTS.md") in _found(_report(imported), "shadowed")
    _write(linked, {"AGENTS.md": "a\n"})
    (linked / "CLAUDE.md").symlink_to("AGENTS.md")
    _write(reverse, {"CLAUDE.md": "a\n"})
    (reverse / "AGENTS.md").symlink_to("CLAUDE.md")
    for root in (linked, reverse):
        report = _report(root)
        assert ("claude-code", "AGENTS.md") not in _found(report, "shadowed")
        assert _found(report, "duplicate_content") == []


def test_two_real_files_with_the_same_text_are_still_duplicates(tmp_path):
    _write(tmp_path, {"AGENTS.md": "a\n", "GEMINI.md": "a\n"})
    (tmp_path / "CLAUDE.md").symlink_to("AGENTS.md")
    assert _found(_report(tmp_path), "duplicate_content") == [("*", "AGENTS.md, CLAUDE.md, GEMINI.md")]


def test_claude_files_loaded_on_demand_are_checked_against_the_smaller_limit(tmp_path):
    big = "x" * 40001
    scoped = '---\npaths: ["src/**"]\n---\n'
    _write(tmp_path, {
        "CLAUDE.md": big, ".claude/rules/always.md": big, ".claude/rules/scoped.md": scoped + big,
        "pkg/CLAUDE.md": big, "pkg/.claude/rules/r.md": big, "pkg/small/CLAUDE.md": "x" * 40000,
    })
    report = _report(tmp_path)
    assert "claude-code" in _harnesses(report, "pkg/.claude/rules/r.md")

    def late(doc):
        return sorted(p for h, p in _found(doc, "may_truncate") if h == "claude-code")

    assert late(report) == [".claude/rules/scoped.md", "pkg/.claude/rules/r.md", "pkg/CLAUDE.md"]
    assert late(_report(tmp_path, "--cwd", str(tmp_path / "pkg"))) == [".claude/rules/scoped.md"]


def test_files_under_dot_agents_are_not_listed_for_claude_code(tmp_path):
    _write(tmp_path, {".agents/AGENTS.md": "a\n"})
    assert "claude-code" not in _harnesses(_report(tmp_path), ".agents/AGENTS.md")
    assert "antigravity" in _harnesses(_report(tmp_path), ".agents/AGENTS.md")


def test_hermes_alternate_name_and_subdirectory_files_are_inventoried(tmp_path):
    _write(tmp_path, {"HERMES.md": "h\n", "AGENTS.md": "a\n", "pkg/AGENTS.md": "b" * 32001, "pkg/CLAUDE.md": "c" * 32001})
    report = _report(tmp_path)
    assert _harnesses(report, "HERMES.md") == ["hermes"]
    assert ("hermes", "AGENTS.md") in _found(report, "shadowed")
    assert "hermes" in _harnesses(report, "pkg/AGENTS.md")
    assert [p for h, p in _found(report, "may_truncate") if h == "hermes"] == ["pkg/AGENTS.md"]


def test_plain_md_in_cursor_rules_names_both_surfaces(tmp_path):
    """Agents Window 는 무시하고 Terminal UI 는 매 세션 싣는다 — 한쪽만 말하면 틀린 조언이 된다."""
    _write(tmp_path, {".cursor/rules/x.md": "a\n"})
    detail = next(f["detail"] for f in _report(tmp_path)["findings"] if f["kind"] == "silently_ignored")
    assert "Agents Window" in detail and "Terminal UI" in detail


# ── 5.11.0 독립 검토(R1)에서 재현된 것 ────────────────────────────────────────────


def test_excluded_places_are_not_opened_through_an_import(tmp_path):
    _write(tmp_path, {
        "CLAUDE.md": "@vault/x.md\n@notes/memories/y.md\n@.envrc\n@.env.local\n@docs/ok.md\n",
        "vault/x.md": "v\n", "notes/memories/y.md": "m\n", ".envrc": "K=1\n", ".env.local": "K=1\n", "docs/ok.md": "k\n",
        ".aws/CLAUDE.md": "a\n",
    })
    report = _report(tmp_path)
    assert [f["path"] for f in report["files"]] == ["CLAUDE.md"]
    assert report["files"][0]["imports"] == [{"path": "docs/ok.md", "bytes": 2}]
    assert report["files"][0]["imports_unmeasured"] == 4
    text = json.dumps(report["files"]) + json.dumps(report["findings"])
    assert not any(name in text for name in ("vault", "memories", ".envrc", ".env.local"))


def test_an_invalid_trigger_is_classified_not_quoted(tmp_path):
    _write(tmp_path, {
        ".agents/rules/bad.md": "---\ntrigger: MARKER-VALUE\n---\nx\n",
        ".agents/rules/none.md": "---\ndescription: d\n---\nx\n",
    })
    report = _report(tmp_path)
    assert len(_found(report, "silently_discarded")) == 2
    assert "MARKER-VALUE" not in json.dumps(report)


def test_symlink_loops_are_refused_without_a_traceback(tmp_path):
    root = tmp_path / "proj"
    _write(root, {"AGENTS.md": "a\n"})
    (root / "CLAUDE.md").symlink_to("CLAUDE.md")
    (root / "GEMINI.md").symlink_to("other.md")
    (root / "other.md").symlink_to("GEMINI.md")
    rc, out = run(tmp_path, "--root", root)
    assert rc == 0 and str(tmp_path) not in out
    assert {("symlink_refused", "*", "CLAUDE.md"), ("symlink_refused", "*", "GEMINI.md")} <= kinds(json.loads(out))
    loop = tmp_path / "loop"
    loop.symlink_to(loop)
    for args, error in (((loop,), "root_not_directory"), ((root, "--cwd", loop), "cwd_outside_root")):
        rc, out = run(tmp_path, "--root", *args)
        assert (rc, json.loads(out)) == (2, {"error": error})


def test_unexpected_failure_is_a_typed_error_without_paths(tmp_path, monkeypatch, capsys):
    mod = _load_module()

    def boom(*_args):
        raise OSError(5, "io", str(tmp_path / "x"))

    monkeypatch.setattr(mod, "inventory", boom)
    assert mod.main(["--root", str(tmp_path)]) == 2
    assert json.loads(capsys.readouterr().out) == {"error": "internal_error", "type": "OSError"}


def test_git_marker_is_read_without_following_links(tmp_path):
    root = tmp_path / "proj"
    _write(root, {"CLAUDE.md": "a\n", "sub/CLAUDE.md": "b\n"})
    _write(tmp_path, {"marker": "gitdir: /repo/.git/worktrees/w\n"})
    (root / "sub/.git").symlink_to(tmp_path / "marker")
    report = _report(root)
    assert report["scan"]["linked_worktrees"] == 0
    assert [f["path"] for f in report["files"]] == ["CLAUDE.md", "sub/CLAUDE.md"]


def test_an_empty_override_does_not_hide_the_codex_file(tmp_path):
    _write(tmp_path, {"AGENTS.md": "a\n", "AGENTS.override.md": ""})
    assert ("codex", "AGENTS.md") not in _found(_report(tmp_path), "shadowed")
    _write(tmp_path, {"AGENTS.override.md": "o\n"})
    assert ("codex", "AGENTS.md") in _found(_report(tmp_path), "shadowed")


def test_scan_root_that_is_itself_a_plugin_has_its_rules_checked(tmp_path):
    _write(tmp_path, {"plugin.json": "{}", "rules/probe.md": "no frontmatter\n"})
    assert _found(_report(tmp_path), "silently_discarded") == [("antigravity", "rules/probe.md")]


def test_which_claude_files_hide_an_agents_file_depends_on_where_you_start(tmp_path):
    """공식 문서: 작업 디렉토리와 그 상위, 또는 그 AGENTS.md 자신의 디렉토리에 있는 CLAUDE.md 만 가린다."""
    _write(tmp_path, {"AGENTS.md": "a\n", "pkg/CLAUDE.md": "c\n", "pkg/AGENTS.md": "p\n", "pkg/deep/AGENTS.md": "d\n"})

    def hidden(*args):
        return sorted(p for h, p in _found(_report(tmp_path, *args), "shadowed") if h == "claude-code")

    assert hidden() == ["pkg/AGENTS.md"]
    assert hidden("--cwd", str(tmp_path / "pkg")) == ["AGENTS.md", "pkg/AGENTS.md", "pkg/deep/AGENTS.md"]


def test_nested_plain_md_in_cursor_rules_is_read_by_neither_surface(tmp_path):
    _write(tmp_path, {".cursor/rules/sub/x.md": "a\n"})
    detail = next(f["detail"] for f in _report(tmp_path)["findings"] if f["kind"] == "silently_ignored")
    assert "매 세션" not in detail


def test_antigravity_includes_are_reported_as_not_measured(tmp_path):
    _write(tmp_path, {"AGENTS.md": "See @[API](docs/api.md)\n", "docs/api.md": "x" * 30000})
    report = _report(tmp_path)
    assert _found(report, "includes_unmeasured") == [("antigravity", "AGENTS.md")]
    _write(tmp_path, {"AGENTS.md": "See [API](docs/api.md) and @docs/api.md\n"})
    assert _found(_report(tmp_path), "includes_unmeasured") == []


def test_exclusions_ignore_case_and_cover_env_and_yarn_variants(tmp_path):
    _write(tmp_path, {
        "Vault/n.md": "v\n", ".SSH/CLAUDE.md": "s\n", "prod.env": "K=1\n", ".yarnrc.yml": "t: 1\n", ".env_local": "K=1\n",
        "CLAUDE.md": "@Vault/n.md\n@prod.env\n@.yarnrc.yml\n@.env_local\n",
    })
    (tmp_path / "AGENTS.md").symlink_to("Vault/n.md")
    (tmp_path / "GEMINI.md").symlink_to("prod.env")
    report = _report(tmp_path)
    assert [f["path"] for f in report["files"]] == ["CLAUDE.md"]
    assert report["files"][0]["imports_unmeasured"] == 4 and report["files"][0]["imports"] == []
    assert {("sensitive_target", "*", "AGENTS.md"), ("sensitive_target", "*", "GEMINI.md")} <= kinds(report)


def test_imports_through_a_link_do_not_reveal_what_exists_outside(tmp_path):
    root = tmp_path / "proj"
    _write(tmp_path, {"out/exists.md": "x\n"})
    _write(root, {"CLAUDE.md": "@ext/exists.md\n@ext/missing.md\n@docs/gone.md\n"})
    (root / "ext").symlink_to(tmp_path / "out")
    report = _report(root)
    assert report["files"][0]["imports_unmeasured"] == 2
    missing = [f["detail"] for f in report["findings"] if f["kind"] == "import_target_missing"]
    assert len(missing) == 1 and "docs/gone.md" in missing[0]


def test_frontmatter_written_over_several_lines_is_understood(tmp_path):
    long = "word " * 400
    _write(tmp_path, {
        ".agents/rules/multi.md": "---\ntrigger: model_decision\ndescription:\n  Use when\n  editing APIs\n---\nx\n",
        ".agents/rules/comment.md": "---\ntrigger: always_on # active\n---\nx\n",
        ".agents/rules/quoted.md": '---\ntrigger: "glob"\nglobs: "*.ts, #x" # both\n---\nx\n',
        ".agents/rules/list.md": '---\ntrigger: glob\nglobs:\n  - "src/**/*.ts"\n  - lib/**\n---\nx\n',
        ".claude/skills/big/SKILL.md": f"---\nname: big\ndescription: >\n  {long}\n---\nx\n",
        ".claude/skills/two/SKILL.md": f"---\nname: two\ndescription: {long[:1000]}\nwhen_to_use: {long[:1000]}\n---\nx\n",
        ".claude/rules/scoped.md": "---\npaths:\n- src/**\n- lib/**\n---\nx\n",
    })
    report = _report(tmp_path)
    discarded = [f for f in report["findings"] if f["kind"] == "silently_discarded"]
    assert discarded == []
    assert _found(report, "globs_not_a_string") == [("antigravity", ".agents/rules/list.md")]
    assert _found(report, "description_cut") == [("claude-code", f".claude/skills/{n}/SKILL.md") for n in ("big", "two")]
    assert _found(report, "ignored_frontmatter") == [] and _found(report, "missing_frontmatter") == []


def test_linked_gemini_file_is_not_called_double_loaded(tmp_path):
    _write(tmp_path, {"AGENTS.md": "a\n"})
    (tmp_path / "GEMINI.md").symlink_to("AGENTS.md")
    assert _found(_report(tmp_path), "double_loaded") == []
    (tmp_path / "GEMINI.md").unlink()
    _write(tmp_path, {"GEMINI.md": "b\n"})
    assert len(_found(_report(tmp_path), "double_loaded")) == 1


# ── 5.11.0 독립 검토(R2) — 읽지 못한 것을 읽은 것처럼 말하지 않는다 ──────────────────


@pytest.mark.parametrize("head", [
    "trigger: [always_on]",
    'trigger: "always\\u005fon"',
    '"trigger": always_on',
    "{trigger: always_on}",
    "trigger:always_on",
    "base: &t always_on\ntrigger: *t",
    "trigger: !!str always_on",
    "trigger: always_on\ntrigger: manual",
    "trigger: always_on\nstray line",
])
def test_frontmatter_the_tool_cannot_read_is_reported_as_unverified(tmp_path, head):
    _write(tmp_path, {".agents/rules/r.md": f"---\n{head}\n---\nx\n"})
    report = _report(tmp_path)
    assert _found(report, "silently_discarded") == []
    assert _found(report, "frontmatter_unverified") == [("antigravity", ".agents/rules/r.md")]
    assert "always" not in json.dumps([f["detail"] for f in report["findings"]]).replace("always_on·model", "")


@pytest.mark.parametrize("head", [
    "description: |\n  a\n  ---\n  b\ntrigger: model_decision",
    "trigger: 'glob' # c\nglobs: \"*.py, *.ts\"",
    "trigger:\n  manual",
    "trigger : always_on",
    "description: 'don''t'\ntrigger: model_decision",
    "metadata:\n  trigger: nope\ntrigger: manual",
])
def test_valid_frontmatter_gets_no_finding(tmp_path, head):
    _write(tmp_path, {".agents/rules/r.md": f"---\n{head}\n---\nx\n"})
    assert _report(tmp_path)["findings"] == []


def test_a_byte_order_mark_is_not_called_missing_frontmatter(tmp_path):
    _write(tmp_path, {".agents/rules/r.md": "\ufeff---\ntrigger: manual\n---\nx\n"})
    assert [f["kind"] for f in _report(tmp_path)["findings"]] == ["frontmatter_unverified"]


def test_globs_starting_with_a_star_need_quotes_in_antigravity(tmp_path):
    _write(tmp_path, {
        ".agents/rules/bare.md": "---\ntrigger: glob\nglobs: *.py, *.ts\n---\nx\n",
        ".agents/rules/ok.md": "---\ntrigger: glob\nglobs: src/*.py\n---\nx\n",
    })
    report = _report(tmp_path)
    assert _found(report, "globs_need_quotes") == [("antigravity", ".agents/rules/bare.md")]
    assert len(report["findings"]) == 1


def test_skill_fields_are_judged_by_each_hosts_own_rule(tmp_path):
    long = "w" * 1600
    _write(tmp_path, {
        ".claude/skills/a/SKILL.md": "---\ndescription: d\n---\nx\n",
        ".claude/skills/b/SKILL.md": "no frontmatter\n",
        ".agents/skills/c/SKILL.md": "---\ndescription: d\n---\nx\n",
        ".agents/skills/d/SKILL.md": f"---\nname: d\ndescription: {long}\n---\nx\n",
        ".claude/skills/e/SKILL.md": f'---\ndescription: "say \\"hi\\" {long}"\n---\nx\n',
    })
    report = _report(tmp_path)
    assert sorted(_found(report, "missing_frontmatter")) == [
        ("claude-code", ".claude/skills/b/SKILL.md"), ("codex", ".agents/skills/c/SKILL.md"),
    ]
    assert _found(report, "description_cut") == [("claude-code", ".claude/skills/e/SKILL.md")]


def test_include_examples_in_code_are_not_includes_and_scanning_stays_linear(tmp_path):
    _write(tmp_path, {"AGENTS.md": "Use `@[label](path)`.\n```\n@[a](b.md)\n```\n"})
    assert _found(_report(tmp_path), "includes_unmeasured") == []
    _write(tmp_path, {"AGENTS.md": "@[" * 200000 + "\n" + "@[a](" * 100000})
    _report(tmp_path)  # 되짚기가 겹치면 여기서 끝나지 않는다(run 의 timeout)
