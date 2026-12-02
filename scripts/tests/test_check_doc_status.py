"""Unit tests for scripts/check_doc_status.py — 문서 지위 스키마·낡은 토큰·표 열 수.

위반 종류마다 **의도적 위반 픽스처 → red**, **고친 픽스처 → green** 쌍으로 고정한다(되돌려-FAIL).
실제 레포를 건드리지 않는다 — 모듈을 로드한 뒤 `REPO_ROOT`/`NAME_POLICY` 를 임시 레포로 갈아끼운다.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))  # 스크립트가 옆의 git_tracked 를 import 한다

from module_loader import load_module_by_path

OLD_NAME = "fixture-oldkit"


def _fm(status: str = "current", **extra: str) -> str:
    lines = [
        f"status: {status}",
        "as_of: 2026-10-05",
        *(f"{k}: {v}" for k, v in extra.items()),
    ]
    return "---\n" + "\n".join(lines) + "\n---\n"


def _repo(
    tmp_path: Path, files: dict[str, str], name: str = "repo", exclude=("docs/specs/",)
) -> Path:
    root = tmp_path / name
    root.mkdir()
    subprocess.run(["git", "init", "-q", "--template="], cwd=root, check=True)
    (root / "packaging").mkdir()
    (root / "packaging" / "name-targets.json").write_text(
        json.dumps({"previousNames": [OLD_NAME], "oldNameScanExclude": list(exclude)}),
        encoding="utf-8",
    )
    for rel, body in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


def _run(root: Path, capsys) -> tuple[int, str]:
    mod = load_module_by_path(SCRIPTS_DIR / "check_doc_status.py", "check_doc_status_t")
    mod.REPO_ROOT = root
    mod.NAME_POLICY = root / "packaging" / "name-targets.json"
    rc = mod.main()
    return rc, capsys.readouterr().out


GOOD = {"docs/a.md": _fm() + "clean prose\n"}


def test_clean_tree_is_green(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, GOOD), capsys)
    assert rc == 0, out
    assert "지위 스키마 1개" in out


# ── ① 지위 스키마 ────────────────────────────────────────────────────────────


def test_missing_frontmatter_is_red_with_fix(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {"docs/a.md": "plain\n"}), capsys)
    assert rc == 1
    assert "docs/a.md" in out
    assert "frontmatter 가 없다" in out
    assert "→" in out


def test_missing_status_and_as_of_are_red(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {"docs/a.md": "---\ntitle: x\n---\nbody\n"}), capsys)
    assert rc == 1
    assert "`status` 가 없다" in out
    assert "`as_of` 가 없다" in out


def test_status_outside_schema_is_red(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {"docs/a.md": _fm("in-progress")}), capsys)
    assert rc == 1
    assert "스키마 밖" in out


def test_as_of_must_be_a_real_iso_date(tmp_path, capsys):
    for bad in ("2026-13-01", "2026-1-5", "yesterday"):
        doc = f"---\nstatus: current\nas_of: {bad}\n---\n"
        rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}, f"r-{bad}"), capsys)
        assert rc == 1, bad
        assert "YYYY-MM-DD" in out


def test_all_four_statuses_pass_the_schema(tmp_path, capsys):
    files = {
        "docs/new.md": "x\n",
        "docs/c.md": _fm("current"),
        "docs/h.md": _fm("historical"),
        "docs/p.md": _fm("proposal"),
        "docs/s.md": _fm("superseded", superseded_by="docs/new.md"),
    }
    # new.md 는 frontmatter 가 없으니 red — superseded_by 대상으로만 쓰이는 파일도 스키마를 따른다
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 1
    assert "docs/new.md" in out
    files["docs/new.md"] = _fm("current")
    rc, out = _run(_repo(tmp_path, files, "fixed"), capsys)
    assert rc == 0, out


def test_superseded_requires_a_tracked_in_repo_target(tmp_path, capsys):
    cases = {
        "missing": (_fm("superseded"), "superseded_by` 가 없다"),
        "untracked": (
            _fm("superseded", superseded_by="docs/gone.md"),
            "추적 파일이 아니다",
        ),
        "absolute": (_fm("superseded", superseded_by="/etc/passwd"), "레포 밖"),
        "escape": (_fm("superseded", superseded_by="../outside.md"), "레포 밖"),
        "escape2": (_fm("superseded", superseded_by="docs/../../x.md"), "레포 밖"),
    }
    for name, (doc, expect) in cases.items():
        rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}, f"r-{name}"), capsys)
        assert rc == 1, name
        assert expect in out, (name, out)


def test_superseded_target_is_normalised_once(tmp_path, capsys):
    files = {
        "docs/new.md": _fm(),
        "docs/old.md": _fm("superseded", superseded_by="docs/sub/../new.md"),
    }
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 0, out


# ── ② 금지 토큰 ──────────────────────────────────────────────────────────────

STALE_LINES = {
    "agents-dir": "see agents/dev/implement-code.md",
    "hooks-script": "run hooks/checklist.py",
    "works": "state lives in docs/works/active",
    "work-sh": "call work.sh new",
    "work-id": "tracked as W-022 in the ledger",
}


def test_each_forbidden_token_is_red_in_a_current_doc(tmp_path, capsys):
    for name, line in STALE_LINES.items():
        rc, out = _run(
            _repo(tmp_path, {"docs/a.md": _fm() + line + "\n"}, f"r-{name}"), capsys
        )
        assert rc == 1, name
        assert "docs/a.md:" in out, name


def test_same_stale_token_is_green_when_historical_or_proposal(tmp_path, capsys):
    """되돌려-FAIL: 지위 하나로 red ↔ green 이 갈린다."""
    for status in ("historical", "proposal"):
        doc = _fm(status) + "docs/works/active\n"
        rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}, f"r-{status}"), capsys)
        assert rc == 0, (status, out)


def test_stale_token_in_fence_still_counts(tmp_path, capsys):
    doc = _fm() + "```bash\nwork.sh new\n```\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 1
    assert "work.sh" in out


def test_frontmatter_is_not_scanned_for_tokens(tmp_path, capsys):
    doc = "---\nstatus: current\nas_of: 2026-10-05\ntitle: W-022 recap\n---\nclean\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 0, out


def test_non_docs_markdown_is_treated_as_live(tmp_path, capsys):
    files = {**GOOD, "README.md": "migrated from W-022\n"}
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 1
    assert "README.md:1" in out


def test_excluded_files_are_not_scanned(tmp_path, capsys):
    files = {
        **GOOD,
        "CHANGELOG.md": "W-022 docs/works\n",
        "AGENTS.md": "W-022 docs/works\n",
        "GEMINI.md": "work.sh\n",
        "evals/scenarios/x/README.md": "W-022\n",
    }
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 0, out


def test_old_plugin_name_is_red_unless_policy_excludes_the_path(tmp_path, capsys):
    files = {**GOOD, "README.md": f"install {OLD_NAME}\n"}
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 1
    assert OLD_NAME in out
    # 같은 이름이 정책 제외 접두사 아래에 있으면(사실로서 인용) 건너뛴다
    files2 = {"docs/specs/h.md": _fm() + f"cites {OLD_NAME} as evidence\n"}
    rc2, out2 = _run(_repo(tmp_path, files2, "again"), capsys)
    assert rc2 == 0, out2


def test_empty_previous_names_is_red(tmp_path, capsys):
    root = _repo(tmp_path, GOOD)
    (root / "packaging" / "name-targets.json").write_text(
        json.dumps({"previousNames": []})
    )
    mod = load_module_by_path(
        SCRIPTS_DIR / "check_doc_status.py", "check_doc_status_t2"
    )
    mod.REPO_ROOT = root
    mod.NAME_POLICY = root / "packaging" / "name-targets.json"
    try:
        mod.main()
    except SystemExit as exc:
        assert exc.code == 1
    else:  # pragma: no cover
        raise AssertionError("빈 previousNames 는 exit 1 이어야 한다")
    assert "previousNames 가 비었다" in capsys.readouterr().out


def test_line_opt_out_marker(tmp_path, capsys):
    doc = _fm() + "docs/works was removed doc-status-ok\nwork.sh here\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 1
    assert "work.sh" in out
    assert "docs/works" not in out


# ── ② 표 열 수 (GFM) ─────────────────────────────────────────────────────────

TABLE_OK = "| a | b |\n| --- | --- |\n| 1 | 2 |\n"


def test_balanced_table_is_green(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {"docs/a.md": _fm() + TABLE_OK}), capsys)
    assert rc == 0, out


def test_extra_column_is_red(tmp_path, capsys):
    doc = _fm() + "| a | b |\n| --- | --- |\n| 1 | 2 | 3 |\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 1
    assert "열이 3개인데 헤더는 2개" in out
    assert "docs/a.md:7" in out  # frontmatter 4줄 + 헤더·구분·행 → 7번째 줄


def test_missing_column_is_red_too(tmp_path, capsys):
    doc = _fm() + "| a | b |\n| --- | --- |\n| only |\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 1
    assert "열이 1개인데 헤더는 2개" in out


def test_pipe_inside_code_span_counts_as_a_separator(tmp_path, capsys):
    """GFM: 이스케이프하지 않은 `|` 는 코드 스팬 안에서도 셀을 가른다 — 감사 B-P2-1 의 정체."""
    bad = _fm() + "| a | b |\n| --- | --- |\n| `startup|clear` | 2 |\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": bad}), capsys)
    assert rc == 1
    assert "열이 3개인데 헤더는 2개" in out
    good = bad.replace("startup|clear", "startup\\|clear")
    rc2, out2 = _run(_repo(tmp_path, {"docs/a.md": good}, "fixed"), capsys)
    assert rc2 == 0, out2


def test_table_without_outer_pipes_and_aligned_delimiters(tmp_path, capsys):
    doc = _fm() + "a | b\n:-- | --:\n1 | 2\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 0, out


def test_table_inside_fence_is_not_a_table(tmp_path, capsys):
    doc = _fm() + "```\n| a | b |\n| --- | --- |\n| 1 | 2 | 3 |\n```\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 0, out


def test_prose_with_pipes_but_no_delimiter_row_is_not_a_table(tmp_path, capsys):
    doc = _fm() + "use a | b | c in the shell\nand x | y\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 0, out


def test_two_tables_in_one_file_are_each_checked(tmp_path, capsys):
    doc = _fm() + TABLE_OK + "\ntext\n\n| x | y |\n| - | - |\n| 1 |\n"
    rc, out = _run(_repo(tmp_path, {"docs/a.md": doc}), capsys)
    assert rc == 1
    assert "열이 1개인데 헤더는 2개" in out


def test_no_markdown_is_red_not_green(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {"scripts/x.py": "x = 1\n"}), capsys)
    assert rc == 1
    assert "0개" in out


def test_unreadable_document_is_tallied_and_red(tmp_path, capsys):
    root = _repo(tmp_path, {**GOOD, "docs/gone.md": _fm()})
    (root / "docs" / "gone.md").unlink()
    rc, out = _run(root, capsys)
    assert rc == 1
    assert "검사하지 못한 파일" in out


def test_real_policy_exempts_marketplace_submission_from_the_old_name_token():
    """전임 킷 등재 기록을 실측 근거로 인용하는 current 문서는 구 이름 토큰에서 빠져야 한다.

    예외의 소유자는 §20(`check_old_names.py`)과 같은 정책 파일이다 — 여기 따로 목록을 두지 않는다.
    """
    mod = load_module_by_path(
        SCRIPTS_DIR / "check_doc_status.py", "check_doc_status_real"
    )
    names, exclude = mod.load_old_name_policy()
    assert names
    assert "docs/marketplace-submission.md".startswith(exclude)


# ── 계획 파일 (킷 계획 규약과의 접점) ──────────────────────────────────────────
#
# 킷의 SessionStart 훅·verify-done §8 은 `docs/plans/*/plan.md` 를 계획으로 읽고 `status: done` 만 끝난
# 계획으로 본다. 그래서 이 레포의 계획 파일은 `current | proposal | done`(done 은 날짜 있는 경로만)이어야
# 하고, status 를 훅과 다르게 읽을 수 있는 표기는 red, done 계획의 checklist 는 전 항목 pass 여야 한다.

PLAN = "docs/plans/2026-11-01-sample/plan.md"
PLAN_DIR = PLAN.rsplit("/", 1)[0]
HOOKS_DIR = SCRIPTS_DIR.parent / "plugins" / "common" / "hooks"


def _plan_fm(status: str, **extra: str) -> str:
    return _fm(status, title='"sample plan"', **extra)


def _plan_raw(status_lines: str, body: str = "") -> str:
    """status 줄을 그대로 넣은 계획 frontmatter — 모호한 표기 픽스처용."""
    return f'---\ntitle: "sample plan"\n{status_lines}\nas_of: 2026-10-05\n---\n{body}'


def _checklist(*passes: bool) -> str:
    items = [
        {
            "id": f"D{i}",
            "description": "d",
            "acceptance": "a",
            "verify": "true",
            "passes": p,
        }
        for i, p in enumerate(passes, 1)
    ]
    return json.dumps(items)


def _run_refs(root: Path, capsys, name: str = "check_doc_refs_plan") -> tuple[int, str]:
    refs = load_module_by_path(SCRIPTS_DIR / "check_doc_refs.py", name)
    refs.REPO_ROOT = root
    refs.ALLOWED_REFS = {}  # 실제 레포의 예외 목록이 픽스처에 섞이지 않게 한다
    rc = refs.main()
    return rc, capsys.readouterr().out


def _session_start():
    return load_module_by_path(HOOKS_DIR / "session-start.py", "session_start_done_t")


# ── C-2: 계획 파일의 값 집합 ──────────────────────────────────────────────────


def test_plan_files_take_current_proposal_done_only(tmp_path, capsys):
    """historical·superseded 는 훅에서 영원히 활성 — 계획 파일에서는 red 이고 done 을 안내한다."""
    for status in ("current", "proposal", "done"):
        rc, out = _run(
            _repo(tmp_path, {PLAN: _plan_fm(status)}, f"ok-{status}"), capsys
        )
        assert rc == 0, (status, out)
    files = {"docs/new.md": _fm()}
    for status, extra in (
        ("historical", {}),
        ("superseded", {"superseded_by": "docs/new.md"}),
    ):
        files[PLAN] = _plan_fm(status, **extra)
        rc, out = _run(_repo(tmp_path, files, f"bad-{status}"), capsys)
        assert rc == 1, (status, out)
        assert f"`status: {status}` 는 계획 파일에서 받지 않는다" in out, out
        assert "`done`(+ `superseded_by`)" in out and "킷 훅에서 계속 활성" in out, out


def test_document_statuses_outside_plans_are_unchanged(tmp_path, capsys):
    """호환: 계획 파일이 아닌 문서는 기존 네 지위를 그대로 쓴다(계획처럼 생긴 다른 디렉토리 포함)."""
    files = {
        "docs/new.md": _fm(),
        "docs/h.md": _fm("historical"),
        "docs/p.md": _fm("proposal"),
        "docs/s.md": _fm("superseded", superseded_by="docs/new.md"),
        "docs/specs/2026-11-01-sample/plan.md": _fm("historical"),
    }
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 0, out


def test_done_is_accepted_on_a_plan_path(tmp_path, capsys):
    rc, out = _run(_repo(tmp_path, {PLAN: _plan_fm("done")}), capsys)
    assert rc == 0, out
    assert "1개는 지위로 제외" in out


def test_done_plan_is_frozen_like_historical(tmp_path, capsys):
    """되돌려-FAIL: 같은 낡은 토큰이 current 계획에선 red, done 계획에선 green."""
    body = "state lived in docs/works/active\n"
    rc, out = _run(_repo(tmp_path, {PLAN: _plan_fm("current") + body}, "live"), capsys)
    assert rc == 1, out
    assert f"{PLAN}:" in out
    rc, out = _run(_repo(tmp_path, {PLAN: _plan_fm("done") + body}, "done"), capsys)
    assert rc == 0, out


DONE_REJECTED_PATHS = (
    "docs/a.md",  # 일반 문서
    "docs/specs/2026-11-01-sample/plan.md",  # 다른 산출물 디렉토리
    "docs/plans/plan.md",  # docs/plans/ 바로 아래
    "docs/plans/sample/plan.md",  # 날짜 없는 디렉토리
    "docs/plans/2026-11-01/plan.md",  # slug 없음
    "docs/plans/2026-11-01-/plan.md",  # 빈 slug
    "docs/plans/2026-13-01-sample/plan.md",  # 없는 날짜
    "docs/plans/\uff12\uff10\uff12\uff16-11-01-sample/plan.md",  # 전각 숫자 2026(re.ASCII)
    "docs/plans/2026-11-01-sample/notes.md",  # 계획 파일이 아님
    "docs/plans/2026-11-01-sample/PLAN.md",  # 이름 대소문자
    "docs/plans/2026-11-01-sample/sub/plan.md",  # 한 단계 더 깊음
    "docs/plansx/2026-11-01-sample/plan.md",  # 비슷한 디렉토리 이름
    "docs/old/docs/plans/2026-11-01-sample/plan.md",  # 경로 중간에 낀 docs/plans
)


def test_done_is_rejected_outside_plan_paths(tmp_path, capsys):
    for i, rel in enumerate(DONE_REJECTED_PATHS):
        rc, out = _run(_repo(tmp_path, {rel: _plan_fm("done")}, f"r{i}"), capsys)
        assert rc == 1, (rel, out)
        assert "계획 파일" in out and "에서만" in out, (rel, out)


def test_undated_plan_directory_can_never_close(tmp_path, capsys):
    """훅은 날짜 없는 디렉토리도 계획으로 읽지만 done 을 받지 못한다 — 그 사실을 red 메시지가 말한다."""
    rel = "docs/plans/sample/plan.md"
    rc, out = _run(_repo(tmp_path, {rel: _plan_fm("done")}, "done"), capsys)
    assert rc == 1
    assert "영원히 활성" in out, out
    rc, out = _run(_repo(tmp_path, {rel: _plan_fm("historical")}, "hist"), capsys)
    assert rc == 1  # 계획 파일의 값 집합(C-2)은 날짜와 무관하게 걸린다
    rc, out = _run(_repo(tmp_path, {rel: _plan_fm("current")}, "cur"), capsys)
    assert rc == 0, out


def test_done_outside_docs_is_not_silently_frozen(tmp_path, capsys):
    """`docs/` 밖의 살아있는 문서는 frontmatter 에 done 을 적어도 ② 에서 빠지지 않는다."""
    files = {**GOOD, "notes/plan.md": _plan_fm("done") + "call work.sh new\n"}
    rc, out = _run(_repo(tmp_path, files), capsys)
    assert rc == 1
    assert "notes/plan.md:" in out


def test_execution_states_other_than_done_stay_outside_the_schema(tmp_path, capsys):
    """`planning`·`in-progress` 는 범위 밖 — 진행 중 계획은 current 를 쓴다."""
    for status in ("planning", "in-progress"):
        rc, out = _run(_repo(tmp_path, {PLAN: _plan_fm(status)}, f"r-{status}"), capsys)
        assert rc == 1, status
        assert "스키마 밖" in out and "진행 중 계획은 current" in out, out


# ── L1: superseded_by ─────────────────────────────────────────────────────────


def test_superseded_by_left_on_a_done_plan_is_still_contained(tmp_path, capsys):
    """대체된 뒤 done 으로 닫은 계획의 `superseded_by` 도 경로다 — 봉쇄는 지위와 무관하다."""
    bad = {
        "absolute": "/etc/passwd",
        "escape": "../outside.md",
        "untracked": "docs/plans/2026-11-02-gone/plan.md",
    }
    for name, target in bad.items():
        doc = _plan_fm("done", superseded_by=target)
        rc, out = _run(_repo(tmp_path, {PLAN: doc}, f"r-{name}"), capsys)
        assert rc == 1, name
        assert "superseded_by" in out, (name, out)
    files = {
        "docs/plans/2026-11-02-next/plan.md": _plan_fm("current"),
        PLAN: _plan_fm("done", superseded_by="docs/plans/2026-11-02-next/plan.md"),
    }
    rc, out = _run(_repo(tmp_path, files, "fixed"), capsys)
    assert rc == 0, out


def test_present_but_empty_superseded_by_is_red(tmp_path, capsys):
    """키가 있으면 값을 본다 — 빈 포인터도 red 이고, 진단은 지위를 단정하지 않는다."""
    cases = {
        "plan-done-bare": (
            PLAN,
            "---\ntitle: x\nstatus: done\nsuperseded_by:\nas_of: 2026-10-05\n---\n",
        ),
        "plan-done-quoted": (PLAN, _plan_fm("done", superseded_by='""')),
        "doc-current": ("docs/a.md", _fm("current", superseded_by="")),
    }
    for name, (rel, doc) in cases.items():
        rc, out = _run(_repo(tmp_path, {rel: doc}, f"r-{name}"), capsys)
        assert rc == 1, (name, out)
        assert "`superseded_by` 가 비었다" in out, (name, out)
        assert "`status: superseded` 인데" not in out, (name, out)


# ── H1: status 를 한 번만, 훅과 같게 읽는다 ────────────────────────────────────

#: 레포 검사와 훅이 status 를 다르게 읽을 수 있는 표기(Codex 리뷰 H1 프로브 + 같은 계열).
AMBIGUOUS_STATUS = {
    "dup-done-then-current": "status: done\nstatus: current",
    "dup-current-then-done": "status: current\nstatus: done",
    "nested-current-under-done": "status: done\nmetadata:\n  status: current",
    "nested-done-under-current": "status: current\nmetadata:\n  status: done",
    "nested-only": "metadata:\n  status: done",
    "block-scalar": "status: done\nnotes: |\n  status: current",
    "space-before-colon": "status: current\nstatus : done",
    "double-wrapped": 'status: ""done""',
    "mismatched-quotes": "status: \"done'",
    "inline-comment": "status: done  # planning | in-progress | done",
}


def test_ambiguous_plan_status_is_red_in_section_28(tmp_path, capsys):
    for name, lines in AMBIGUOUS_STATUS.items():
        rc, out = _run(_repo(tmp_path, {PLAN: _plan_raw(lines)}, f"r-{name}"), capsys)
        assert rc == 1, (name, out)
        assert PLAN in out, (name, out)
    # 이유가 각자 드러난다 — 중복·들여쓰기·표기
    rc, out = _run(
        _repo(
            tmp_path, {PLAN: _plan_raw(AMBIGUOUS_STATUS["dup-done-then-current"])}, "m1"
        ),
        capsys,
    )
    assert "`status` 키가 2번 나온다" in out, out
    rc, out = _run(
        _repo(
            tmp_path,
            {PLAN: _plan_raw(AMBIGUOUS_STATUS["nested-current-under-done"])},
            "m2",
        ),
        capsys,
    )
    assert "들여쓰기" in out, out
    rc, out = _run(
        _repo(tmp_path, {PLAN: _plan_raw(AMBIGUOUS_STATUS["double-wrapped"])}, "m3"),
        capsys,
    )
    assert "표기가 모호하다" in out, out


def test_ambiguous_plan_is_not_skipped_by_section_27(tmp_path, capsys):
    """모호한 계획은 지위로 제외되지 않는다 — 훅이 활성으로 볼 수 있는 계획의 깨진 링크가 통과하면 안 된다."""
    broken = "see [the old note](gone.md)\n"
    for name, lines in AMBIGUOUS_STATUS.items():
        root = _repo(tmp_path, {PLAN: _plan_raw(lines, broken)}, f"r-{name}")
        rc, out = _run_refs(root, capsys, f"refs_{name.replace('-', '_')}")
        assert rc == 1, (name, out)
        assert "gone.md" in out, (name, out)
    # 대조: 깨끗한 done 계획은 제외된다
    rc, out = _run_refs(
        _repo(tmp_path, {PLAN: _plan_raw("status: done", broken)}, "clean"), capsys
    )
    assert rc == 0, out


def test_hook_disagreement_outside_the_listed_forms_is_red(tmp_path, capsys):
    """나열하지 않은 표기도 훅 파서를 그대로 불러 대조한다 — 예: 들여쓴 `---` 를 훅만 닫는 줄로 본다."""
    doc = '---\ntitle: "sample plan"\n ---\nstatus: done\nas_of: 2026-10-05\n---\n'
    root = _repo(tmp_path, {PLAN: doc})
    assert (
        _session_start().parse_frontmatter(root / PLAN).get("status") is None
    )  # 전제: 훅은 status 를 못 본다
    rc, out = _run(root, capsys)
    assert rc == 1, out
    assert "킷 훅은 이 계획의 status 를 None 로" in out, out


def test_unloadable_hook_parser_fails_closed(tmp_path, capsys):
    root = _repo(tmp_path, {PLAN: _plan_fm("done")})
    mod = load_module_by_path(
        SCRIPTS_DIR / "check_doc_status.py", "check_doc_status_nohook"
    )
    mod.REPO_ROOT = root
    mod.NAME_POLICY = root / "packaging" / "name-targets.json"
    mod.SESSION_START = tmp_path / "missing-session-start.py"
    rc = mod.main()
    out = capsys.readouterr().out
    assert rc == 1, out
    assert "킷 훅 파서로 이 계획을 읽지 못했다" in out, out


def test_sections_27_and_28_read_the_same_top_level_status(tmp_path, capsys):
    """계획이 아닌 문서도 두 게이트가 같은 값(마지막 최상위 status)을 본다 — 예전엔 §27 이 첫 값을 읽었다."""
    body = "see [the old note](gone.md) and docs/works/active\n"
    live_last = (
        "---\nstatus: historical\nstatus: current\nas_of: 2026-10-05\n---\n" + body
    )
    root = _repo(tmp_path, {"docs/a.md": live_last}, "live-last")
    assert _run(root, capsys)[0] == 1  # §28: current 로 읽어 낡은 토큰을 잡는다
    assert (
        _run_refs(root, capsys, "refs_live_last")[0] == 1
    )  # §27: 같은 current — 제외하지 않는다
    frozen_last = (
        "---\nstatus: current\nstatus: historical\nas_of: 2026-10-05\n---\n" + body
    )
    root = _repo(tmp_path, {"docs/a.md": frozen_last}, "frozen-last")
    assert _run(root, capsys)[0] == 0
    assert _run_refs(root, capsys, "refs_frozen_last")[0] == 0


def test_every_done_form_the_schema_accepts_is_inactive_for_the_hook(tmp_path, capsys):
    """두 파서가 갈리면 안 된다 — 스키마가 `done` 으로 받는 표기는 훅에서도 끝난 계획이어야 한다.

    모호한 표기까지 넣는다 — 받아들여지면 훅도 done 이어야 하고, 실제로는 전부 red 여야 한다.
    """
    ss = _session_start()
    simple = ("status: done", 'status: "done"', "status: 'done'")
    forms = {**{f"simple-{i}": f for i, f in enumerate(simple)}, **AMBIGUOUS_STATUS}
    accepted = []
    for name, lines in forms.items():
        root = _repo(tmp_path, {PLAN: _plan_raw(lines)}, f"r-{name}")
        rc, _out = _run(root, capsys)
        if rc == 0:
            accepted.append(name)
            assert ss.parse_frontmatter(root / PLAN).get("status") == "done", name
            assert ss.summarize_plan(root / PLAN_DIR) is None, name
            assert "sample plan" not in ss.load_active_plans(root), name
    # 양성 대조: 단순 표기 셋은 받아들여져야 위 루프가 무언가를 검사한 것이다 — 모호한 표기는 하나도 아니다
    assert sorted(accepted) == sorted(f"simple-{i}" for i in range(len(simple))), (
        accepted
    )


def test_done_plan_drops_out_of_load_active_plans(tmp_path, capsys):
    """킷 훅을 실제로 실행한다 — 스키마가 받은 done 계획은 활성 목록에서 빠지고, 나머지는 남는다."""
    files = {
        "docs/plans/2026-11-01-finished/plan.md": _plan_fm("done"),
        "docs/plans/2026-11-02-idea/plan.md": _plan_fm("proposal"),
        "docs/plans/2026-11-03-running/plan.md": _plan_fm("current"),
    }
    root = _repo(tmp_path, files)
    rc, out = _run(root, capsys)
    assert rc == 0, out
    active = _session_start().load_active_plans(root)
    assert "2026-11-03-running" in active
    assert "2026-11-02-idea" in active  # proposal 도 훅에는 활성이다 — 끝나면 done
    assert "2026-11-01-finished" not in active


# ── C-1: done 계획의 checklist ────────────────────────────────────────────────


def test_done_plan_requires_a_fully_passing_checklist(tmp_path, capsys):
    """§8 은 done 계획의 checklist 를 건너뛴다 — status 한 줄로 미완 checklist 를 통과시키지 못하게 막는다."""
    cl = f"{PLAN_DIR}/checklist.json"
    rc, out = _run(
        _repo(
            tmp_path, {PLAN: _plan_fm("done"), cl: _checklist(True, True, True)}, "all"
        ),
        capsys,
    )
    assert rc == 0, out
    rc, out = _run(
        _repo(
            tmp_path,
            {PLAN: _plan_fm("done"), cl: _checklist(True, True, False)},
            "open",
        ),
        capsys,
    )
    assert rc == 1, out
    assert "checklist 가 전부 pass 가 아니다" in out and "D3" in out, out
    for name, broken in (("corrupt", "{not json"), ("empty", "[]")):
        rc, out = _run(
            _repo(tmp_path, {PLAN: _plan_fm("done"), cl: broken}, name), capsys
        )
        assert rc == 1, (name, out)
        assert "checklist 가 전부 pass 가 아니다" in out, (name, out)
    # done 이 아닌 계획의 미완 checklist 는 §8 의 몫(활성 계획) — 여기서는 보지 않는다
    rc, out = _run(
        _repo(tmp_path, {PLAN: _plan_fm("current"), cl: _checklist(False)}, "active"),
        capsys,
    )
    assert rc == 0, out
    # checklist 가 없는 done 계획은 그대로 통과
    rc, out = _run(_repo(tmp_path, {PLAN: _plan_fm("done")}, "none"), capsys)
    assert rc == 0, out


def test_missing_checklist_helper_fails_closed(tmp_path, capsys):
    root = _repo(
        tmp_path,
        {PLAN: _plan_fm("done"), f"{PLAN_DIR}/checklist.json": _checklist(True)},
    )
    mod = load_module_by_path(
        SCRIPTS_DIR / "check_doc_status.py", "check_doc_status_nohelper"
    )
    mod.REPO_ROOT = root
    mod.NAME_POLICY = root / "packaging" / "name-targets.json"
    mod.CHECKLIST_HELPER = tmp_path / "missing-checklist.py"
    rc = mod.main()
    out = capsys.readouterr().out
    assert rc == 1, out
    assert "fail-closed" in out, out
