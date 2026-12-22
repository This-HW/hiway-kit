"""Unit tests for checklist.py (W-013 — Durable Executor Checklist)."""

import importlib.util
import json
import os
import stat
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

TOOLS_DIR = Path(__file__).resolve().parents[2] / "plugins" / "common" / "tools"


def _load_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "checklist", TOOLS_DIR / "checklist.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_mod = _load_module()


def _item(iid, verify="true"):
    return {
        "id": iid,
        "description": f"desc {iid}",
        "acceptance": f"accept {iid}",
        "verify": verify,
    }


# ── init: default-FAIL 계약 ───────────────────────────────────────
def test_init_forces_passes_false(tmp_path):
    payload = json.dumps([{**_item("a"), "passes": True}])  # passes:true 주입 시도
    assert _mod.cmd_init(tmp_path, payload) == 0
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert items[0]["passes"] is False  # 주입 무시, 강제 false


def test_init_rejects_missing_field(tmp_path):
    bad = json.dumps([{"id": "a", "description": "x"}])  # acceptance/verify 누락
    assert _mod.cmd_init(tmp_path, bad) == 2
    assert not (tmp_path / "checklist.json").exists()


def test_init_rejects_duplicate_id(tmp_path):
    dup = json.dumps([_item("a"), _item("a")])
    assert _mod.cmd_init(tmp_path, dup) == 2


def test_init_rejects_empty_or_nonlist(tmp_path):
    assert _mod.cmd_init(tmp_path, "[]") == 2
    assert _mod.cmd_init(tmp_path, '{"id":"a"}') == 2
    assert _mod.cmd_init(tmp_path, "not json") == 2


# ── status: exit code 계약 ────────────────────────────────────────
def test_status_no_checklist_returns_3(tmp_path):
    assert _mod.cmd_status(tmp_path) == 3


def test_status_pending_returns_1(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a")]))
    assert _mod.cmd_status(tmp_path) == 1


def test_status_all_pass_returns_0(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a", verify="true")]))
    assert _mod.cmd_complete(tmp_path, "a") == 0
    assert _mod.cmd_status(tmp_path) == 0


def test_status_corrupt_file_fails_not_skips(tmp_path):
    # 적대적 리뷰 false-green: 손상 파일이 3(skip)이 아니라 1(FAIL)이어야 게이트 우회 차단
    (tmp_path / "checklist.json").write_text("not json {{{", encoding="utf-8")
    assert _mod.cmd_status(tmp_path) == 1


def test_status_empty_list_file_fails_not_skips(tmp_path):
    # `echo '[]' > checklist.json` 변조 → 존재하는 빈 리스트는 FAIL(1), skip 아님
    (tmp_path / "checklist.json").write_text("[]", encoding="utf-8")
    assert _mod.cmd_status(tmp_path) == 1


# ── pass: verify 실행형 기계 게이트 (self-mark 차단) ─────────────
def test_pass_flips_only_when_verify_exits_zero(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("ok", verify="true")]))
    assert _mod.cmd_complete(tmp_path, "ok") == 0
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert items[0]["passes"] is True
    assert "verify exit 0" in items[0]["evidence"]


def test_pass_refused_when_verify_fails(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("no", verify="false")]))
    assert _mod.cmd_complete(tmp_path, "no") == 1
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert items[0]["passes"] is False  # 실패한 verify는 절대 flip 안 함


