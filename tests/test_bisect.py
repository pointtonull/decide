"""The bisect screen, halving mode: keys (Textual's pilot, headless), the halves, reading the options, input and output,
and the real command on a pty."""

import json
import os
import sys

import pexpect
import pytest

from decide import bisect, common
from decide.bisect import HalvingApp, halves, run, steps_to_go
from decide.common import EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT

QUESTION = "Which name?"
NAMES = ["Aurora", "Borealis", "Cirrus", "Drift", "Ember", "Flint", "Grove", "Haze"]
TEXT = QUESTION + "\n" + "".join(f"- {name}\n" for name in NAMES)


def app(options=NAMES, context="", arm=0):
    return HalvingApp(QUESTION, context, options, arm=arm)


def result(answer, *steps):
    return {"screen": "bisect", "mode": "halving", "question": QUESTION, "answer": answer, "steps": list(steps)}


def step(kept, dropped):
    return {"kept": kept, "dropped": dropped}


async def press(app, *keys):
    """Run the screen, press the keys, and return what it exited with (None: cancelled, or still open)."""
    async with app.run_test(size=(80, 24)) as pilot:
        await pilot.press(*keys)
        await pilot.pause()
    return app.return_value


def shown(screen, selector):
    return str(screen.query_one(selector).render())


# ---- the halves ----


def test_the_first_half_has_the_extra_option():
    assert halves([1, 2, 3, 4]) == ([1, 2], [3, 4])
    assert halves([1, 2, 3, 4, 5]) == ([1, 2, 3], [4, 5])
    assert halves([1, 2]) == ([1], [2])
    assert halves([1, 2, 3]) == ([1, 2], [3])


@pytest.mark.parametrize("count, steps", [(2, 1), (3, 2), (4, 2), (5, 3), (8, 3), (9, 4), (1000, 10)])
def test_steps_to_go(count, steps):
    assert steps_to_go(count) == steps


def test_steps_to_go_is_the_worst_case_of_always_keeping_the_larger_half():
    for count in range(2, 130):
        options, steps = list(range(count)), 0
        while len(options) > 1:
            options = halves(options)[0]
            steps += 1
        assert steps == steps_to_go(count), count


# ---- keys ----


async def test_keeping_halves_down_to_one():
    """8 names: keep the second half, then the first, then the second of two."""
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")
        await pilot.pause()
        assert screen.remaining == ["Ember", "Flint", "Grove", "Haze"]
        await pilot.press("a")
        await pilot.pause()
        assert screen.remaining == ["Ember", "Flint"]
        assert screen.is_running
        await pilot.press("b")
        await pilot.pause()
    assert screen.return_value == result(
        ["Flint"],
        step("second", ["Aurora", "Borealis", "Cirrus", "Drift"]),
        step("first", ["Grove", "Haze"]),
        step("second", ["Ember"]),
    )


@pytest.mark.parametrize(
    "key, kept, dropped",
    [
        ("a", "Aurora", "Borealis"),
        ("A", "Aurora", "Borealis"),
        ("b", "Borealis", "Aurora"),
        ("B", "Borealis", "Aurora"),
    ],
)
async def test_two_options_end_at_the_first_key(key, kept, dropped):
    side = "first" if kept == "Aurora" else "second"
    assert await press(app(["Aurora", "Borealis"]), key) == result([kept], step(side, [dropped]))


async def test_an_odd_count_keeps_the_larger_first_half_or_the_smaller_second():
    screen = app(NAMES[:5])
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")
        await pilot.pause()
        assert screen.remaining == ["Drift", "Ember"]
    screen = app(NAMES[:5])
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a")
        await pilot.pause()
        assert screen.remaining == ["Aurora", "Borealis", "Cirrus"]


async def test_a_long_list_takes_as_many_steps_as_steps_to_go_says():
    options = [f"option {n}" for n in range(1, 101)]
    assert await press(app(options), *"a" * 7) == result(
        ["option 1"],
        step("first", options[50:]),
        step("first", options[25:50]),
        step("first", options[13:25]),
        step("first", options[7:13]),
        step("first", options[4:7]),
        step("first", options[2:4]),
        step("first", ["option 2"]),
    )
    answer = (await press(app(options), *"b" * 7))["answer"]
    assert answer == ["option 100"]


async def test_stop_keeps_what_is_left_as_a_shortlist():
    assert await press(app(), "a", "s") == result(NAMES[:4], step("first", NAMES[4:]))
    assert await press(app(), "S") == result(NAMES)  # stopping at once drops nothing


