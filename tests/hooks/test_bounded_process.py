from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from contextlib import suppress
from pathlib import Path
from types import SimpleNamespace

import pytest

TOOLS = Path(__file__).resolve().parents[2] / "plugins/common/tools"
sys.path.insert(0, str(TOOLS))
import bounded_process
from bounded_process import ProcessBudget

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX process groups and pipe selectors")


def command(source):
    return [sys.executable, "-B", "-c", source]


@pytest.fixture
def processes(monkeypatch):
    """Track and clean up only subprocesses started in their own process group."""
    real_popen = subprocess.Popen
    started = []

    def popen(*args, **kwargs):
        process = real_popen(*args, **kwargs)
        if kwargs.get("start_new_session"):
            started.append(process)
        return process

    monkeypatch.setattr(subprocess, "Popen", popen)
    yield started
    for process in started:
        with suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=2)


def assert_stopped(pid):
    # A killed orphan can briefly be a zombie until init reaps it on Linux.
    state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True,
                           text=True, timeout=2, check=False).stdout.strip()
    assert not state or state.startswith("Z"), (pid, state)


def leader_exited(process):
    """True once the leader is a zombie; does not reap it, so the runner still sees an unreaped leader."""
    state = subprocess.run(["ps", "-o", "stat=", "-p", str(process.pid)], capture_output=True,
                           text=True, check=False).stdout.strip()
    return not state or state.startswith("Z")


@pytest.mark.parametrize("limit", [0, 1, 1000])
def test_exact_byte_budget_accepts_eof(limit):
    result = ProcessBudget(2, limit).run(command(f"import os; os.write(1, b'x' * {limit})"))
    assert result.stdout == b"x" * limit
    assert result.stderr == b""
    assert result.returncode == 0


def test_one_over_budget_rejected(processes):
    with pytest.raises(ValueError, match="output exceeded 1000 bytes"):
        ProcessBudget(2, 1000).run(command("import os; os.write(2, b'x' * 1001)"))
    assert processes[0].poll() is not None


def test_concurrent_stdout_and_stderr_are_drained():
    size = 128 * 1024
    source = (
        "import os, threading\n"
        f"t = threading.Thread(target=lambda: os.write(2, b'e' * {size}))\n"
        "t.start()\n"
        f"os.write(1, b'o' * {size})\n"
        "t.join()\n"
    )
    result = ProcessBudget(2, size * 2).run(command(source))
    assert result.stdout == b"o" * size
    assert result.stderr == b"e" * size


def test_stdout_stderr_share_one_budget():
    with pytest.raises(ValueError, match="output exceeded 1000 bytes"):
        ProcessBudget(2, 1000).run(command("import os; os.write(1, b'o' * 600); os.write(2, b'e' * 600)"))


def test_multiple_commands_share_remaining_bytes():
    budget = ProcessBudget(2, 10)
    assert budget.run(command("import os; os.write(1, b'abc')")).stdout == b"abc"
    assert budget.remaining_bytes == 7
    assert budget.run(command("import os; os.write(2, b'd' * 7)")).stderr == b"d" * 7
    assert budget.remaining_bytes == 0
    with pytest.raises(ValueError, match="output exceeded"):
        budget.run(command("print('x')"))


def test_output_overflow_after_leader_exits_preserves_budget_error(monkeypatch):
    read = os.read

    def delayed_read(*args):
        chunk = read(*args)
        # Let the short-lived leader exit before overflow cleanup. On macOS a
        # group containing only an unreaped leader returns EPERM to killpg.
        if chunk:
            time.sleep(.1)
        return chunk

    monkeypatch.setattr(os, "read", delayed_read)
    with pytest.raises(ValueError, match="output exceeded"):
        ProcessBudget(2, 1).run(command("print('overflow')"))


def test_kill_denied_while_leader_is_exiting_keeps_the_budget_error(monkeypatch):
    """macOS denies killpg (EPERM) once the leader has begun to exit, slightly before `poll()` can reap it.

    That window must not replace the budget error. (A denial that lasts is covered by the shared-second test.)
    """
    real_popen, real_killpg = subprocess.Popen, os.killpg
    started = []

    class ExitingLeader(real_popen):
        waited = False

        def poll(self):
            return super().poll() if self.waited else None

        def wait(self, timeout=None):
            self.waited = True
            return super().wait(timeout)

    def popen(*args, **kwargs):
        started.append(ExitingLeader(*args, **kwargs))
        return started[-1]

    def denied_once(pid, sig):
        monkeypatch.setattr(os, "killpg", real_killpg)
        real_killpg(pid, sig)  # the leader is now on its way out
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.setattr(os, "killpg", denied_once)
    with pytest.raises(ValueError, match="output exceeded"):
        ProcessBudget(30, 1).run(command("import os, time; os.write(1, b'xx'); time.sleep(60)"))
    assert started[0].returncode is not None


