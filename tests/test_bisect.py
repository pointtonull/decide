"""The bisect screen: keys (Textual's pilot, headless), the halves, reading the options, input and output, and the real
command on a pty. The halving mode comes first; the threshold mode (`--mode threshold`) is from "the threshold mode"
on."""

import json
import os
import random
import sys

import pexpect
import pytest

from decide import bisect, common
from decide.bisect import ORDER, HalvingApp, ThresholdApp, asks_to_go, halves, parse_args, probe, run, steps_to_go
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


def editing(screen, *replies):
    """Make the editor answer with `replies` in turn (None: it failed); returns the texts it was given."""
    given, left = [], list(replies)

    def edit_text(text, name="text.md"):
        given.append((text, name))
        return left.pop(0)

    screen.edit_text = edit_text
    return given


def listing(question, context, options):
    """The text the editor holds, or answers with: the question, the context, the options as bullets."""
    return common.join_options(question, context, options)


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


async def test_other_keys_do_nothing():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("c", "z", "1", "y", "n")
        await pilot.pause()
        assert screen.is_running
        assert screen.remaining == NAMES


# ---- the e key, halving ----


async def test_e_edits_what_is_left_and_the_screen_halves_the_edited_list():
    screen = app(context="Four of us vote.")
    given = editing(screen, listing("Which name now?", "Four of us vote.", ["Ember", "Flynt", "Grove", "Haze", "Iris"]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")  # the first half is dropped
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Which name now?"
        assert shown(screen, "#context") == "Four of us vote."
        assert shown(screen, "#status") == "5 options left, 3 steps at most"
        assert shown(screen, "#first") == "a  keep these 3\n      Ember\n      Flynt\n      Grove"
        assert shown(screen, "#second") == "b  keep these 2\n      Haze\n      Iris"
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("s")
        await pilot.pause()
    # the editor was given the options still standing: what was dropped is not there to be edited
    assert given == [(listing(QUESTION, "Four of us vote.", NAMES[4:]), "options.md")]
    assert screen.return_value == {
        "screen": "bisect",
        "mode": "halving",
        "question": "Which name now?",
        "answer": ["Ember", "Flynt", "Grove"],
        # the step before the edit stays in the record; the one after it is added
        "steps": [step("second", NAMES[:4]), step("first", ["Haze", "Iris"])],
    }


async def test_after_an_edit_of_the_options_undo_goes_back_no_further_than_the_edit():
    screen = app()
    editing(screen, listing(QUESTION, "", ["Ember", "Flynt", "Grove", "Haze"]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert screen.history == []
        assert "undo" not in shown(screen, "#keys")
        await pilot.press("u")
        await pilot.pause()
        assert screen.remaining == ["Ember", "Flynt", "Grove", "Haze"]
        await pilot.press("a")  # a step after the edit can be undone
        await pilot.pause()
        assert screen.remaining == ["Ember", "Flynt"]
        await pilot.press("u")
        await pilot.pause()
        assert screen.remaining == ["Ember", "Flynt", "Grove", "Haze"]
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value["steps"] == [step("second", NAMES[:4])]


async def test_a_reworded_question_keeps_the_steps_and_undo():
    screen = app()
    editing(screen, listing("Which name, really?", "", NAMES[4:]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Which name, really?"
        assert len(screen.history) == 1
        assert "undo" in shown(screen, "#keys")
        await pilot.press("u")
        await pilot.pause()
        assert screen.remaining == NAMES
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value["question"] == "Which name, really?"
    assert screen.return_value["steps"] == []


async def test_e_shows_brackets_as_written():
    screen = app()
    editing(screen, "Is [b] better than [e]?\n\nkeys [d] and list[int]\n\n- [i] first\n- [u] second\n- plain")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] better than [e]?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#first") == "a  keep these 2\n      [i] first\n      [u] second"
        await pilot.press("a", "s")
        await pilot.pause()
    assert screen.return_value["answer"] == ["[i] first", "[u] second"]


@pytest.mark.parametrize(
    "reply, said",
    [
        (None, None),  # the editor failed or was left with :cq: it says so itself
        (f"{QUESTION}\n- Ember", "1 option"),
        (f"{QUESTION}\n- Ember\n- Ember", "there twice"),
        (f"{QUESTION}\n- Ember\n-\n- Flint", "option 2 is empty"),
        ("- Ember\n- Flint", "first line is the question"),
        ("  \n", "empty"),
        (f"{QUESTION}\n\n*  Ember \n+ Flint\n- Grove\n- Haze\n\n", None),  # nothing changed but white space
    ],
)
async def test_e_keeps_the_screen_and_its_steps_when_nothing_usable_came_back(reply, said):
    screen = app()
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("b")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert screen.remaining == NAMES[4:]
        assert len(screen.history) == 1
        assert shown(screen, "#question") == QUESTION
        notices = [note.message for note in screen._notifications]
        assert bool(notices) == bool(said) and (said is None or said in notices[0])
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == result(NAMES[4:], step("second", NAMES[:4]))


async def test_e_on_a_long_list_scrolls_and_the_keys_line_is_true():
    """The card is built again: it needs the focus for up and down, and the keys line must say `scroll` again."""
    screen = app()
    editing(screen, listing(QUESTION, "", [f"place {n}" for n in range(1, 61)]), listing(QUESTION, "", NAMES[:3]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        card = screen.query_one("#card")
        assert card.max_scroll_y > 0
        assert "scroll" in shown(screen, "#keys")
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y
        await pilot.press("e")
        await pilot.pause()
        assert "scroll" not in shown(screen, "#keys")


async def test_e_does_nothing_before_the_screen_is_armed_or_after_the_ending():
    screen = app(arm=3600)
    given = editing(screen, "never used")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert given == []
        screen.ready_at = 0
        screen.finish()
        await screen.action_edit()  # the screen is closing
    assert given == []
    assert screen.return_value["answer"] == NAMES


@pytest.mark.parametrize("reply", [None, listing(QUESTION, "", ["Ember", "Flynt", "Grove"])])
async def test_the_keys_are_ignored_again_after_the_editor_closes(reply):
    """The editor's last keys (`:wq` and its enter, a half typed ahead) must not drop half the list."""
    screen = app(arm=3600)
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0  # the opening delay is over
        await pilot.press("e")
        await pilot.pause()
        assert not screen.armed
        await pilot.press("a", "b", "s", "q", "escape")
        await pilot.pause()
        assert screen.is_running and screen.return_value is None
        screen.ready_at = 0  # time passes
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value["answer"] == (["Ember", "Flynt", "Grove"] if reply else NAMES)
    assert screen.return_value["steps"] == []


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
            "e",
            "edit",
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


def spawn(tmp_path, command, **extra):
    env = {**os.environ, "DECIDE_ARM": "0.2", "TERM": "xterm-256color", **extra}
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


FAKE_EDITOR = """#!/bin/sh
cp "$1" seen.txt
basename "$1" > name.txt
if [ -t 0 ]; then touch has-a-terminal; fi
printf '%s\\n- Eclipse\\n' "$(cat "$1")" > "$1"
sleep 0.5
"""


def fake_editor(tmp_path):
    """An editor that adds one more option at the end of the text, takes half a second, and notes what it was given:
    the text, the file's name, and whether it had a terminal."""
    editor = tmp_path / "editor.sh"
    editor.write_text(FAKE_EDITOR)
    editor.chmod(0o755)
    return str(editor)


def test_real_terminal_e_edits_the_options_and_the_editor_keys_do_not_keep_a_half(tmp_path):
    """The editor gets the pane (with a keyboard: the options came in on a pipe), and a key typed while it runs or right
    after it closes drops nothing: only one after the arm delay does, on the edited list."""
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- Aurora\\n- Borealis\\n- Cirrus\\n- Drift\\n' | {sys.executable} -m decide.bisect -o out.json",
        DECIDE_ARM="0.5",
        VISUAL=fake_editor(tmp_path),
    )
    child.expect("4 options left")
    child.expect(pexpect.TIMEOUT, timeout=0.8)  # past the arm delay
    child.send("e")
    child.expect(pexpect.TIMEOUT, timeout=0.2)  # the editor is running now (it takes half a second)
    child.send("b")  # typed into the editor's last moments
    child.expect("5 options left")  # the screen is back with the edited list
    child.send("b")  # typed right after it closed
    child.expect(pexpect.TIMEOUT, timeout=1.0)
    assert child.isalive()  # nothing dropped
    child.send("a")  # the first three of five
    child.expect("3 options left")
    child.expect(pexpect.TIMEOUT, timeout=0.8)
    child.send("s")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == result(
        ["Aurora", "Borealis", "Cirrus"], step("first", ["Drift", "Eclipse"])
    )
    assert (tmp_path / "seen.txt").read_text() == f"{QUESTION}\n\n- Aurora\n- Borealis\n- Cirrus\n- Drift"
    assert (tmp_path / "name.txt").read_text().strip() == "options.md"
    assert (tmp_path / "has-a-terminal").exists()


# ---- the threshold mode: the search ----

WAIT = "Is the wait acceptable?"
# Yes at the top, no at the bottom. With 8 points the first question is at index 3, "2 weeks".
SCALE = ["1 day", "3 days", "1 week", "2 weeks", "1 month", "3 months", "6 months", "1 year"]
SCALE_TEXT = WAIT + "\n" + "".join(f"- {point}\n" for point in SCALE)


def tapp(options=SCALE, context="", arm=0):
    return ThresholdApp(WAIT, context, options, arm=arm)


def tresult(last_yes, first_no, undecided, *steps):
    answer = {"last_yes": last_yes, "first_no": first_no, "undecided": undecided}
    return {"screen": "bisect", "mode": "threshold", "question": WAIT, "answer": answer, "steps": list(steps)}


def asked(point, answer):
    return {"point": point, "answer": answer}


def search(count, turn):
    """The search against a person whose answer turns at `turn` (yes before it, no from it), as `(where it found the
    turn, questions asked)`: the same moves the screen makes, with the person replaced by the rule."""
    low, high, asks = 0, count, 0
    while low < high:
        index = probe(low, high)
        asks += 1
        if index < turn:
            low = index + 1
        else:
            high = index
    return low, asks


def test_the_point_asked_is_the_middle_of_those_left_the_earlier_of_two():
    assert [probe(0, count) for count in (1, 2, 3, 4, 5, 8)] == [0, 0, 1, 1, 2, 3]
    assert probe(4, 8) == 5  # 4 left: the second
    assert probe(4, 5) == 4  # 1 left: that one


@pytest.mark.parametrize("undecided, asks", [(1, 1), (2, 2), (3, 2), (4, 3), (7, 3), (8, 4), (1000, 10)])
def test_asks_to_go(undecided, asks):
    assert asks_to_go(undecided) == asks


def test_the_search_finds_every_turn_in_the_most_asks_to_go_says():
    """The answer can turn at `count + 1` places (before the first point, between two, after the last), so the most
    questions is ceil(log2(count + 1)), not halving's ceil(log2(count)): worked out here by brute force, over every
    place, and the worst place needs exactly that many."""
    for count in range(1, 131):
        found = [search(count, turn) for turn in range(count + 1)]
        assert [turn for turn, _ in found] == list(range(count + 1)), count
        assert max(asks for _, asks in found) == asks_to_go(count), count


# ---- the threshold mode: keys ----


async def test_asking_down_to_the_turn():
    """8 points: yes at 2 weeks, no at 3 months, yes at 1 month: the answer turns between 1 month and 3 months."""
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        assert screen.point == "2 weeks"
        await pilot.press("y")
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (4, 8, "3 months")
        await pilot.press("n")
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (4, 5, "1 month")
        assert screen.is_running
        await pilot.press("y")
        await pilot.pause()
    assert screen.return_value == tresult(
        "1 month", "3 months", [], asked("2 weeks", "yes"), asked("3 months", "no"), asked("1 month", "yes")
    )


@pytest.mark.parametrize("yes, no", [("y", "n"), ("Y", "N")])
async def test_both_keys_and_capitals(yes, no):
    assert await press(tapp(["low", "high"]), yes, yes) == tresult(
        "high", None, [], asked("low", "yes"), asked("high", "yes")
    )
    assert await press(tapp(["low", "high"]), no) == tresult(None, "low", [], asked("low", "no"))


async def test_an_answer_that_never_turns_is_yes_all_the_way_or_no_all_the_way():
    """The turn may lie outside the scale: then the answer has a bound that is null, in each direction."""
    assert await press(tapp(SCALE[:3]), "y", "y") == tresult(
        "1 week", None, [], asked("3 days", "yes"), asked("1 week", "yes")
    )
    assert await press(tapp(SCALE[:3]), "n", "n") == tresult(
        None, "1 day", [], asked("3 days", "no"), asked("1 day", "no")
    )


@pytest.mark.parametrize("count", [2, 3, 5, 8])
async def test_the_screen_finds_every_turn_in_no_more_asks_than_it_said(count):
    """The real screen against a person whose answer turns at each place in turn, including before the first point
    and after the last (the answer never turns)."""
    options = SCALE[:count]
    for turn in range(count + 1):
        screen = tapp(options)
        async with screen.run_test(size=(80, 24)) as pilot:
            said = int(shown(screen, "#status").split(", ")[1].split()[0])
            for _ in range(said + 1):  # one more than it said, so that a screen asking too much fails, not hangs
                if screen.done:
                    break
                await pilot.press("y" if options.index(screen.point) < turn else "n")
                await pilot.pause()
            assert screen.done, (count, turn)
        answer, steps = screen.return_value["answer"], screen.return_value["steps"]
        assert answer == {
            "last_yes": options[turn - 1] if turn else None,
            "first_no": options[turn] if turn < count else None,
            "undecided": [],
        }, (count, turn)
        assert 1 <= len(steps) <= said == asks_to_go(count), (count, turn)


@pytest.mark.parametrize("edited", [False, True])
async def test_a_point_the_answers_have_settled_is_never_asked(edited):
    """Each point asked lies between the last yes and the first no, so a yes is never asked below a no: in the scale's
    order every yes in `steps` is above every no, and the answers cannot contradict each other. `last_yes` and
    `first_no` are points that were asked, never ones settled without a question. Random answers and undos, checked
    after every key; with `edited`, [e] brings the scale back in another order on the third key (ADR 0009)."""
    rng = random.Random(2026)
    for _ in range(8):
        screen = tapp()
        if edited:
            editing(screen, listing(WAIT, "", rng.sample(SCALE, len(SCALE))))
        async with screen.run_test(size=(80, 24)) as pilot:
            for key_number in range(14):
                if screen.done:
                    break
                assert screen.low <= screen.options.index(screen.point) < screen.high
                await pilot.press("e" if edited and key_number == 2 else rng.choice("yyynnnu"))
                await pilot.pause()
                said = screen.result()
                points = [item["point"] for item in said["steps"]]
                yes = [screen.options.index(item["point"]) for item in said["steps"] if item["answer"] == "yes"]
                no = [screen.options.index(item["point"]) for item in said["steps"] if item["answer"] == "no"]
                assert not yes or not no or max(yes) < min(no), said
                assert said["answer"]["last_yes"] in [None, *points], said
                assert said["answer"]["first_no"] in [None, *points], said


async def test_stop_leaves_the_undecided_points_as_they_are():
    assert await press(tapp(), "y", "s") == tresult("2 weeks", None, SCALE[4:], asked("2 weeks", "yes"))
    assert await press(tapp(), "n", "S") == tresult(None, "2 weeks", SCALE[:3], asked("2 weeks", "no"))
    assert await press(tapp(), "s") == tresult(None, None, SCALE)  # stopping at once settles nothing
    assert await press(tapp(), "y", "n", "s") == tresult(
        "2 weeks", "3 months", ["1 month"], asked("2 weeks", "yes"), asked("3 months", "no")
    )


async def test_undo_takes_the_last_answer_back():
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("u")
        await pilot.pause()
        assert (screen.low, screen.high) == (0, 8)  # nothing to undo yet
        await pilot.press("y", "n")
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (4, 5, "1 month")
        await pilot.press("U")
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (4, 8, "3 months")
        assert len(screen.history) == 1
        await pilot.press("y")  # the point is asked again, and the answer can differ from the one taken back
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (6, 8, "6 months")
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == tresult(
        "3 months", None, SCALE[6:], asked("2 weeks", "yes"), asked("3 months", "yes")
    )  # the taken-back "no" is not there


async def test_undo_all_the_way_back_asks_the_first_question_again():
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "u", "u")
        await pilot.pause()
        assert (screen.low, screen.high, screen.history) == (0, 8, [])
        assert shown(screen, "#status") == "8 points undecided, 4 questions at most"
        assert shown(screen, "#ask") == "At 2 weeks: yes or no?"


async def test_other_keys_do_nothing_here_too():
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "c", "z", "1")
        await pilot.pause()
        assert screen.is_running
        assert (screen.low, screen.high, screen.history) == (0, 8, [])


# ---- the e key, threshold ----

MORE = [*SCALE[:5], "2 months", *SCALE[5:]]  # SCALE with a point between "1 month" and "3 months"


async def test_e_edits_the_scale_and_the_answers_given_stand():
    """Yes at 2 weeks and no at 3 months, then a point is added between 1 month and 3 months: the two answers are not
    asked again, and the question goes on in the range they left, now one point longer."""
    screen = tapp(context="A trial.")
    given = editing(screen, listing("Is the wait fine?", "A trial.", MORE))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n")
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 5)
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Is the wait fine?"
        assert (screen.low, screen.high, screen.point) == (4, 6, "1 month")
        assert shown(screen, "#status") == "2 points undecided, 2 questions at most"
        assert shown(screen, "#ask") == "At 1 month: yes or no?"
        assert "undo" in shown(screen, "#keys")
        await pilot.press("y")
        await pilot.pause()
        assert (screen.low, screen.high, screen.point) == (5, 6, "2 months")
        await pilot.press("n")
        await pilot.pause()
    assert given == [(listing(WAIT, "A trial.", SCALE), "options.md")]  # the whole scale, settled points too
    assert screen.return_value == {
        "screen": "bisect",
        "mode": "threshold",
        "question": "Is the wait fine?",
        "answer": {"last_yes": "1 month", "first_no": "2 months", "undecided": []},
        "steps": [
            asked("2 weeks", "yes"),
            asked("3 months", "no"),
            asked("1 month", "yes"),
            asked("2 months", "no"),
        ],
    }


async def test_undo_still_works_back_through_the_answers_kept_by_an_edit():
    screen = tapp()
    editing(screen, listing(WAIT, "", MORE))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "e")
        await pilot.pause()
        await pilot.press("u")  # the no at 3 months
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 9)
        await pilot.press("u")  # the yes at 2 weeks
        await pilot.pause()
        assert (screen.low, screen.high, screen.history) == (0, 9, [])
        assert shown(screen, "#status") == "9 points undecided, 4 questions at most"


async def test_an_answer_at_a_point_that_is_gone_is_dropped():
    screen = tapp()
    editing(screen, listing(WAIT, "", [point for point in SCALE if point != "3 months"]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "e")
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 7)  # only the yes at 2 weeks stands
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value["answer"] == {
        "last_yes": "2 weeks",
        "first_no": None,
        "undecided": ["1 month", "6 months", "1 year"],
    }
    assert screen.return_value["steps"] == [asked("2 weeks", "yes")]


async def test_an_answer_at_a_reworded_point_is_dropped_too():
    """The point a no was given at is reworded: that point is asked again, and the yes before it stands."""
    screen = tapp()
    editing(screen, listing(WAIT, "", [*SCALE[:5], "three months", *SCALE[6:]]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "e")  # yes at 2 weeks, no at 3 months
        await pilot.pause()
        assert (screen.low, screen.high, len(screen.history)) == (4, 8, 1)
        assert screen.point == "three months"


async def test_an_edit_that_settles_every_point_ends_the_screen():
    screen = tapp()
    editing(screen, listing(WAIT, "", [point for point in SCALE if point != "1 month"]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n")  # yes at 2 weeks, no at 3 months: only 1 month is in doubt
        await pilot.pause()
        assert screen.is_running
        await pilot.press("e")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value == tresult("2 weeks", "3 months", [], asked("2 weeks", "yes"), asked("3 months", "no"))


async def test_an_answer_that_a_reordered_scale_puts_out_of_doubt_is_dropped():
    screen = tapp()
    editing(screen, listing(WAIT, "", ["1 day", "3 months", "2 weeks", "1 month"]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n")  # yes at 2 weeks, no at 3 months
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        # yes at 2 weeks (now the third) settles the first three as yes; "3 months" is among them, so its no is dropped
        assert (screen.low, screen.high) == (3, 4)
        assert [index for index, _, _ in screen.history] == [2]
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value["steps"] == [asked("2 weeks", "yes")]


async def test_a_reworded_question_alone_changes_nothing_else():
    screen = tapp()
    editing(screen, listing("Is a wait that long fine?", "", SCALE))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n")
        await pilot.pause()
        before = (screen.low, screen.high, list(screen.history))
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Is a wait that long fine?"
        assert (screen.low, screen.high, screen.history) == before


async def test_e_in_the_threshold_mode_shows_brackets_as_written():
    screen = tapp()
    editing(screen, "Is [b] fine?\n\nkeys [d] and list[int]\n\n- [i] small\n- [u] large")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] fine?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#ask") == "At [i] small: yes or no?"
        assert "[u] large" in shown(screen, "#scale")


@pytest.mark.parametrize(
    "reply, said",
    [
        (None, None),
        (f"{WAIT}\n- 1 day", "1 option"),
        (f"{WAIT}\n- 1 day\n- 1 day", "there twice"),
        ("   ", "empty"),
        (listing(WAIT, "", [f" {point} " for point in SCALE]), None),  # nothing changed but white space
    ],
)
async def test_e_keeps_the_threshold_screen_when_nothing_usable_came_back(reply, said):
    screen = tapp()
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "e")
        await pilot.pause()
        assert (screen.low, screen.high, len(screen.history)) == (4, 8, 1)
        notices = [note.message for note in screen._notifications]
        assert bool(notices) == bool(said) and (said is None or said in notices[0])
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == tresult("2 weeks", None, SCALE[4:], asked("2 weeks", "yes"))


async def test_e_on_a_long_scale_scrolls():
    screen = tapp()
    editing(screen, listing(WAIT, "", [f"{n} days" for n in range(1, 61)]))
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        card = screen.query_one("#card")
        assert card.max_scroll_y > 0
        assert "scroll" in shown(screen, "#keys")
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y


async def test_the_threshold_keys_are_ignored_again_after_the_editor_closes():
    screen = tapp(arm=3600)
    editing(screen, listing(WAIT, "", MORE))
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("e")
        await pilot.pause()
        assert not screen.armed
        await pilot.press("y", "n", "s", "q", "escape")
        await pilot.pause()
        assert screen.is_running and screen.return_value is None
        screen.ready_at = 0
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == tresult(None, None, MORE)


@pytest.mark.parametrize("keys", [("q",), ("Q",), ("escape",), ("ctrl+c",), ("y", "q"), ("n", "escape")])
async def test_the_threshold_cancel_returns_nothing(keys):
    assert await press(tapp(), *keys) is None


async def test_the_halving_keys_do_nothing_in_the_threshold_mode_and_the_reverse():
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "A", "B")
        await pilot.pause()
        assert screen.history == []
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "Y", "N")
        await pilot.pause()
        assert screen.history == []


async def test_the_first_threshold_ending_is_the_only_one():
    """A double tap, keys typed ahead: once the answer is given nothing else counts before the screen has closed."""
    screen = tapp(["low", "high"])
    exits = count_exits(screen)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_answer("no")
        screen.action_answer("yes")
        screen.action_answer("no")
        screen.action_stop()
        screen.action_undo()
        screen.action_back()
        await pilot.pause()
    assert exits == [tresult(None, "low", [], asked("low", "no"))]
    assert screen.return_value == exits[0]
    assert len(screen.history) == 1


async def test_a_threshold_stop_is_the_only_ending_too():
    screen = tapp()
    exits = count_exits(screen)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_answer("yes")
        screen.action_stop()
        screen.action_stop()
        screen.action_answer("no")
        screen.action_undo()
        screen.action_back()
        await pilot.pause()
    assert exits == [tresult("2 weeks", None, SCALE[4:], asked("2 weeks", "yes"))]
    assert len(screen.history) == 1


async def test_the_threshold_keys_are_ignored_until_armed():
    screen = tapp(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("y", "n", "u", "s", "q", "escape")
        await pilot.pause()
        assert screen.is_running  # not even q or esc cancelled it
        assert screen.history == []
        screen.ready_at = 0  # time passes
        await pilot.press("s")
        await pilot.pause()
    assert screen.return_value == tresult(None, None, SCALE)


async def test_ctrl_c_cancels_the_threshold_screen_before_it_is_armed():
    screen = tapp(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+c")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value is None


async def test_the_threshold_keys_are_guarded_again_after_every_answer():
    """A double tap, or a key typed while the new scale is being read, must not settle a second point."""
    screen = tapp(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("y")
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 8)
        for key in "ynYNus":  # each one too soon: the clock was started again by the answer
            await pilot.press(key)
            await pilot.pause()
            assert (screen.low, screen.high) == (4, 8), key
            assert len(screen.history) == 1, key
            assert screen.is_running, key
        screen.ready_at = 0
        await pilot.press("n")
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 5)


async def test_the_threshold_undo_starts_the_clock_again():
    screen = tapp(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("y")
        screen.ready_at = 0
        await pilot.press("n")
        screen.ready_at = 0
        await pilot.press("u")
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 8)
        await pilot.press("u")  # too soon after the first undo
        await pilot.pause()
        assert (screen.low, screen.high) == (4, 8)


# ---- the threshold mode: what the screen shows ----


async def test_the_scale_is_shown_with_what_is_settled_and_the_point_asked():
    screen = tapp(context="Two of us can wait.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == WAIT
        assert shown(screen, "#context") == "Two of us can wait."
        assert shown(screen, "#status") == "8 points undecided, 4 questions at most"
        assert shown(screen, "#order") == ORDER == "yes at the top of the list, no at the bottom"
        assert shown(screen, "#ask") == "At 2 weeks: yes or no?"
        assert shown(screen, "#scale").splitlines() == [
            "  ?    1 day",
            "  ?    3 days",
            "  ?    1 week",
            "▶ ?    2 weeks",
            "  ?    1 month",
            "  ?    3 months",
            "  ?    6 months",
            "  ?    1 year",
        ]
        assert shown(screen, "#keys").split() == [
            "y",
            "yes",
            "n",
            "no",
            "e",
            "edit",
            "s",
            "stop",
            "here",
            "q",
            "cancel",
        ]
        await pilot.press("y")
        await pilot.pause()
        assert shown(screen, "#status") == "4 points undecided, 3 questions at most"
        assert shown(screen, "#ask") == "At 3 months: yes or no?"
        assert shown(screen, "#scale").splitlines() == [
            "  yes  1 day",
            "  yes  3 days",
            "  yes  1 week",
            "  yes  2 weeks",
            "  ?    1 month",
            "▶ ?    3 months",
            "  ?    6 months",
            "  ?    1 year",
        ]
        assert "u undo" in " ".join(shown(screen, "#keys").split())
        await pilot.press("n")
        await pilot.pause()
        assert shown(screen, "#status") == "1 point undecided, 1 question at most"
        assert shown(screen, "#scale").splitlines()[4:] == [
            "▶ ?    1 month",
            "  no   3 months",
            "  no   6 months",
            "  no   1 year",
        ]


async def test_the_undo_key_shows_only_when_there_is_an_answer_to_undo():
    screen = tapp()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert "undo" not in shown(screen, "#keys")
        await pilot.press("y")
        await pilot.pause()
        assert "undo" in shown(screen, "#keys")
        await pilot.press("u")
        await pilot.pause()
        assert "undo" not in shown(screen, "#keys")


async def test_no_context_box_without_context_in_the_threshold_mode():
    screen = tapp()
    async with screen.run_test(size=(80, 24)):
        assert not screen.query("#context")


async def test_threshold_brackets_are_shown_as_written():
    screen = ThresholdApp("Is [b] fine?", "keys [d] and list[int]", ["[i] small", "[u] large"], arm=0)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] fine?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#ask") == "At [i] small: yes or no?"
        assert shown(screen, "#scale").splitlines() == ["▶ ?    [i] small", "  ?    [u] large"]


async def test_eight_points_and_a_line_of_context_fit_80x24():
    screen = tapp(context="Two of us can wait.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert screen.query_one("#card").max_scroll_y == 0
        assert screen.query_one("#keys").region.bottom <= 24
        assert "scroll" not in shown(screen, "#keys")


async def test_a_long_scale_scrolls_and_each_answer_starts_at_the_top():
    points = [f"point {n}" for n in range(1, 41)]
    screen = tapp(points, context="Some context.\nOn two lines.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        card, keys = screen.query_one("#card"), screen.query_one("#keys")
        assert card.max_scroll_y > 0
        assert keys.region.bottom <= 24
        assert "scroll" in str(keys.render())
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y > 0
        await pilot.press("n")
        await pilot.pause()
        assert screen.high == 19
        assert card.scroll_y == 0
        assert shown(screen, "#ask") == "At point 10: yes or no?"
        assert "scroll" in str(keys.render())


async def test_a_short_scale_does_not_say_scroll():
    screen = tapp(SCALE[:3])
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert "scroll" not in shown(screen, "#keys")


# ---- the threshold mode: the command ----


def test_the_mode_is_halving_unless_threshold_is_asked_for():
    assert parse_args(["-o", "out.json"]).mode == "halving"
    assert parse_args(["-o", "out.json", "--mode", "halving"]).mode == "halving"
    assert parse_args(["-o", "out.json", "--mode", "threshold"]).mode == "threshold"


def test_an_unknown_mode_is_refused():
    with pytest.raises(SystemExit) as stop:
        parse_args(["-o", "out.json", "--mode", "median"])
    assert stop.value.code == 2


def test_each_mode_runs_its_own_screen(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(HalvingApp, "run", lambda self, **kw: seen.append(type(self)) or None)
    monkeypatch.setattr(ThresholdApp, "run", lambda self, **kw: seen.append(type(self)) or None)
    out = str(tmp_path / "out.json")
    assert run([str(write(tmp_path)), "-o", out]) == EXIT_CANCELLED
    assert run([str(write(tmp_path)), "-o", out, "--mode", "halving"]) == EXIT_CANCELLED
    assert run([str(write(tmp_path)), "-o", out, "--mode", "threshold"]) == EXIT_CANCELLED
    assert seen == [HalvingApp, HalvingApp, ThresholdApp]


def test_the_threshold_mode_reads_the_options_as_halving_does(tmp_path, capsys):
    """Same refusals, before any screen opens: a scale of one point is no scale."""
    out = str(tmp_path / "out.json")
    assert run([str(write(tmp_path, "Enough?\n- 1 day")), "-o", out, "--mode", "threshold"]) == EXIT_INPUT
    assert "1 option: a choice needs two or more" in capsys.readouterr().err
    assert run([str(write(tmp_path, "Enough?\n- 1 day\n- 1 day")), "-o", out, "--mode", "threshold"]) == EXIT_INPUT
    assert "'1 day' is there twice" in capsys.readouterr().err


def test_the_threshold_run_writes_the_answer_and_exits_0(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(ThresholdApp, "run", lambda self, **kw: tresult(None, self.options[0], []))
    assert run([str(write(tmp_path, SCALE_TEXT)), "-o", str(out), "--mode", "threshold"]) == EXIT_ANSWERED
    assert json.loads(out.read_text()) == tresult(None, "1 day", [])


def test_the_threshold_run_cancelled_writes_nothing(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    monkeypatch.setattr(bisect, "reattach_terminal", lambda: None)
    monkeypatch.setattr(ThresholdApp, "run", lambda self, **kw: None)
    assert run([str(write(tmp_path, SCALE_TEXT)), "-o", str(out), "--mode", "threshold"]) == EXIT_CANCELLED
    assert not out.exists()


def test_real_terminal_asks_down_to_the_turn(tmp_path):
    """Each key waits out the delay that follows an answer, or it would be dropped and the run would time out."""
    write(tmp_path, SCALE_TEXT.replace(WAIT, WAIT + "\nTwo of us can wait."))
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect --mode threshold q.txt -o out.json")
    child.expect("Is the wait acceptable")
    child.expect("Two of us can wait")
    child.expect("8 points undecided")
    wait_past_the_arm_delay(child)
    child.send("y")
    child.expect(
        "4 points undecided"
    )  # the point asked is bold, so split by escape codes: the steps in the file say it
    wait_past_the_arm_delay(child)
    child.send("n")
    child.expect("1 point undecided")
    wait_past_the_arm_delay(child)
    child.send("y")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == tresult(
        "1 month", "3 months", [], asked("2 weeks", "yes"), asked("3 months", "no"), asked("1 month", "yes")
    )


def test_real_terminal_a_double_tap_settles_one_point_only(tmp_path):
    write(tmp_path, SCALE_TEXT)
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect --mode threshold q.txt -o out.json")
    child.expect("8 points undecided")
    wait_past_the_arm_delay(child)
    child.send("yy")  # both keys arrive at once: the second falls inside the delay after the first
    child.expect("4 points undecided")
    wait_past_the_arm_delay(child)
    child.send("s")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == tresult(
        "2 weeks", None, SCALE[4:], asked("2 weeks", "yes")
    )


def test_real_terminal_with_the_scale_piped_in(tmp_path):
    """stdin is the text, not the keyboard: the screen must take its keys from the terminal."""
    child = spawn(
        tmp_path,
        f"printf '{WAIT}\\n- 1 day\\n- 1 week\\n' | {sys.executable} -m decide.bisect --mode threshold -o out.json",
    )
    child.expect("Is the wait acceptable")
    wait_past_the_arm_delay(child)
    child.send("n")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == tresult(None, "1 day", [], asked("1 day", "no"))


def test_real_terminal_threshold_cancel_writes_nothing_and_exits_1(tmp_path):
    write(tmp_path, SCALE_TEXT)
    child = spawn(tmp_path, f"{sys.executable} -m decide.bisect --mode threshold q.txt -o out.json")
    child.expect("Is the wait acceptable")
    wait_past_the_arm_delay(child)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()


def test_real_terminal_e_edits_the_scale_and_keeps_the_answers_given(tmp_path):
    """The scale comes in on a pipe and the editor still gets the terminal; the answer given before the edit stands.
    The point asked is bold, so the screen is followed by its count of points undecided."""
    child = spawn(
        tmp_path,
        f"printf '{WAIT}\\n- 1 day\\n- 1 week\\n- 1 month\\n- 1 year\\n' | "
        f"{sys.executable} -m decide.bisect --mode threshold -o out.json",
        DECIDE_ARM="0.5",
        VISUAL=fake_editor(tmp_path),
    )
    child.expect("4 points undecided")
    child.expect(pexpect.TIMEOUT, timeout=0.8)  # past the arm delay
    child.send("y")  # yes at 1 week (the earlier of the two middles): 1 month and 1 year are left
    child.expect("2 points undecided")
    child.expect(pexpect.TIMEOUT, timeout=0.8)  # past the delay that follows a step
    child.send("e")
    child.expect(pexpect.TIMEOUT, timeout=0.2)  # the editor is running now
    child.send("n")  # typed into the editor's last moments
    # Back with Eclipse added at the end and the yes at 1 week kept: 1 month, 1 year and Eclipse are in doubt, and the
    # middle of them is 1 year.
    child.expect("3 points undecided")
    child.send("n")  # typed right after the editor closed
    child.expect(pexpect.TIMEOUT, timeout=1.0)
    assert child.isalive()  # nothing was answered
    child.send("n")  # no at 1 year: 1 month is the only point left in doubt
    child.expect("1 point undecided")
    child.expect(pexpect.TIMEOUT, timeout=0.8)
    child.send("n")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == tresult(
        "1 week",
        "1 month",
        [],
        asked("1 week", "yes"),
        asked("1 year", "no"),
        asked("1 month", "no"),
    )
    assert (tmp_path / "seen.txt").read_text() == f"{WAIT}\n\n- 1 day\n- 1 week\n- 1 month\n- 1 year"
    assert (tmp_path / "name.txt").read_text().strip() == "options.md"
