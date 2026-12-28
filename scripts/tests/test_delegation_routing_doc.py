"""Check the documented routing lookup and Codex delegation decisions."""

import os
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "plugins/common/skills/plan-task/references/task-tools-fallback.md"
HARNESSES = ROOT / "docs/harnesses.md"
DECISION_HEADING = "Codex 위임 지점 판정"
MARKDOWN_LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)")
AGENT = "review-code"
ROUTING_FILES = (
    "tools/model_route.py",
    "tools/model_resolve.py",
    "tools/model_tiers.json",
    f"agents/{AGENT}.md",
)


def lookup(function, *args, env, shell="bash"):
    source = REFERENCE.read_text(encoding="utf-8")
    definition = re.search(
        rf"^{function}\(\) \{{\n.*?^\}}$", source, re.MULTILINE | re.DOTALL
    )
    assert definition is not None
    return subprocess.run(
        [shell, "-c", f'{definition[0]}\n{function} "$@"', function, *args],
        env={"PATH": os.environ["PATH"], **env},
        capture_output=True,
        check=False,
        text=True,
    )


def install(root, *, router=True, agent=True):
    (root / "tools").mkdir(parents=True)
    for filename in ROUTING_FILES[:3]:
        if router or filename != "tools/model_route.py":
            (root / filename).touch()
    if agent:
        (root / "agents").mkdir()
        (root / "agents" / f"{AGENT}.md").touch()
    return root


def heading_anchors(document):
    """Read ATX headings outside fenced examples using GitHub's heading anchor rules."""
    anchors = set()
    fence = None
    for line in document.read_text(encoding="utf-8").splitlines():
        marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if marker:
            delimiter, trailing = marker.groups()
            if fence is None:
                fence = delimiter
            elif delimiter.startswith(fence) and not trailing.strip():
                fence = None
            continue
        if fence:
            continue
        heading = re.fullmatch(r" {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*", line)
        if heading is None:
            continue
        slug = re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-")
        anchor = slug
        suffix = 1
        while anchor in anchors:
            anchor = f"{slug}-{suffix}"
            suffix += 1
        anchors.add(anchor)
    return anchors


def test_codex_routing_cache_skips_claude_and_incomplete_candidates(tmp_path):
    home = tmp_path / "home"
    codex_home = tmp_path / "custom codex home"
    claude = install(home / ".claude/plugins/cache/store/hiway-kit/3.0.0", router=False)
    install(home / ".codex/plugins/cache/store/hiway-kit/9.0.0")
    install(codex_home / "plugins/cache/z-store/hiway-kit/5.9.0")
    install(codex_home / "plugins/cache/.hidden-store/hiway-kit/9.0.0")
    expected = install(codex_home / "plugins/cache/a-store/hiway-kit/5.10.0")
    install(codex_home / "plugins/cache/a-store/hiway-kit/5.11.0", router=False)
    install(codex_home / "plugins/cache/a-store/hiway-kit/5.12.0", agent=False)
    for version, filename in zip(("5.13.0", "5.14.0"), ROUTING_FILES[1:3]):
        incomplete = install(codex_home / "plugins/cache/a-store/hiway-kit" / version)
        (incomplete / filename).unlink()
    env = {"HOME": str(home), "CODEX_HOME": str(codex_home)}

    generic = lookup("kit_root", env=env)
    assert generic.returncode == 0
    assert Path(generic.stdout.strip()).resolve() == claude.resolve()
    routed = lookup("route_kit_root", "codex", AGENT, env=env)
    assert routed.returncode == 0, routed.stderr
    assert routed.stdout.strip() == str(expected.resolve())


@pytest.mark.parametrize("host", ["codex", "hermes"])
def test_routing_prefers_the_loaded_package(tmp_path, host):
    actual = install(tmp_path / "loaded kit")
    skill = actual / "skills/review"
    skill.mkdir(parents=True)
    skill_link = tmp_path / "linked skill"
    skill_link.symlink_to(skill, target_is_directory=True)
    other = install(tmp_path / "other kit")
    install(tmp_path / ".codex/plugins/cache/store/hiway-kit/9.0.0")
    env = {
        "HOME": str(tmp_path),
        "SKILL_DIR": str(skill_link),
        "LOADED_KIT_ROOT": str(other),
    }

    from_skill = lookup("route_kit_root", host, AGENT, env=env)
    assert from_skill.returncode == 0, from_skill.stderr
    assert from_skill.stdout.strip() == str(actual.resolve())
    from_known_root = lookup(
        "route_kit_root", host, AGENT, env={**env, "SKILL_DIR": ""}
    )
    assert from_known_root.returncode == 0, from_known_root.stderr
    assert from_known_root.stdout.strip() == str(other.resolve())