@pytest.mark.parametrize("denials", [1, 2, 5])
def test_group_of_zombies_may_refuse_the_signal_more_than_once(monkeypatch, denials):
    """After the leader is reaped its orphaned children can stay zombies for a moment, and macOS keeps refusing."""
    real_killpg, calls = os.killpg, []

    def killpg(pid, sig):
        calls.append(pid)
        if len(calls) == 1:
            real_killpg(pid, sig)
        if len(calls) <= denials:
            raise PermissionError(1, "Operation not permitted")
        real_killpg(pid, sig)

    monkeypatch.setattr(os, "killpg", killpg)
    with pytest.raises(ValueError, match="output exceeded"):
        ProcessBudget(30, 1).run(command("import os, time; os.write(1, b'xx'); time.sleep(60)"))
    assert len(calls) == denials + 1


@pytest.mark.parametrize("denied", [False, True])
@pytest.mark.parametrize("overflow", [False, True])
def test_cleanup_waits_share_one_second_and_keep_the_first_error(monkeypatch, denied, overflow):
    """A leader that never exits: both waits together stay within one second, and the cleanup timeout is reported
    only when nothing else went wrong. A live kill denial outranks the query error, because a process is left."""
    clock = SimpleNamespace(now=0.0)
    waits = []

    class Stuck:
        pid, returncode = 4242, None

        def __init__(self, *_args, **_kwargs):
            self.stdout, self.stderr = (os.fdopen(fd, "rb") for fd in pipes)

        def poll(self):
            return None

        def wait(self, timeout=None):
            if not waits and not overflow and not getattr(self, "finished", False):
                self.finished = True  # the query itself ended normally; only cleanup gets stuck
                return 0
            waits.append(timeout)
            clock.now += timeout
            raise subprocess.TimeoutExpired("stuck", timeout)

    def killpg(_pid, _sig):
        if denied:
            raise PermissionError(1, "Operation not permitted")

    pipes = []
    for data in (b"xx" if overflow else b"", b""):
        reader, writer = os.pipe()
        os.write(writer, data)
        os.close(writer)
        pipes.append(reader)
    monkeypatch.setattr(bounded_process, "time", SimpleNamespace(monotonic=lambda: clock.now))
    monkeypatch.setattr(subprocess, "Popen", Stuck)
    monkeypatch.setattr(os, "killpg", killpg)
    if denied:
        expected = pytest.raises(PermissionError, match="not permitted")
    elif overflow:
        expected = pytest.raises(ValueError, match="output exceeded")
    else:
        expected = pytest.raises(subprocess.TimeoutExpired)
    with expected:
        ProcessBudget(30, 1).run(["stuck"])
    assert waits and sum(waits) <= 1


@pytest.mark.parametrize("close_pipes", [False, True])
def test_deadline_includes_wait_after_pipe_eof(processes, close_pipes):
    source = "import os, time\n"
    if close_pipes:
        source += "os.close(1); os.close(2)\n"
    source += "time.sleep(60)\n"
    start = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        ProcessBudget(0.2, 1000).run(command(source))
    assert time.monotonic() - start < 2
    assert processes[0].poll() is not None


def test_deadline_checked_while_output_is_ready(processes):
    source = "import os, time\nwhile True:\n os.write(1, b'x')\n time.sleep(0.001)\n"
    with pytest.raises(subprocess.TimeoutExpired):
        ProcessBudget(0.2, 1024 * 1024).run(command(source))
    assert processes[0].poll() is not None


def test_stage_timeout_cannot_extend_request_deadline(processes, monkeypatch):
    # The runner reads a clock the test moves, so machine load cannot use up the budget.
    now = [1000.0]
    monkeypatch.setattr(bounded_process, "time", SimpleNamespace(monotonic=lambda: now[0]))
    budget = ProcessBudget(30, 1000)
    budget.run(command("pass"))
    now[0] += 20
    waits = []

    class ExpiringSelector(bounded_process.selectors.DefaultSelector):
        def select(self, timeout=None):
            waits.append(timeout)
            now[0] += timeout
            return []

    monkeypatch.setattr(bounded_process.selectors, "DefaultSelector", ExpiringSelector)
    with pytest.raises(subprocess.TimeoutExpired):
        budget.run(command("import time; time.sleep(60)"), timeout=25)
    # 10 s are left of the request; the 25 s stage timeout must not be what it waits for.
    assert waits == [10]
    assert len(processes) == 2
    assert all(process.poll() is not None for process in processes)