async def test_undo_takes_the_last_step_back():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("u")
        await pilot.pause()
        assert screen.remaining == NAMES  # nothing to undo yet
        await pilot.press("a", "b")
        await pilot.pause()
        assert screen.remaining == ["Cirrus", "Drift"]
        await pilot.press("U")
        await pilot.pause()
        assert screen.remaining == NAMES[:4]
        assert len(screen.history) == 1
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == result(NAMES[:4], step("first", NAMES[4:]))  # the undone step is not there


async def test_undo_all_the_way_back_shows_the_whole_list_again():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "u", "u")
        await pilot.pause()
        assert screen.remaining == NAMES
        assert screen.history == []
        assert shown(screen, "#status") == "8 options left, 3 steps at most"


async def test_e_is_left_free():
    """`e` is for the editor key that every screen is to get: it must do nothing here, so adding it moves no key."""
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e", "E", "c", "z", "1")
        await pilot.pause()
        assert screen.is_running
        assert screen.remaining == NAMES


@pytest.mark.parametrize("keys", [("q",), ("Q",), ("escape",), ("ctrl+c",), ("a", "q"), ("a", "escape")])
async def test_cancel_returns_nothing(keys):
    assert await press(app(), *keys) is None


def count_exits(screen):
    """The results the screen exits with, in order: `exit` is replaced by a recorder that still exits."""
    exits, real_exit = [], screen.exit
    screen.exit = lambda result=None, **kwargs: (exits.append(result), real_exit(result))[0]
    return exits


async def test_the_first_ending_is_the_only_one():
    """Keys typed ahead, a double tap: once the answer is given nothing else counts before the screen has closed."""
    screen = app(["Aurora", "Borealis"])
    exits = count_exits(screen)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_keep("first")
        screen.action_keep("first")
        screen.action_keep("second")
        screen.action_stop()
        screen.action_undo()
        screen.action_back()
        await pilot.pause()
    assert exits == [result(["Aurora"], step("first", ["Borealis"]))]
    assert screen.return_value == exits[0]
    assert screen.remaining == ["Aurora"]


async def test_a_stop_is_the_only_ending_too():
    screen = app()
    exits = count_exits(screen)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_keep("first")
        screen.action_stop()
        screen.action_stop()
        screen.action_keep("second")
        screen.action_undo()
        screen.action_back()
        await pilot.pause()
    assert exits == [result(NAMES[:4], step("first", NAMES[4:]))]
    assert screen.remaining == NAMES[:4]
    assert len(screen.history) == 1


async def test_keys_are_ignored_until_armed():
    """A stray key from the pane before must not answer: nothing counts before `ready_at`, everything after."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "u", "s", "q", "escape")
        await pilot.pause()
        assert screen.return_value is None
        assert screen.is_running  # not even q or esc cancelled it
        assert screen.remaining == NAMES
        screen.ready_at = 0  # time passes
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == result(NAMES)


async def test_ctrl_c_cancels_even_before_it_is_armed():
    """Leaving is always allowed: only answers need the guard."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+c")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value is None