def test_only_codex_falls_back_to_the_default_codex_cache(tmp_path):
    install(tmp_path / ".claude/plugins/cache/store/hiway-kit/8.0.0")
    default = install(tmp_path / ".codex/plugins/cache/store/hiway-kit/5.9.0")
    env = {"HOME": str(tmp_path)}

    codex = lookup("route_kit_root", "codex", AGENT, env=env)
    assert codex.returncode == 0, codex.stderr
    assert codex.stdout.strip() == str(default.resolve())
    for host, agent, settings in [
        ("hermes", AGENT, env),
        ("codex", "missing-agent", env),
        ("codex", AGENT, {**env, "CODEX_HOME": str(tmp_path / "empty home")}),
    ]:
        missing = lookup("route_kit_root", host, agent, env=settings)
        assert missing.returncode == 1 and not missing.stdout


def test_missing_codex_cache_is_quiet_in_zsh(tmp_path):
    zsh = shutil.which("zsh")
    if zsh is None:
        pytest.skip("zsh is unavailable")
    missing = lookup(
        "route_kit_root", "codex", AGENT, env={"HOME": str(tmp_path)}, shell=zsh
    )
    assert missing.returncode == 1
    assert missing.stdout == missing.stderr == ""


def test_codex_cache_accepts_the_shared_plugins_store(tmp_path):
    home = tmp_path / "codex home"
    home.mkdir()
    store = tmp_path / "shared plugin store"
    expected = install(store / "cache/store/hiway-kit/5.10.0")
    (home / "plugins").symlink_to(store, target_is_directory=True)

    result = lookup("route_kit_root", "codex", AGENT, env={"CODEX_HOME": str(home)})
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(expected.resolve())


@pytest.mark.parametrize(
    "escaped", ["cache", "marketplace", "version", "tools", *ROUTING_FILES]
)
def test_codex_cache_omits_paths_resolving_outside_the_store(tmp_path, escaped):
    home = tmp_path / "codex-home"
    store = home / "plugins"
    candidate = install(store / "cache/marketplace/hiway-kit/5.10.0")
    path = {
        "cache": store / "cache",
        "marketplace": store / "cache/marketplace",
        "version": candidate,
    }.get(escaped, candidate / escaped)
    # A sibling with the same path prefix also falls outside the store.
    outside = home / "plugins-other" / path.name
    outside.parent.mkdir()
    is_directory = path.is_dir()
    path.rename(outside)
    path.symlink_to(outside, target_is_directory=is_directory)

    result = lookup("route_kit_root", "codex", AGENT, env={"CODEX_HOME": str(home)})
    assert result.returncode == 1
    assert result.stdout == result.stderr == ""


def _codex_routing_texts():
    reference = REFERENCE.read_text(encoding="utf-8")
    ref = reference.split("## Codex 및 Hermes 위임 라우팅", 1)[1]
    return (
        " ".join(ref.split(f"### {DECISION_HEADING}", 1)[0].split()),
        " ".join(
            re.search(
                r"^### Codex(?: routing)?\n(.*?)(?=^### )",
                HARNESSES.read_text(encoding="utf-8"),
                re.MULTILINE | re.DOTALL,
            )[1].split()
        ),
    )