@pytest.mark.parametrize("case", ["timeout", "overflow", "leader-exited", "success"])
def test_descendants_cleaned_even_after_leader_exit(tmp_path, processes, monkeypatch, case):
    pidfile = tmp_path / "child.pid"
    outlived = tmp_path / "child.outlived"
    child = (
        "import os, signal, time\n"
        "from pathlib import Path\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        f"Path({str(pidfile) + '.tmp'!r}).write_text(str(os.getpid()))\n"
        f"os.replace({str(pidfile) + '.tmp'!r}, {str(pidfile)!r})\n"
        "time.sleep(60)\n"
        f"Path({str(outlived)!r}).touch()\n"
    )
    redirect = ", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL" if case == "success" else ""
    source = (
        "import os, subprocess, sys, time\n"
        "from pathlib import Path\n"
        f"subprocess.Popen([sys.executable, '-B', '-c', {child!r}]{redirect})\n"
        f"while not Path({str(pidfile)!r}).exists(): time.sleep(0.001)\n"
    )
    if case == "overflow":
        source += "while True: os.write(2, b'x' * 4096)\n"
    elif case == "timeout":
        source += "time.sleep(60)\n"
    real_monotonic = time.monotonic
    give_up = real_monotonic() + 60

    def clock():
        # The deadline passes when the state under test exists, not after a fixed wall time. Slow process
        # start-up therefore cannot expire it early; `give_up` only keeps a broken fixture from hanging.
        ready = case in ("timeout", "leader-exited") and pidfile.exists()
        if ready and case == "leader-exited":
            ready = leader_exited(processes[0])
        return 1000.0 if ready or real_monotonic() > give_up else 0.0

    monkeypatch.setattr(bounded_process, "time", SimpleNamespace(monotonic=clock))
    try:
        # `success` really waits for its leader, so it gets a wait that load cannot exceed.
        budget = ProcessBudget(30 if case == "success" else 0.5, 1000)
        if case == "success":
            assert budget.run(command(source)).returncode == 0
        else:
            expected = ValueError if case == "overflow" else subprocess.TimeoutExpired
            with pytest.raises(expected):
                budget.run(command(source))
        assert processes[0].poll() is not None
        assert pidfile.exists()
        child_pid = int(pidfile.read_text())
        # Give the kernel a moment to report delivery of SIGKILL.
        for _ in range(50):
            try:
                assert_stopped(child_pid)
                break
            except AssertionError:
                time.sleep(0.01)
        else:
            assert_stopped(child_pid)
        assert not outlived.exists()  # killed, not waited for
    finally:
        if pidfile.exists():
            with suppress(ProcessLookupError):
                os.kill(int(pidfile.read_text()), signal.SIGKILL)


def test_expired_budget_does_not_launch(processes):
    budget = ProcessBudget(2, 1000)
    budget.deadline = time.monotonic() - 1
    with pytest.raises(subprocess.TimeoutExpired):
        budget.run(command("raise SystemExit(99)"))
    assert processes == []


def test_child_environment_has_only_explicit_defaults(tmp_path, monkeypatch):
    import json

    banned = ["INTEL_TEST_API_TOKEN", "NODE_OPTIONS", "PYTHONPATH", "LD_PRELOAD", "DYLD_INSERT_LIBRARIES",
              "RUSTC_WRAPPER", "BASH_ENV", "GIT_CONFIG_COUNT", "CODEX_HOME"]
    for name in banned:
        monkeypatch.setenv(name, "fixture-value")
    monkeypatch.setenv("GOTOOLCHAIN", "auto")
    monkeypatch.setenv("LANG", "C")
    # A valid external directory survives; implicit cwd entries do not.
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.pathsep + ".")
    result = ProcessBudget(3, 16384).run(command("import json,os; print(json.dumps(dict(os.environ)))"))
    env = json.loads(result.stdout)
    assert not set(banned) & env.keys()
    assert env["GOTOOLCHAIN"] == "local"
    assert env["LANG"] == "C"
    assert env["HOME"] == os.environ["HOME"]
    assert env["PATH"] == str(tmp_path.resolve())


def test_toolchain_environment_preserves_configuration_and_denies_secrets(monkeypatch):
    import json

    allowed = ["GOPRIVATE", "GOFLAGS", "GOPROXY", "CARGO_NET_OFFLINE", "CARGO_HOME",
               "RUSTUP_HOME", "RUSTUP_TOOLCHAIN", "VIRTUAL_ENV", "CONDA_PREFIX",
               "CPATH", "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH", "LIBRARY_PATH",
               "PKG_CONFIG_PATH", "SDKROOT", "DEVELOPER_DIR", "USER", "LOGNAME", "SHELL"]
    denied = ["CARGO_REGISTRY_TOKEN", "CARGO_REGISTRIES_PRIVATE_TOKEN", "GO_SECRET",
              "RUSTUP_PASSWORD", "CONDA_API_KEY", "go_private_token", "cargo_secret",
              "rustup_password", "conda_api_key", "ld_preload", "dyld_library_path",
              "node_options", "pythonpath", "pythonstartup", "bash_env", "env",
              "git_config_count", "rustc_wrapper", "UNRELATED_SETTING"]
    for name in allowed + denied:
        monkeypatch.setenv(name, "fixture-value")
    monkeypatch.setenv("GOTOOLCHAIN", "auto")
    result = ProcessBudget(3, 32768).run(command("import json,os; print(json.dumps(dict(os.environ)))"))
    assert result.returncode == 0
    env = json.loads(result.stdout)
    assert {name: env.get(name) for name in allowed} == dict.fromkeys(allowed, "fixture-value")
    assert not set(denied) & env.keys()
    assert env["GOTOOLCHAIN"] == "local"
