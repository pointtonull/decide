"""The yes/no screen: keys (Textual's pilot, headless), input and output handling, and the real command on a pty."""

import json
import os
import sys

import pexpect
import pytest
from textual.widgets import Input

from decide import yesno
from decide.common import EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT, write_result
from decide.yesno import YesNoApp, run, split_question

QUESTION = "Is a week enough to try it?"


def app(text=QUESTION, arm=0):
    return YesNoApp(text, arm=arm)


async def press(app, *keys):
    """Run the screen, press the keys, and return what it exited with (None: cancelled, or still open)."""
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.press(*keys)
        await pilot.pause()
    return app.return_value


# ---- keys ----


@pytest.mark.parametrize("key, answer", [("y", "yes"), ("n", "no"), ("Y", "yes"), ("N", "no")])
async def test_one_key_answers(key, answer):
    result = await press(app(), key)
    assert result == {"screen": "yesno", "question": QUESTION, "answer": answer, "note": None}


async def test_depends_with_enter_has_no_note():
    result = await press(app(), "d", "enter")
    assert result["answer"] == "depends"
    assert result["note"] is None


async def test_depends_takes_a_note_and_its_keys_are_text():
    """While the note is open `y`, `n`, `d` and `q` are letters of the note, not answers or a cancel."""
    result = await press(app(), "d", *"yes no, d q", "enter")
    assert result["answer"] == "depends"
    assert result["note"] == "yes no, d q"


async def test_escape_closes_the_note_and_the_question_is_open_again():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("d")
        assert screen.query(Input)
        await pilot.press("escape")
        await pilot.pause()
        assert not screen.query(Input)
        assert screen.return_value is None  # esc went back, it did not cancel
        await pilot.press("n")
        await pilot.pause()
    assert screen.return_value["answer"] == "no"


@pytest.mark.parametrize("keys", [("q",), ("Q",), ("escape",), ("ctrl+c",)])
async def test_cancel_returns_nothing(keys):
    assert await press(app(), *keys) is None


async def test_the_first_answer_is_the_only_one():
    """Two answers before the screen has closed (keys typed ahead, a double tap): the first one stands."""
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_answer("yes")
        screen.action_answer("no")
        await screen.action_depends()
        await pilot.pause()
        assert not screen.query(Input)
    assert screen.return_value["answer"] == "yes"


async def test_keys_are_ignored_until_armed():
    """A stray key from the pane before must not answer: nothing counts before `ready_at`, everything after."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "d", "q", "escape")
        await pilot.pause()
        assert screen.return_value is None
        assert screen.is_running  # not even q or esc cancelled it
        assert not screen.query(Input)
        screen.ready_at = 0  # time passes
        await pilot.press("y")
        await pilot.pause()
    assert screen.return_value["answer"] == "yes"


async def test_ctrl_c_cancels_even_before_it_is_armed():
    """Leaving is always allowed: only answers need the guard."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+c")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value is None


# ---- what the screen shows ----


def test_split_question():
    assert split_question("Why?\n\nBecause.\nReally.\n") == ("Why?", "Because.\nReally.")
    assert split_question("  Only one line  ") == ("Only one line", "")


async def test_context_is_shown_under_the_question():
    screen = app("Ship it?\nThe tests pass.")
    async with screen.run_test(size=(80, 24)):
        assert str(screen.query_one("#question").render()) == "Ship it?"
        assert str(screen.query_one("#context").render()) == "The tests pass."
        await screen.run_action("answer('yes')")
    assert screen.return_value["question"] == "Ship it?"  # the first line, not the context


async def test_a_one_line_question_has_no_context_box():
    screen = app()
    async with screen.run_test(size=(80, 24)):
        assert not screen.query("#context")


# ---- input and output ----


def test_write_result_is_whole_json_and_leaves_no_temp_file(tmp_path):
    out = tmp_path / "answer.json"
    write_result(out, {"answer": "sí", "note": None})
    assert json.loads(out.read_text(encoding="utf-8")) == {"answer": "sí", "note": None}
    assert [p.name for p in tmp_path.iterdir()] == ["answer.json"]