def test_codex_pair_uses_a_fresh_context_on_supported_surfaces():
    reference, guide = _codex_routing_texts()
    for document in (reference, guide):
        assert '`fork_turns: "none"`' in document
        assert "multi_agents_v2/spawn.rs#L221-L233" in document
        assert "multi_agents_spec.rs#L733-L736" in document
        assert "core/src/config/mod.rs#L1803-L1810" in document
        assert "features/src/lib.rs#L1712-L1721" in document
        assert "multi_agents_spec.rs#L627-L631" in document
    assert "자기완결 작업 브리프" in reference
    assert "`fork_turns`가 없는 표면에는 V1 다중 에이전트 도구가 해당한다" in reference
    assert "부모 모델의 카탈로그가 V1을 선언할 때" in reference
    assert (
        "공급자 모델에 해당 메타데이터가 없으면 기본 기능 설정도 V1을 고른다"
        in reference
    )
    assert "[`fork_context` 생략]" in reference
    assert "쌍을 함께 쓰는 경로는 미측정이다" in reference
    assert "쌍을 전달할 수 없으므로 생략 규칙" in reference
    assert "self-contained task brief" in guide
    assert "surfaces without `fork_turns` include the V1 multi-agent tool" in guide
    assert "parent model's catalog declares V1" in guide
    assert (
        "default features select V1 when the provider model lacks that metadata"
        in guide
    )
    assert "[`fork_context`]" in guide
    assert "passing the pair with that field omitted is unmeasured" in guide
    assert "the kit cannot pass the pair through this procedure" in guide
    assert "follow the omission rule" in guide.lower()


def test_codex_default_path_has_one_rule_for_omission_and_retry():
    reference, guide = _codex_routing_texts()
    reference_rule = reference.split("**기본 경로와 생략**", 1)[1].split(
        "**Codex**", 1
    )[0]
    guide_rule = guide.split("**When the pair is unavailable.**", 1)[1].split(
        "**Diagnostics.**", 1
    )[0]
    assert (
        "사용자나 프로젝트가 이번 위임에 특정 모델·effort 쌍이나 특정 pin 쌍을 쓰라고 명시한 경우에만 금지된다"
        in reference_rule
    )
    assert (
        "only when user or project instructions explicitly require a specific model and effort pair or a specific pin pair for this delegation"
        in guide_rule
    )
    assert (
        "opt-in과 pin이 있어도 이번 위임에 그런 명시 지시가 없으면 기본 경로가 허용된다"
        in reference_rule
    )
    assert (
        "The default path is allowed with opt-in and a pin when no such instruction applies"
        in guide_rule
    )
    assert (
        "opt-in pin을 명시적 요청으로 보는 판단은 Codex `spawn_agent`의"
        in reference_rule
    )
    assert "[`model` 생략 지침]" in reference_rule
    assert "에만 적용된다" in reference_rule
    assert (
        "opt-in pin counts as an explicit request solely under Codex's `spawn_agent`"
        in guide_rule
    )
    assert "[guidance for setting `model`]" in guide_rule
    for reason in ("pin 누락", "스키마 필드 미지원", "자식 생성 전 쌍 검증 오류"):
        assert reason in reference
    for reason in (
        "missing pin",
        "unsupported schema",
        "pair validation error before child creation",
    ):
        assert reason in guide
    assert "기본 경로가 허용되고 사용자 지정 쌍이 없을 때만" in reference
    assert "사유를 보고하고 위임을 보류한다" in reference
    assert (
        "only when the default path is allowed and the user did not specify a pair"
        in guide
    )
    assert "report the reason and hold the delegation" in guide
    assert "기본 경로가 허용될 때만 한 번 재시도" in reference
    assert "retry once without the pair only if the default path is allowed" in guide


def test_documented_router_commands_disable_bytecode_writes():
    reference = REFERENCE.read_text(encoding="utf-8")
    guide = HARNESSES.read_text(encoding="utf-8")
    assert reference.count('python3 -B "$KR/tools/model_route.py"') == 2
    assert "`python3 -B tools/model_route.py --agent <name>`" in guide
    assert "`python3 -B tools/model_route.py --check`" in guide


