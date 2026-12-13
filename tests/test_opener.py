"""`decide-open` (ADR 0011): a screen in a pane, and the screen's exit status back out of it.

A fake opener stands in for the person's split helper: a command that takes the shell line as its last argument and
returns when that line is over. `RUNS` is the plainest one; the others misbehave the way real helpers do (keeping a
pane open, starting with nothing of the caller's environment, never running the line)."""

import json
import os
import shlex
import subprocess
import sys

import pexpect
import pytest

from decide import opener
from decide.common import EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT

RUNS = "sh -c 'eval \"$1\"' _"
NEVER_RUNS = "true"  # the pane was closed before the line ran


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    """No look at the real keyboard, and short waits."""
    monkeypatch.setattr(opener, "idle_seconds", lambda: 0.0)
    monkeypatch.setattr(opener, "POLL", 0.02)
    monkeypatch.setattr(opener, "GRACE", 0.3)
    monkeypatch.delenv("DECIDE_SPLIT", raising=False)
    monkeypatch.delenv("DECIDE_AWAY_AFTER", raising=False)


def go(*command, split=RUNS, flags=()):
    return opener.run(["--split", split, *flags, "--", *command])


def sh(script, *args):
    return ["sh", "-c", script, "_", *args]


# ---- the exit status ----


@pytest.mark.parametrize("status", [EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT, 127])
def test_the_screens_exit_status_comes_out(status):
    assert go(*sh(f"exit {status}")) == status


def test_the_screen_writes_its_answer_where_it_was_told(tmp_path):
    assert go(*sh('echo yes > "$1"', str(tmp_path / "answer.txt"))) == EXIT_ANSWERED
    assert (tmp_path / "answer.txt").read_text() == "yes\n"


def test_a_pane_closed_without_a_status_is_a_cancel():
    assert go("true", split=NEVER_RUNS) == EXIT_CANCELLED


def test_a_status_ends_the_wait_and_the_opener_that_would_not_return(tmp_path):
    """A helper that keeps its pane after the line (as one does for a failed command) is ended once the status is in."""
    pids = tmp_path / "pid"
    keeps_the_pane = f"sh -c 'echo $$ > {shlex.quote(str(pids))}; eval \"$1\"; exec sleep 60' _"
    assert go(*sh("exit 1"), split=keeps_the_pane) == EXIT_CANCELLED
    pid = int(pids.read_text())
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)


# ---- no pane ----


def test_no_opener_is_exit_3_and_says_what_to_set(capsys):
    assert opener.run(["--", "true"]) == EXIT_OUTPUT
    assert "DECIDE_SPLIT" in capsys.readouterr().err


def test_the_opener_comes_from_decide_split(monkeypatch, tmp_path):
    monkeypatch.setenv("DECIDE_SPLIT", RUNS)
    assert opener.run(["--", *sh('echo $1 > "$2"', "from-env", str(tmp_path / "out"))]) == EXIT_ANSWERED
    assert (tmp_path / "out").read_text() == "from-env\n"


def test_an_opener_that_fails_without_a_status_is_exit_3(capsys):
    assert go("true", split="sh -c 'exit 5' _") == EXIT_OUTPUT
    assert "failed with exit 5" in capsys.readouterr().err


def test_an_opener_that_is_not_there_is_exit_3(capsys):
    assert go("true", split="no-such-split-helper-decide") == EXIT_OUTPUT
    assert "cannot run" in capsys.readouterr().err


def test_a_status_wins_over_the_openers_own_failure():
    """The helper returned non-zero after the line ran (its terminal went away): the screen's status is what counts."""
    assert go(*sh("exit 0"), split="sh -c 'eval \"$1\"; exit 9' _") == EXIT_ANSWERED


# ---- the person is away ----