async def test_the_keys_are_guarded_again_after_every_step():
    """A double tap, or a key typed while the new halves are being read, must not drop a second half."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("a")
        await pilot.pause()
        assert screen.remaining == NAMES[:4]
        for key in "buBs":  # each one too soon: the clock was started again by the step
            await pilot.press(key)
            await pilot.pause()
            assert screen.remaining == NAMES[:4], key
            assert len(screen.history) == 1, key
            assert screen.is_running, key
        screen.ready_at = 0
        await pilot.press("b")
        await pilot.pause()
        assert screen.remaining == ["Cirrus", "Drift"]


async def test_undo_starts_the_clock_again():
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("a")
        screen.ready_at = 0
        await pilot.press("b")
        screen.ready_at = 0
        await pilot.press("u")
        await pilot.pause()
        assert screen.remaining == NAMES[:4]
        await pilot.press("u")  # too soon after the first undo
        await pilot.pause()
        assert screen.remaining == NAMES[:4]


# ---- what the screen shows ----


async def test_the_halves_are_shown():
    screen = app(context="Four of us vote.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == QUESTION
        assert shown(screen, "#context") == "Four of us vote."
        assert shown(screen, "#status") == "8 options left, 3 steps at most"
        assert shown(screen, "#first") == "a  keep these 4\n      Aurora\n      Borealis\n      Cirrus\n      Drift"
        assert shown(screen, "#second") == "b  keep these 4\n      Ember\n      Flint\n      Grove\n      Haze"
        assert shown(screen, "#keys").split() == [
            "a",
            "keep",
            "first",
            "b",
            "keep",
            "second",
            "s",
            "stop",
            "here",
            "q",
            "cancel",
        ]
        await pilot.press("b")
        await pilot.pause()
        assert shown(screen, "#status") == "4 options left, 2 steps at most"
        assert shown(screen, "#first") == "a  keep these 2\n      Ember\n      Flint"
        assert shown(screen, "#second") == "b  keep these 2\n      Grove\n      Haze"
        assert "u undo" in " ".join(shown(screen, "#keys").split())


async def test_the_undo_key_shows_only_when_there_is_a_step_to_undo():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert "undo" not in shown(screen, "#keys")
        await pilot.press("a")
        await pilot.pause()
        assert "undo" in shown(screen, "#keys")
        await pilot.press("u")
        await pilot.pause()
        assert "undo" not in shown(screen, "#keys")


async def test_a_half_of_one_and_a_last_step_are_said_plainly():
    screen = app(NAMES[:3])
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#status") == "3 options left, 2 steps at most"
        assert shown(screen, "#first") == "a  keep these 2\n      Aurora\n      Borealis"
        assert shown(screen, "#second") == "b  keep this one\n      Cirrus"
        await pilot.press("a")
        await pilot.pause()
        assert shown(screen, "#status") == "2 options left, 1 step at most"


async def test_no_context_box_without_context():
    screen = app()
    async with screen.run_test(size=(80, 24)):
        assert not screen.query("#context")


async def test_brackets_are_shown_as_written():
    """`[b]`, `[d]` and `[i]` are Textual markup: a question about keys or types must not lose them."""
    screen = HalvingApp("Is [b] better than [e]?", "keys [d] and list[int]", ["[i] first", "[u] second"], arm=0)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] better than [e]?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#first") == "a  keep this one\n      [i] first"
        assert shown(screen, "#second") == "b  keep this one\n      [u] second"


async def test_a_long_list_scrolls_and_each_step_starts_at_the_top():
    """40 options do not fit 80x24: the keys stay on screen, say the list scrolls, and a step shows its halves from the
    top, not from where the last list had been scrolled to."""
    options = [f"option {n}" for n in range(1, 41)]
    screen = app(options, context="Some context.\nOn two lines.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        card, keys = screen.query_one("#card"), screen.query_one("#keys")
        assert card.max_scroll_y > 0
        assert keys.region.bottom <= 24
        assert "scroll" in str(keys.render())
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y > 0
        await pilot.press("b")
        await pilot.pause()
        assert screen.remaining == options[20:]
        assert card.scroll_y == 0
        assert "scroll" in str(keys.render())


async def test_a_short_list_does_not_say_scroll():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert "scroll" not in shown(screen, "#keys")


async def test_scrolling_down_to_the_end_does_not_change_the_options():
    options = [f"option {n}" for n in range(1, 41)]
    screen = app(options)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        await pilot.press("down", "pagedown", "end", "home")
        await pilot.pause()
        assert screen.remaining == options
        assert screen.is_running


# ---- reading the options ----


def test_the_options_are_read_as_for_choose_with_no_cap():
    text = "Which name?\nFour vote.\n- Aurora\n* Borealis\n+   Cirrus,  at dusk \n" + "".join(
        f"- name {n}\n" for n in range(100)
    )
    question, context, options = common.parse_options(text)
    assert (question, context) == ("Which name?", "Four vote.")
    assert options[:3] == ["Aurora", "Borealis", "Cirrus, at dusk"]
    assert len(options) == 103


# ---- input and output ----


def write(tmp_path, text=TEXT):
    path = tmp_path / "q.txt"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "text, why",
    [
        ("Which?\n- only one", "1 option: a choice needs two or more"),
        ("Which?\nno bullets at all", "0 options"),
        ("Which?\n- here\n-\n- there", "option 2 is empty"),
        ("Which?\n- here\n- there\n- here", "'here' is there twice"),
        ("- here\n- there", "the first line is the question"),
    ],
)
def test_a_text_that_is_no_list_is_refused_before_any_screen(tmp_path, capsys, text, why):
    assert run([str(write(tmp_path, text)), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert why in capsys.readouterr().err


def test_an_empty_text_is_refused(tmp_path, capsys):
    assert run([str(write(tmp_path, " \n\n")), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "empty" in capsys.readouterr().err


def test_a_missing_file_is_refused(tmp_path, capsys):
    assert run([str(tmp_path / "nope.txt"), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err


def test_an_unwritable_output_is_refused_before_asking(tmp_path, capsys):
    assert run([str(write(tmp_path)), "-o", str(tmp_path / "missing-folder" / "out.json")]) == EXIT_OUTPUT
    assert "not a writable folder" in capsys.readouterr().err


def test_the_output_option_is_required(tmp_path):
    with pytest.raises(SystemExit) as stop:
        run([str(write(tmp_path))])
    assert stop.value.code == 2


def test_more_than_24_options_are_fine(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(HalvingApp, "run", lambda self, **kw: seen.append(self.remaining) or None)
    text = "Which?\n" + "".join(f"- name {n}\n" for n in range(60))
    assert run([str(write(tmp_path, text)), "-o", str(tmp_path / "out.json")]) == EXIT_CANCELLED
    assert len(seen[0]) == 60


def test_run_writes_the_answer_and_exits_0(tmp_path, monkeypatch):
    """`run` end to end with the terminal part stubbed: what the app returns is what lands in the file."""
    out = tmp_path / "out.json"
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(HalvingApp, "run", lambda self, **kw: result(self.remaining[:1]))
    assert run([str(write(tmp_path)), "-o", str(out)]) == EXIT_ANSWERED
    assert json.loads(out.read_text()) == result(["Aurora"])


def test_run_cancelled_writes_nothing(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(HalvingApp, "run", lambda self, **kw: None)
    assert run([str(write(tmp_path)), "-o", str(out)]) == EXIT_CANCELLED
    assert not out.exists()


# ---- the real command, on a terminal of its own ----


def spawn(tmp_path, command):
    env = {**os.environ, "DECIDE_ARM": "0.2", "TERM": "xterm-256color"}
    return pexpect.spawn("/bin/sh", ["-c", command], cwd=tmp_path, env=env, dimensions=(24, 80), timeout=20)


def finish(child):
    child.expect(pexpect.EOF)
    child.close()
    return child.exitstatus


def wait_past_the_arm_delay(child):
    child.expect(pexpect.TIMEOUT, timeout=0.5)  # the delay is 0.2 s here (and tested with the pilot)


def test_real_terminal_halves_down_to_one(tmp_path):
    """Each key waits out the delay that follows a step, or it would be dropped and the run would time out."""
    write(tmp_path, f"{QUESTION}\nFour of us vote.\n" + TEXT.split("\n", 1)[1])
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect q.txt -o out.json")
    child.expect("Which name")
    child.expect("Four of us vote")
    child.expect("8 options left")
    wait_past_the_arm_delay(child)
    child.send("b")
    child.expect("4 options left")
    wait_past_the_arm_delay(child)
    child.send("a")
    child.expect("2 options left")
    wait_past_the_arm_delay(child)
    child.send("b")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == result(
        ["Flint"],
        step("second", NAMES[:4]),
        step("first", NAMES[6:]),
        step("second", ["Ember"]),
    )


def test_real_terminal_a_double_tap_drops_one_half_only(tmp_path):
    write(tmp_path)
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect q.txt -o out.json")
    child.expect("8 options left")
    wait_past_the_arm_delay(child)
    child.send("aa")  # both keys arrive at once: the second falls inside the delay after the first
    child.expect("4 options left")
    wait_past_the_arm_delay(child)
    child.send("s")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == result(NAMES[:4], step("first", NAMES[4:]))


def test_real_terminal_with_the_options_piped_in(tmp_path):
    """stdin is the text, not the keyboard: the screen must take its keys from the terminal."""
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- Aurora\\n- Borealis\\n- Cirrus\\n' | {sys.executable} -m decide.bisect -o out.json",
    )
    child.expect("Which name")
    wait_past_the_arm_delay(child)
    child.send("b")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text())["answer"] == ["Cirrus"]


def test_real_terminal_with_a_long_list_scrolls_and_stops(tmp_path):
    write(tmp_path, "Which one?\n" + "".join(f"- place {n}\n" for n in range(1, 61)))
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect q.txt -o out.json")
    child.expect("Which one")
    child.expect("scroll")
    wait_past_the_arm_delay(child)
    child.send("b")
    child.expect("30 options left")
    wait_past_the_arm_delay(child)
    child.send("s")
    assert finish(child) == EXIT_ANSWERED
    answer = json.loads((tmp_path / "out.json").read_text())["answer"]
    assert answer == [f"place {n}" for n in range(31, 61)]


def test_real_terminal_cancel_writes_nothing_and_exits_1(tmp_path):
    write(tmp_path)
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect q.txt -o out.json")
    child.expect("Which name")
    wait_past_the_arm_delay(child)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()