def test_pass_unknown_id_returns_2(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a")]))
    assert _mod.cmd_complete(tmp_path, "zzz") == 2


# ── verify: opt-in 재증명, stale-true 되돌림 (F1) ─────────────────
def test_verify_all_pass_returns_0(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a", "true"), _item("b", "true")]))
    assert _mod.cmd_verify(tmp_path) == 0
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert all(it["passes"] for it in items)  # 재실행으로 전부 통과 확정


def test_verify_demotes_stale_true(tmp_path):
    # flip 후 회귀 시나리오: pass로 true가 됐지만 이제 verify가 실패 → reverify가 false로 되돌림
    _mod.cmd_init(tmp_path, json.dumps([_item("a", "true")]))
    assert _mod.cmd_complete(tmp_path, "a") == 0  # true
    # 파일을 직접 조작해 verify를 실패(false)로 바꿔 '회귀'를 모사
    items = json.loads((tmp_path / "checklist.json").read_text())
    items[0]["verify"] = "false"
    _mod._write(tmp_path / "checklist.json", items)
    assert _mod.cmd_verify(tmp_path) == 1  # 재증명 실패
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert items[0]["passes"] is False  # stale-true가 false로 되돌려짐


def test_verify_absent_returns_3(tmp_path):
    assert _mod.cmd_verify(tmp_path) == 3


def test_run_verify_timeout_kills_group(tmp_path, monkeypatch):
    # 타임아웃 시 프로세스 그룹 종료 경로 (F6) — 짧은 타임아웃으로 sleep을 강제 종료
    monkeypatch.setattr(_mod, "_VERIFY_TIMEOUT_SECONDS", 1)
    rc, tail = _mod._run_verify("sleep 30", tmp_path)
    assert rc == 124  # 타임아웃 종료 코드
    assert "타임아웃" in tail


def test_run_verify_timeout_reaps_grandchild(tmp_path, monkeypatch):
    # 적대적 리뷰 F-6: 타임아웃 시 shell이 fork한 grandchild까지 killpg로 정리되는지 실증.
    import time

    monkeypatch.setattr(_mod, "_VERIFY_TIMEOUT_SECONDS", 1)
    marker = tmp_path / "alive"
    # 백그라운드 grandchild가 0.2s마다 marker를 touch, foreground는 30s sleep으로 타임아웃 유발
    cmd = f"(while true; do touch {marker}; sleep 0.2; done) & sleep 30"
    rc, _ = _mod._run_verify(cmd, tmp_path)
    assert rc == 124
    time.sleep(0.5)  # 잔존 grandchild가 있으면 이 사이 marker가 갱신됨
    m1 = marker.stat().st_mtime if marker.exists() else 0
    time.sleep(0.6)
    m2 = marker.stat().st_mtime if marker.exists() else 0
    assert m1 == m2  # 갱신 멈춤 = grandchild 정리됨(그룹 kill 성공)


def test_pass_toctou_rejects_changed_verify(tmp_path, monkeypatch):
    # 적대적 리뷰 F-2: verify를 락 밖에서 도는 동안 파일의 verify가 바뀌면 stale로 flip 금지
    _mod.cmd_init(tmp_path, json.dumps([_item("a", "true")]))

    def fake_run(verify, wd):
        # 실행 '중' 다른 프로세스가 이 항목 verify를 교체한 상황 모사
        items = json.loads((tmp_path / "checklist.json").read_text())
        items[0]["verify"] = "false"
        _mod._write(tmp_path / "checklist.json", items)
        return (0, "")  # 옛 verify는 통과했다고 반환

    monkeypatch.setattr(_mod, "_run_verify", fake_run)
    assert _mod.cmd_complete(tmp_path, "a") == 1  # stale verify → flip 거부
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert items[0]["passes"] is False


def test_init_rejects_empty_verify(tmp_path):
    # 빈/공백 verify는 영구 미완이 되므로 init에서 차단(pass 이전에)
    assert _mod.cmd_init(tmp_path, json.dumps([_item("a", verify="   ")])) == 2
    assert not (tmp_path / "checklist.json").exists()


def test_pass_refuses_empty_verify_written_directly(tmp_path):
    # 방어층: init을 우회해 빈 verify가 파일에 들어와도 cmd_pass는 거부
    _mod._write(
        tmp_path / "checklist.json",
        [
            {
                "id": "a",
                "description": "d",
                "acceptance": "x",
                "verify": "",
                "passes": False,
            }
        ],
    )
    assert _mod.cmd_complete(tmp_path, "a") == 2


# ── 원자 쓰기: 손상 없이 상태 보존 ───────────────────────────────
def test_write_read_roundtrip_preserves_order(tmp_path):
    ids = ["c", "a", "b"]
    _mod.cmd_init(tmp_path, json.dumps([_item(i) for i in ids]))
    items = json.loads((tmp_path / "checklist.json").read_text())
    assert [it["id"] for it in items] == ids  # 삽입 순서 보존


def test_pass_persists_across_reads(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a", "true"), _item("b", "true")]))
    _mod.cmd_complete(tmp_path, "a")
    # 재읽기 시 a만 pass, b는 pending
    items = json.loads((tmp_path / "checklist.json").read_text())
    by_id = {it["id"]: it["passes"] for it in items}
    assert by_id == {"a": True, "b": False}


# ── CLI 이름: complete (v5.0.1) + 옛 이름 pass 별칭 ─────────────────
# `pass` 는 유닉스 비밀번호 관리자와 같은 모양이라 디렉토리 스캐너가 자격증명 읽기로 오인했다.
# 새 이름이 문서의 정본이고, 옛 이름은 이미 계획 파일에 적어 둔 소비자를 위해 6.0.0 까지 받는다.
def test_cli_complete_flips_item(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a", verify="true")]))
    assert _mod.main(["complete", str(tmp_path), "a"]) == 0
    assert _mod.cmd_status(tmp_path) == 0


def test_cli_pass_alias_still_works(tmp_path):
    _mod.cmd_init(tmp_path, json.dumps([_item("a", verify="true")]))
    assert _mod.main(["pass", str(tmp_path), "a"]) == 0
    assert _mod.cmd_status(tmp_path) == 0


def test_cli_complete_without_id_is_usage_error(tmp_path, capsys):
    assert _mod.main(["complete", str(tmp_path)]) == 2
    assert "checklist.py complete" in capsys.readouterr().err


# ── 릴리스 감사 C2-3/C2-5/C2-9 (2026-12-14) ─────────────────────────
# status 만 경로 봉쇄를 거치지 않아 레포 밖을 가리키는 심링크로 완료 게이트(verify-done §8)가
# green 이 됐다. verify 는 손상 파일·[] 를 «부재»(3)로 돌려줬다. 락 디렉토리는 검증 없이 재사용됐다.
_ALL_PASS = json.dumps([dict(_item("a"), passes=True)])


def _cli(*args, cwd):
    return subprocess.run([sys.executable, str(TOOLS_DIR / "checklist.py"), *args],
                          capture_output=True, text=True, cwd=cwd, timeout=60, check=False)


def _repo_with_plan(tmp_path):
    repo = tmp_path / "repo"
    plan = repo / "docs" / "plans" / "p"
    plan.mkdir(parents=True)
    (repo / ".git").mkdir()  # 봉쇄 판정은 `.git` 이 있는 조상을 레포 루트로 본다
    return repo, plan


def test_status_refuses_a_checklist_symlinked_outside_the_repo(tmp_path):
    repo, plan = _repo_with_plan(tmp_path)
    outside = tmp_path / "outside.json"
    outside.write_text(_ALL_PASS)
    (plan / "checklist.json").symlink_to(outside)
    assert _mod.cmd_status(plan) == 1
    run = _cli("status", str(plan), cwd=repo)
    assert run.returncode == 1, run.stderr
    assert "심링크" in run.stderr


def test_status_refuses_a_checklist_symlinked_inside_the_repo(tmp_path):
    """링크가 레포 안을 가리켜도 거부한다 — show/verify/_write 와 같은 판정."""
    _, plan = _repo_with_plan(tmp_path)
    (plan / "real.json").write_text(_ALL_PASS)
    (plan / "checklist.json").symlink_to("real.json")
    assert _mod.cmd_status(plan) == 1


def test_status_does_not_skip_a_dangling_checklist_symlink(tmp_path):
    _, plan = _repo_with_plan(tmp_path)
    (plan / "checklist.json").symlink_to(tmp_path / "missing.json")
    assert _mod.cmd_status(plan) == 1  # «부재»(3)가 아니다 — 무언가 놓여 있다


def test_status_refuses_a_plan_directory_resolving_outside_the_repo(tmp_path):
    repo, _ = _repo_with_plan(tmp_path)
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (outside / "checklist.json").write_text(_ALL_PASS)
    (repo / "docs" / "plans" / "q").symlink_to(outside)
    assert _mod.cmd_status(repo / "docs" / "plans" / "q") == 1


def test_status_still_passes_a_plain_contained_checklist(tmp_path):
    """양성 대조."""
    repo, plan = _repo_with_plan(tmp_path)
    (plan / "checklist.json").write_text(_ALL_PASS)
    assert _mod.cmd_status(plan) == 0
    assert _cli("status", str(plan), cwd=repo).returncode == 0


def test_verify_reports_a_corrupt_checklist_as_failure_not_absence(tmp_path):
    for body in ("{broken", "[]", '{"id": "a"}'):
        (tmp_path / "checklist.json").write_text(body)
        assert _mod.cmd_verify(tmp_path) == 1, body
        assert _mod.cmd_status(tmp_path) == 1, body  # 두 명령이 같은 판정을 낸다


@pytest.mark.parametrize("cmd", ["status", "verify"])
@pytest.mark.parametrize(
    "invalid_item, field",
    [
        pytest.param("item", "JSON 객체", id="non-object"),
        pytest.param(_item("bad"), "passes", id="missing-passes"),
        pytest.param(dict(_item("bad"), passes="false"), "passes", id="string-passes"),
        pytest.param(dict(_item("bad"), passes=1), "passes", id="number-passes"),
        pytest.param(dict(_item(1), passes=True), "id", id="number-id"),
        pytest.param(
            dict(_item("bad"), description=[], passes=True),
            "description",
            id="array-description",
        ),
        pytest.param(
            dict(_item("bad"), acceptance=None, passes=True),
            "acceptance",
            id="null-acceptance",
        ),
        pytest.param(
            {"id": "bad", "description": "d", "verify": "true", "passes": True},
            "acceptance",
            id="missing-acceptance",
        ),
        pytest.param(dict(_item("bad", True), passes=True), "verify", id="boolean-verify"),
        pytest.param(dict(_item("bad", " "), passes=True), "verify", id="blank-verify"),
        pytest.param(
            dict(_item("bad"), evidence=None, passes=True),
            "evidence",
            id="null-evidence",
        ),
    ],
)
def test_checklist_commands_reject_a_corrupt_item(tmp_path, cmd, invalid_item, field):
    repo, plan = _repo_with_plan(tmp_path)
    path = plan / "checklist.json"
    body = json.dumps([dict(_item("valid", ": > verify-ran"), passes=True), invalid_item])
    path.write_text(body)

    run = _cli(cmd, str(plan), cwd=repo)

    assert run.returncode == 1, run.stderr
    assert "손상" in run.stderr and "2" in run.stderr and field in run.stderr
    assert path.read_text() == body
    assert not (repo / "verify-ran").exists()


def test_verify_rejects_a_checklist_corrupted_during_verification(tmp_path, monkeypatch, capsys):
    path = tmp_path / "checklist.json"
    path.write_text(_ALL_PASS)
    damaged = json.dumps([dict(_item("a"), passes="false")])

    def corrupt_checklist(verify, plan_dir):
        path.write_text(damaged)
        return 0, ""

    monkeypatch.setattr(_mod, "_run_verify", corrupt_checklist)
    assert _mod.cmd_verify(tmp_path) == 1
    assert "손상" in capsys.readouterr().err
    assert path.read_text() == damaged


def test_lock_does_not_reuse_an_unsafe_shared_lock_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(_mod.tempfile, "gettempdir", lambda: str(tmp_path))
    shared = tmp_path / f"claude-{os.getuid()}"
    shared.mkdir()
    shared.chmod(0o777)  # 남이 먼저 만든 공용 디렉토리를 흉내 — group/other 쓰기 가능
    try:
        with _mod._lock(tmp_path / "checklist.json"):
            pass
        assert list(shared.iterdir()) == []
    finally:
        shared.chmod(0o700)


def test_lock_does_not_follow_a_symlinked_lock_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(_mod.tempfile, "gettempdir", lambda: str(tmp_path))
    target = tmp_path / "target"
    target.mkdir(mode=0o700)
    (tmp_path / f"claude-{os.getuid()}").symlink_to(target)
    with _mod._lock(tmp_path / "checklist.json"):
        pass
    assert list(target.iterdir()) == []


def test_lock_still_uses_a_safe_private_lock_directory(tmp_path, monkeypatch):
    """양성 대조."""
    monkeypatch.setattr(_mod.tempfile, "gettempdir", lambda: str(tmp_path))
    with _mod._lock(tmp_path / "checklist.json"):
        pass
    d = tmp_path / f"claude-{os.getuid()}"
    assert stat.S_IMODE(d.stat().st_mode) & 0o077 == 0
    assert [p.name.startswith("checklist_") for p in d.iterdir()] == [True]


# ── release-1214 FX1: 비정규 checklist.json 을 끝없이 읽지 않는다 (C-2 와 같은 클래스) ──
def _run_cli(*args, timeout=8):
    import subprocess
    import sys

    import pytest

    try:
        return subprocess.run(
            [sys.executable, str(TOOLS_DIR / "checklist.py"), *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"checklist.py {args[0]} 가 {timeout}s 안에 끝나지 않았다")


def test_status_symlink_to_device_fails_without_reading(tmp_path):
    """`checklist.json -> /dev/zero` 는 커밋할 수 있다. status 는 그것을 통째로 읽어 멈추지 않고
    FAIL(1) 이어야 한다 — 스킵(3)이면 완료 게이트가 조용히 통과한다."""
    import os

    import pytest

    if not os.path.exists("/dev/zero"):
        pytest.skip("no /dev/zero")
    (tmp_path / "checklist.json").symlink_to("/dev/zero")
    r = _run_cli("status", str(tmp_path))
    assert r.returncode == 1, r.stderr


def test_show_fifo_checklist_does_not_block(tmp_path):
    import os

    os.mkfifo(tmp_path / "checklist.json")
    r = _run_cli("show", str(tmp_path))
    assert r.returncode == 2, r