def test_write_result_replaces_a_stale_file(tmp_path):
    out = tmp_path / "answer.json"
    out.write_text("old")
    write_result(out, {"answer": "no"})
    assert json.loads(out.read_text()) == {"answer": "no"}


def test_an_empty_question_is_refused_before_any_screen(tmp_path, capsys):
    question = tmp_path / "q.txt"
    question.write_text(" \n\n")
    assert run([str(question), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "empty" in capsys.readouterr().err


def test_a_missing_question_file_is_refused(tmp_path, capsys):
    assert run([str(tmp_path / "nope.txt"), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err


def test_an_unwritable_output_is_refused_before_asking(tmp_path, capsys):
    question = tmp_path / "q.txt"
    question.write_text(QUESTION)
    assert run([str(question), "-o", str(tmp_path / "missing-folder" / "out.json")]) == EXIT_OUTPUT
    assert "not a writable folder" in capsys.readouterr().err


def test_the_output_option_is_required(tmp_path):
    with pytest.raises(SystemExit) as stop:
        run([str(tmp_path / "q.txt")])
    assert stop.value.code == 2


def test_run_writes_the_answer_and_exits_0(tmp_path, monkeypatch):
    """`run` end to end with the terminal part stubbed: what the app returns is what lands in the file."""
    question = tmp_path / "q.txt"
    question.write_text(QUESTION)
    out = tmp_path / "out.json"
    monkeypatch.setattr(yesno, "reattach_terminal", lambda: None)
    monkeypatch.setattr(YesNoApp, "run", lambda self, **kw: {"screen": "yesno", "answer": "no"})
    assert run([str(question), "-o", str(out)]) == EXIT_ANSWERED
    assert json.loads(out.read_text()) == {"screen": "yesno", "answer": "no"}


def test_run_cancelled_writes_nothing(tmp_path, monkeypatch):
    question = tmp_path / "q.txt"
    question.write_text(QUESTION)
    out = tmp_path / "out.json"
    monkeypatch.setattr(yesno, "reattach_terminal", lambda: None)
    monkeypatch.setattr(YesNoApp, "run", lambda self, **kw: None)
    assert run([str(question), "-o", str(out)]) == EXIT_CANCELLED
    assert not out.exists()


# ---- the real command, on a terminal of its own ----


def spawn(tmp_path, command):
    env = {**os.environ, "DECIDE_ARM": "0.2", "TERM": "xterm-256color"}
    return pexpect.spawn("/bin/sh", ["-c", command], cwd=tmp_path, env=env, dimensions=(24, 80), timeout=20)


def finish(child):
    child.expect(pexpect.EOF)
    child.close()
    return child.exitstatus


def test_real_terminal_with_a_question_file(tmp_path):
    (tmp_path / "q.txt").write_text(f"{QUESTION}\nIt costs one week.\n")
    child = spawn(tmp_path, f"{sys.executable} -m decide.yesno q.txt -o out.json")
    child.expect("Is a week enough")
    child.expect("It costs one week")
    child.expect(pexpect.TIMEOUT, timeout=0.5)  # past the arm delay (0.2 s; the delay itself is tested with the pilot)
    child.send("n")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == {
        "screen": "yesno",
        "question": QUESTION,
        "answer": "no",
        "note": None,
    }


def test_real_terminal_with_the_question_piped_in(tmp_path):
    """stdin is the question, not the keyboard: the screen must take its keys from the terminal."""
    child = spawn(tmp_path, f"printf '%s' '{QUESTION}' | {sys.executable} -m decide.yesno -o out.json")
    child.expect("Is a week enough")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("d")
    child.expect(pexpect.TIMEOUT, timeout=0.3)
    child.send("on the budget\r")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == {
        "screen": "yesno",
        "question": QUESTION,
        "answer": "depends",
        "note": "on the budget",
    }


def test_real_terminal_cancel_writes_nothing_and_exits_1(tmp_path):
    child = spawn(tmp_path, f"printf '%s' '{QUESTION}' | {sys.executable} -m decide.yesno -o out.json")
    child.expect("Is a week enough")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()