def test_an_idle_person_gets_no_pane(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(opener, "idle_seconds", lambda: 400.0)
    assert go("touch", "ran") == EXIT_OUTPUT
    assert "away" in capsys.readouterr().err
    assert not (tmp_path / "ran").exists()


def test_a_person_just_back_gets_one(monkeypatch):
    monkeypatch.setattr(opener, "idle_seconds", lambda: 299.0)
    assert go(*sh("exit 0")) == EXIT_ANSWERED


def test_away_after_is_set_by_flag_or_environment(monkeypatch):
    monkeypatch.setattr(opener, "idle_seconds", lambda: 40.0)
    assert go(*sh("exit 0")) == EXIT_ANSWERED  # 40 s idle is under the default 300
    assert go(*sh("exit 0"), flags=["--away-after", "30"]) == EXIT_OUTPUT
    assert go(*sh("exit 0"), flags=["--away-after", "50"]) == EXIT_ANSWERED
    monkeypatch.setenv("DECIDE_AWAY_AFTER", "30")
    assert go(*sh("exit 0")) == EXIT_OUTPUT
    assert go(*sh("exit 0"), flags=["--away-after", "inf"]) == EXIT_ANSWERED  # the flag wins over the environment


def test_an_away_after_that_is_not_a_number_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as exit_:
        opener.run(["--split", RUNS, "--away-after", "soon", "--", "true"])
    assert exit_.value.code == 2
    assert "soon" in capsys.readouterr().err


def test_an_unknown_idle_time_does_not_count_as_away(monkeypatch):
    monkeypatch.setattr(opener, "idle_seconds", lambda: None)
    assert go(*sh("exit 0")) == EXIT_ANSWERED


REAL_IDLE_SECONDS = opener.idle_seconds  # the autouse fixture replaces it on the module, not here
IOREG = '    | |   "HIDIdleTime" = 2500000000\n    | |   "HIDParameters" = {}\n'


def ioreg_says(monkeypatch, stdout):
    monkeypatch.setattr(opener.subprocess, "run", lambda args, **_: subprocess.CompletedProcess(args, 0, stdout, ""))


def test_idle_seconds_reads_the_hid_idle_time(monkeypatch):
    ioreg_says(monkeypatch, IOREG)
    assert REAL_IDLE_SECONDS() == 2.5


def test_idle_seconds_is_none_when_ioreg_says_nothing(monkeypatch):
    ioreg_says(monkeypatch, "nothing")
    assert REAL_IDLE_SECONDS() is None


def test_idle_seconds_is_none_when_there_is_no_ioreg(monkeypatch):
    def missing(args, **_):
        raise FileNotFoundError(args[0])

    monkeypatch.setattr(opener.subprocess, "run", missing)
    assert REAL_IDLE_SECONDS() is None


# ---- what the new pane inherits ----


def test_the_callers_path_reaches_a_pane_that_starts_with_nothing(monkeypatch, tmp_path):
    """A new pane starts from the app's environment: `decide-yesno` is on PATH only under `uv run`."""
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    tool = bin_ / "decide-fake-screen"
    tool.write_text('#!/bin/sh\necho found > "$1"\n')
    tool.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    assert go("decide-fake-screen", str(tmp_path / "out"), split="env -i /bin/sh -c 'eval \"$1\"' _") == EXIT_ANSWERED
    assert (tmp_path / "out").read_text() == "found\n"


def test_the_panes_variables_are_the_callers_few_and_not_the_rest(monkeypatch, tmp_path):
    monkeypatch.setenv("DECIDE_ARM", "0.3")
    monkeypatch.setenv("EDITOR", 'vi -c "set x"')
    monkeypatch.setenv("SECRET_TOKEN", "hunter2")
    monkeypatch.setenv("BAD-NAME", "x")
    script = 'echo "$DECIDE_ARM|$EDITOR|${SECRET_TOKEN-unset}" > "$1"'
    assert go(*sh(script, str(tmp_path / "out")), split="env -i /bin/sh -c 'eval \"$1\"' _") == EXIT_ANSWERED
    assert (tmp_path / "out").read_text() == '0.3|vi -c "set x"|unset\n'


def test_the_pane_starts_in_the_callers_folder(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert go("touch", "here", split="sh -c 'cd / && eval \"$1\"' _") == EXIT_ANSWERED
    assert (tmp_path / "here").exists()


def test_a_folder_that_is_gone_is_status_3_and_the_script_still_ends_cleanly(tmp_path):
    """The script must not exit before it writes the status: a helper keeps the pane of a failed command open."""
    rc, ran = tmp_path / "rc", tmp_path / "ran"
    script = tmp_path / "run.sh"
    script.write_text(opener.script_text(["touch", str(ran)], rc, {}, tmp_path / "gone"))
    assert subprocess.run(["/bin/sh", str(script)]).returncode == 0
    assert rc.read_text() == "3\n"
    assert not ran.exists()


def test_arguments_reach_the_screen_whole(tmp_path):
    awkward = "a b 'c' \"d\" $HOME `x` ; &"
    out = tmp_path / "out"
    assert go(*sh('printf %s "$1" > "$2"', awkward, str(out))) == EXIT_ANSWERED
    assert out.read_text() == awkward


def test_no_rc_file_is_left_behind(tmp_path, monkeypatch):
    monkeypatch.setattr(opener.tempfile, "tempdir", str(tmp_path))
    assert go(*sh("exit 0")) == EXIT_ANSWERED
    assert list(tmp_path.iterdir()) == []


# ---- the real command, with a real screen on a terminal of its own ----


def spawn(tmp_path, *screen, split=RUNS):
    """`python -m decide.opener` on a pty; the fake opener's line inherits it, so the screen has a terminal, as it has
    in a pane."""
    env = {**os.environ, "DECIDE_ARM": "0.2", "TERM": "xterm-256color"}
    return pexpect.spawn(
        sys.executable,
        ["-m", "decide.opener", "--split", split, "--away-after", "inf", "--", sys.executable, "-m", *screen],
        cwd=tmp_path,
        env=env,
        dimensions=(24, 80),
        timeout=20,
    )


def finish(child):
    child.expect(pexpect.EOF)
    child.close()
    return child.exitstatus


def test_a_real_screen_answers_through_the_pane(tmp_path):
    (tmp_path / "q.txt").write_text("Is a week enough?\nIt costs one week.\n")
    child = spawn(tmp_path, "decide.yesno", "q.txt", "--output", "out.json")
    child.expect("Is a week enough")
    child.expect(pexpect.TIMEOUT, timeout=0.5)  # past the arm delay
    child.send("y")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text())["answer"] == "yes"


def test_a_real_screen_cancelled_exits_1_and_writes_nothing(tmp_path):
    (tmp_path / "q.txt").write_text("Is a week enough?\n")
    child = spawn(tmp_path, "decide.yesno", "q.txt", "--output", "out.json")
    child.expect("Is a week enough")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()


def test_a_real_screen_with_unusable_input_exits_2(tmp_path):
    (tmp_path / "q.txt").write_text("Which one?\n- only one\n")
    child = spawn(tmp_path, "decide.choose", "q.txt", "--output", "out.json")
    assert finish(child) == EXIT_INPUT
    assert not (tmp_path / "out.json").exists()