def test_every_required_codex_pair_checks_the_effective_default_role():
    reference, guide = _codex_routing_texts()
    _, reference_heading, reference_section = reference.partition("**필수 쌍과 역할**")
    _, guide_heading, guide_section = guide.partition("**Required pairs and roles.**")
    assert reference_heading and guide_heading
    reference_role = reference_section.split("모델과 effort 중 하나만", 1)[0]
    guide_role = guide_section.split("**When the pair is unavailable.**", 1)[0]
    for document in (reference_role, guide_role):
        assert "`default`" in document
        assert "`agents/`" in document and "`config.toml`" in document
    assert "기본 경로가 금지되는 모든 필수 쌍" in reference_role
    assert (
        "사용자가 직접 지정한 쌍, 프로젝트가 지정한 특정 쌍, 사용자나 프로젝트가 이번 위임에 요구한 pin 쌍"
        in reference_role
    )
    assert "역할이 두 값을 유지하는지 확인한 뒤에만 호출" in reference_role
    assert "충돌하거나 확인할 수 없으면 사유를 보고하고 위임을 보류" in reference_role
    assert (
        "기본 경로가 허용되는 일반 opt-in pin에는 기존 역할 우선순위" in reference_role
    )
    assert "every required pair for which the default path is ruled out" in guide_role
    assert (
        "a pair you specify directly, a specific pair set by the project, and a pin pair the user or project requires for this delegation"
        in guide_role
    )
    assert "role preserves both values before calling `spawn_agent`" in guide_role
    assert (
        "If it would change either value or you cannot confirm its effect" in guide_role
    )
    assert "report the reason and hold the delegation" in guide_role
    assert (
        "Ordinary opt-in pins keep Codex's role precedence when the default path is allowed"
        in guide_role
    )


def test_readme_and_changelog_harness_links_resolve():
    anchors = heading_anchors(HARNESSES)
    for filename in ("README.md", "CHANGELOG.md"):
        source = (ROOT / filename).read_text(encoding="utf-8")
        links = {
            target.partition("#")[2]
            for _, target in MARKDOWN_LINK.findall(source)
            if target.startswith("docs/harnesses.md#")
        }
        assert links and links <= anchors, (filename, links - anchors)
    assert {"codex-routing", "antigravity-routing", "hermes-agent-routing"} <= anchors


def test_routing_guide_states_the_scope_and_readme_loader_status():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert readme.count("[shipped, skipped by the 1.5.21 loader]") == 2
    guide = HARNESSES.read_text(encoding="utf-8")
    intro = guide.split("## Per-task model routing on each host", 1)[1].split(
        "| Host", 1
    )[0]
    assert "K-1 mock" in intro and "limited live check" in intro
    assert "Nothing here claims that routing improves results" in intro
    _, codex = _codex_routing_texts()
    assert "one account, one parent, one child per path" in codex
    assert "measured on the `5433e1b` integration build" in codex
    assert "`CODEX_HOME` was present in the shell tool environment" in codex


def test_codex_decisions_cover_the_linking_skills_and_include_native_delegation():
    source = REFERENCE.read_text(encoding="utf-8")
    _, heading, after_heading = source.partition(f"\n### {DECISION_HEADING}\n")
    assert heading
    table = after_heading.split("\n**Hermes**", 1)[0]
    rows = re.findall(
        r"^\| ([-a-z]+) · [^|]+\| ([^|]+)\| (.+) \|$", table, re.MULTILINE
    )
    skills_dir = REFERENCE.parents[2]
    linking_skills = {
        path.parent.name
        for path in skills_dir.glob("*/SKILL.md")
        if "task-tools-fallback.md#codex-및-hermes-위임-라우팅"
        in path.read_text(encoding="utf-8")
    }
    assert {name for name, _, _ in rows} == linking_skills
    assert Counter(decision.strip() for _, decision, _ in rows) == {
        "네이티브 가능(지시+통지)": 2,
        "격리 수단 필요": 4,
        "강등 경로": 10,
    }
    for skill, _, evidence in rows:
        sources = {
            (REFERENCE.parent / target.split("#", 1)[0]).resolve()
            for _, target in MARKDOWN_LINK.findall(evidence)
        }
        assert skills_dir / skill / "SKILL.md" in sources, (skill, evidence)

    relative = os.path.relpath(REFERENCE, HARNESSES.parent)
    section = DECISION_HEADING.lower().replace(" ", "-")
    assert f"]({relative}#{section})" in HARNESSES.read_text(encoding="utf-8")


def test_codex_decision_citations_resolve_to_source_headings():
    source = REFERENCE.read_text(encoding="utf-8")
    _, start, after_start = source.partition("\n- 위임 권한은 ")
    evidence, end, _ = after_start.partition("\n**Hermes**")
    assert start and end
    citations = MARKDOWN_LINK.findall(evidence)
    assert len(citations) == 46

    plugin_root = REFERENCE.parents[3]
    for label, target in citations:
        relative, separator, fragment = target.partition("#")
        assert separator and fragment, (label, target)
        document = (REFERENCE.parent / relative).resolve()
        document.relative_to(plugin_root)
        assert fragment in heading_anchors(document), (label, target)
