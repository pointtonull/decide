"""The rank screen: the insertion that finds each item's place (a pure function), its keys (Textual's pilot, headless),
what it shows, the editor, input and output, and the real command on a pty."""

import json
import os
import random
import sys

import pexpect
import pytest

from decide.common import EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT
from decide.rank import RankApp, asks_to_go, run, sort

QUESTION = "Which ending is better?"
ITEMS = ["painted by me", "old colour stays", "hired out"]
TEXT = f"{QUESTION}\n- painted by me\n- old colour stays\n- hired out\n"


# ---- the insertion, with no screen ----


def oracle(values):
    """The answers of a person whose taste is `values` (higher is better), as `said` takes them."""

    def said(left, right):
        return "left" if values[left] > values[right] else "right" if values[left] < values[right] else "same"

    return said


def expected_tiers(items, values):
    return [[item for item in items if values[item] == value] for value in sorted(set(values.values()), reverse=True)]


def test_a_person_with_a_taste_gets_it_back():
    values = {"painted by me": 2, "old colour stays": 1, "hired out": 3}
    assert sort(ITEMS, oracle(values)) == ([["hired out"], ["painted by me"], ["old colour stays"]], None)


def test_the_same_puts_two_items_in_one_tier_in_the_order_given():
    values = {"painted by me": 1, "old colour stays": 1, "hired out": 2}
    assert sort(ITEMS, oracle(values))[0] == [["hired out"], ["painted by me", "old colour stays"]]


def test_with_no_answers_the_first_pair_is_the_first_two_items():
    tiers, ask = sort(ITEMS, lambda left, right: None)
    assert tiers == [["painted by me"]]
    assert (ask.left, ask.right, ask.placed, ask.span) == ("painted by me", "old colour stays", 1, 1)


@pytest.mark.parametrize("seed", range(40))
def test_random_tastes_come_out_as_they_are_asked_the_fewest_times_the_bound_allows(seed):
    rng = random.Random(seed)
    items = [f"item {n}" for n in range(rng.randint(2, 14))]
    values = {item: rng.randint(0, 5) for item in items}  # few values: ties are common
    asked = []

    def said(left, right):
        asked.append((left, right))
        return oracle(values)(left, right)

    tiers, ask = sort(items, said)
    assert ask is None
    assert tiers == expected_tiers(items, values)
    assert len(asked) == len({frozenset(pair) for pair in asked})  # no pair twice
    assert all(items.index(left) < items.index(right) for left, right in asked)  # the left one comes first in the list
    assert len(asked) <= sum(k.bit_length() for k in range(1, len(items)))


@pytest.mark.parametrize("seed", range(40))
def test_the_questions_to_go_never_understate_what_is_left(seed):
    rng = random.Random(seed)
    items = [f"item {n}" for n in range(rng.randint(2, 14))]
    values = {item: rng.randint(0, 5) for item in items}
    truth, bounds, history = oracle(values), [], {}
    while True:
        tiers, ask = sort(items, lambda left, right: history.get((left, right)))
        if ask is None:
            break
        bounds.append(asks_to_go(items, ask))
        history[ask.left, ask.right] = truth(ask.left, ask.right)
    assert all(bound >= len(bounds) - index for index, bound in enumerate(bounds))
    assert bounds[0] == sum(k.bit_length() for k in range(1, len(items)))  # the first screen's count is the worst case


def test_a_circle_in_the_taste_is_not_noticed_because_the_pair_that_closes_it_is_not_asked():
    """a over b, b over c, and c over a if asked: c is placed by b alone, so a and c are never compared (the module's
    docstring says so)."""
    asked = []

    def said(left, right):
        asked.append((left, right))
        return {("a", "b"): "left", ("b", "c"): "left"}[left, right]  # a KeyError if the pair (a, c) were asked

    assert sort(["a", "b", "c"], said) == ([["a"], ["b"], ["c"]], None)
    assert asked == [("a", "b"), ("b", "c")]


# ---- the screen ----


def app(items=ITEMS, context="", arm=0):
    return RankApp(QUESTION, context, items, arm=arm)


async def press(app, *keys):
    """Run the screen, press the keys, and return what it exited with (None: cancelled, or still open)."""
    async with app.run_test(size=(80, 24)) as pilot:
        for key in keys:
            await pilot.press(key)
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


# ---- keys ----


async def test_three_answers_put_three_items_in_order():
    # painted over old (h); hired is better than old (l), and better than painted (l)
    assert await press(app(), "h", "l", "l") == {
        "screen": "rank",
        "question": QUESTION,
        "answer": [["hired out"], ["painted by me"], ["old colour stays"]],
        "steps": [
            {"left": "painted by me", "right": "old colour stays", "answer": "left"},
            {"left": "old colour stays", "right": "hired out", "answer": "right"},
            {"left": "painted by me", "right": "hired out", "answer": "right"},
        ],
    }


@pytest.mark.parametrize("left, right, same", [("h", "l", "s"), ("left", "right", "S"), ("H", "L", "s")])
async def test_each_key_says_what_it_says(left, right, same):
    two = ["one", "two"]
    assert (await press(app(two), left))["answer"] == [["one"], ["two"]]
    assert (await press(app(two), right))["answer"] == [["two"], ["one"]]
    assert (await press(app(two), same))["answer"] == [["one", "two"]]


async def test_the_screen_ends_by_itself_at_the_last_item_and_not_before():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")
        await pilot.pause()
        assert screen.is_running and screen.return_value is None
        await pilot.press("l", "l")
        await pilot.pause()
    assert screen.return_value["answer"] == [["hired out"], ["painted by me"], ["old colour stays"]]


async def test_a_key_that_answers_nothing_does_nothing():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "y", "n", "u", "x")  # u: nothing to undo yet
        await pilot.pause()
        assert screen.is_running and screen.history == []


@pytest.mark.parametrize("keys", [("q",), ("escape",), ("ctrl+c",), ("h", "q")])
async def test_cancel_returns_nothing(keys):
    assert await press(app(), *keys) is None


async def test_undo_takes_the_last_answer_back_and_asks_it_again():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")
        await pilot.pause()
        assert shown(screen, "#left").endswith("old colour stays")  # the second pair: old colour against hired out
        await pilot.press("u")
        await pilot.pause()
        assert shown(screen, "#left").endswith("painted by me")
        assert shown(screen, "#right").endswith("old colour stays")
        assert screen.history == []
        await pilot.press("l", "l", "l")  # the other way round this time
        await pilot.pause()
    assert screen.return_value["steps"][0] == {"left": "painted by me", "right": "old colour stays", "answer": "right"}


async def test_undo_goes_back_through_every_answer_and_stops_at_the_first():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h", "l")
        await pilot.pause()
        assert len(screen.history) == 2
        await pilot.press("u", "u", "u", "u")
        await pilot.pause()
        assert screen.history == [] and screen.is_running


async def test_a_pair_the_answers_settle_is_never_asked():
    """Four items: one over two, three the same as two (so it is not asked against one), four better than two and
    then better than one. Four answers, where every pair would have been six."""
    screen = app(["one", "two", "three", "four"])
    async with screen.run_test(size=(80, 24)) as pilot:
        for key in ("h", "s", "l", "l"):  # one over two; three is two's tier; four over two; four over one
            await pilot.press(key)
            await pilot.pause()
    assert screen.return_value["answer"] == [["four"], ["one"], ["two", "three"]]
    assert [(s["left"], s["right"]) for s in screen.return_value["steps"]] == [
        ("one", "two"),
        ("two", "three"),
        ("two", "four"),
        ("one", "four"),
    ]


# ---- the guards ----


async def test_keys_are_ignored_until_armed():
    """A stray key from the pane before must not answer: nothing counts before `ready_at`, everything after."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h", "l", "s", "q", "escape")
        await pilot.pause()
        assert screen.return_value is None
        assert screen.is_running  # not even q or esc cancelled it
        screen.ready_at = 0  # time passes
        await pilot.press("h", "l", "l")  # armed again after each answer, so only the first of these counts
        await pilot.pause()
        assert len(screen.history) == 1


async def test_a_double_tap_answers_one_pair_only():
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("h")
        await pilot.pause()
        assert not screen.armed
        await pilot.press("h", "h")
        await pilot.pause()
        assert len(screen.history) == 1
        screen.ready_at = 0
        await pilot.press("l")
        await pilot.pause()
        assert len(screen.history) == 2


async def test_ctrl_c_cancels_even_before_it_is_armed():
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+c")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value is None


async def test_undo_waits_for_the_arm_delay_too():
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("h")
        await pilot.pause()
        await pilot.press("u")
        await pilot.pause()
        assert len(screen.history) == 1


# ---- what the screen shows ----


async def test_the_pair_and_the_count_are_shown():
    screen = app(context="The room is the hall.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == QUESTION
        assert shown(screen, "#context") == "The room is the hall."
        assert shown(screen, "#left") == "h  ←\npainted by me"
        assert shown(screen, "#right") == "→  l\nold colour stays"
        assert shown(screen, "#status") == "1 of 3 placed, 3 questions at most, this one included"
        keys = shown(screen, "#keys").split()
        assert keys[:3] == ["h", "left", "is"] and "undo" not in keys
        await pilot.press("h")
        await pilot.pause()
        assert shown(screen, "#status") == "2 of 3 placed, 2 questions at most, this one included"
        assert "undo" in shown(screen, "#keys").split()


async def test_no_context_box_without_context():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert not screen.query("#context")


async def test_brackets_are_shown_as_written():
    screen = RankApp("Is [b] better than [e]?", "keys [d] and list[int]", ["[i] first", "[u] second"], arm=0)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] better than [e]?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#left").endswith("[i] first")
        assert shown(screen, "#right").endswith("[u] second")
        await pilot.press("l")
        await pilot.pause()
    assert screen.return_value["answer"] == [["[u] second"], ["[i] first"]]


async def test_long_items_wrap_and_the_keys_line_stays_on_screen():
    long = "painted by me over a whole weekend, with the furniture moved out and the floor covered " * 3
    screen = app([long.strip(), "hired out, and the painter is in and out in two days " * 3, "old colour stays"])
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        keys = screen.query_one("#keys")
        assert keys.region.y + keys.region.height <= 24
        await pilot.press("h")
        await pilot.pause()
        assert screen.is_running and len(screen.history) == 1


# ---- the editor ----


async def test_e_edits_the_text_and_the_screen_shows_it():
    screen = app(context="The room is the hall.")
    given = editing(
        screen, "Which result is better?\n\nThe room is the study.\n\n- painted by me\n- old colour stays\n- left"
    )
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Which result is better?"
        assert shown(screen, "#context") == "The room is the study."
        assert shown(screen, "#status").startswith("1 of 3 placed")
        await pilot.press("h", "l", "l")
        await pilot.pause()
    assert given == [
        (f"{QUESTION}\n\nThe room is the hall.\n\n- painted by me\n- old colour stays\n- hired out", "options.md")
    ]
    assert screen.return_value["question"] == "Which result is better?"  # the answer is to the edited question
    assert screen.return_value["answer"] == [
        ["left"],
        ["painted by me"],
        ["old colour stays"],
    ]  # one the caller never sent


async def test_e_keeps_the_answers_about_items_that_are_still_there():
    screen = app()
    editing(screen, f"{QUESTION}\n- painted by me\n- old colour stays\n- hired out\n- left as it is")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")  # painted over old
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert screen.history == [("painted by me", "old colour stays", "left")]
        assert shown(screen, "#left").endswith("old colour stays")  # still the pair after the answer given
        await pilot.press("u")  # and it can still be undone
        await pilot.pause()
        assert screen.history == []


async def test_e_drops_the_answers_about_an_item_that_is_gone():
    screen = app()
    editing(screen, f"{QUESTION}\n- painted by me\n- hired out\n- left as it is")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")  # painted over old
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert screen.history == []
        assert shown(screen, "#left").endswith("painted by me") and shown(screen, "#right").endswith("hired out")


async def test_an_edit_that_leaves_every_item_answered_ends_the_screen():
    screen = app()
    editing(screen, f"{QUESTION}\n- painted by me\n- old colour stays")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
    assert screen.return_value["answer"] == [["painted by me"], ["old colour stays"]]
    assert len(screen.return_value["steps"]) == 1


async def test_a_reworded_question_keeps_the_answers():
    screen = app()
    editing(screen, "Which result is nicer?\n- painted by me\n- old colour stays\n- hired out")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("h")
        await pilot.pause()
        await pilot.press("e")
        await pilot.pause()
        assert len(screen.history) == 1
        assert shown(screen, "#question") == "Which result is nicer?"


@pytest.mark.parametrize("reply", [None, "", "no list at all", f"{QUESTION}\n- only one"])
async def test_e_keeps_the_screen_when_nothing_usable_came_back(reply):
    screen = app()
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == QUESTION
        assert shown(screen, "#left").endswith("painted by me")
        assert screen.is_running


async def test_e_does_nothing_before_the_screen_is_armed():
    screen = app(arm=3600)
    given = editing(screen, "never used")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
    assert given == []


async def test_the_keys_are_ignored_again_after_the_editor_closes():
    screen = app(arm=3600)
    editing(screen, None)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0
        await pilot.press("e")
        await pilot.pause()
        assert not screen.armed
        await pilot.press("h", "l", "q", "escape")
        await pilot.pause()
        assert screen.is_running and screen.history == []


# ---- input and output ----


def write(tmp_path, text=TEXT):
    path = tmp_path / "q.txt"
    path.write_text(text)
    return path


@pytest.mark.parametrize(
    "text",
    ["Which?\n- only one\n", "Which?\n- same\n- same\n", "Which?\n- a\n-\n", "- a\n- b\n", "Which?\n"],
)
def test_a_text_that_is_no_list_is_refused_before_any_screen(tmp_path, capsys, text):
    out = tmp_path / "out.json"
    assert run([str(write(tmp_path, text)), "-o", str(out)]) == EXIT_INPUT
    assert capsys.readouterr().err.startswith("decide-rank: ")
    assert not out.exists()


def test_more_than_24_items_are_fine(tmp_path, monkeypatch):
    seen = {}
    monkeypatch.setattr("decide.rank.reattach_terminal", lambda: None)
    monkeypatch.setattr("decide.rank.run_app", lambda app, output: seen.setdefault("items", app.items) and 0)
    text = "Which?\n" + "\n".join(f"- item {n}" for n in range(1, 31)) + "\n"
    assert run([str(write(tmp_path, text)), "-o", str(tmp_path / "out.json")]) == 0
    assert len(seen["items"]) == 30


def test_an_empty_text_is_refused(tmp_path, capsys):
    assert run([str(write(tmp_path, "  \n")), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "empty" in capsys.readouterr().err


def test_a_missing_file_is_refused(tmp_path, capsys):
    assert run([str(tmp_path / "nope.txt"), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err


def test_an_unwritable_output_is_refused_before_asking(tmp_path, capsys):
    assert run([str(write(tmp_path)), "-o", str(tmp_path / "no-such-folder" / "out.json")]) == EXIT_OUTPUT
    assert "cannot write" in capsys.readouterr().err


def test_the_output_option_is_required(tmp_path):
    with pytest.raises(SystemExit) as exit_:
        run([str(write(tmp_path))])
    assert exit_.value.code == 2


def test_run_cancelled_writes_nothing(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    monkeypatch.setattr("decide.rank.reattach_terminal", lambda: None)
    monkeypatch.setattr("decide.rank.run_app", lambda app, output: EXIT_CANCELLED)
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
    child.expect(pexpect.TIMEOUT, timeout=0.5)


def test_real_terminal_with_a_question_file(tmp_path):
    write(tmp_path, f"{QUESTION}\nThe room is the hall.\n- painted by me\n- old colour stays\n- hired out\n")
    child = spawn(tmp_path, f"{sys.executable} -m decide.rank q.txt -o out.json")
    child.expect("Which ending is better")
    child.expect("The room is the hall")
    child.expect("painted by me")
    wait_past_the_arm_delay(child)
    child.send("h")
    child.expect("hired out")  # the second pair
    wait_past_the_arm_delay(child)
    child.send("l")
    wait_past_the_arm_delay(child)
    child.send("s")  # hired out is the same as painted by me
    assert finish(child) == EXIT_ANSWERED
    result = json.loads((tmp_path / "out.json").read_text())
    assert result["screen"] == "rank" and result["question"] == QUESTION
    assert result["answer"] == [["painted by me", "hired out"], ["old colour stays"]]
    assert [step["answer"] for step in result["steps"]] == ["left", "right", "same"]


def test_real_terminal_with_the_items_piped_in(tmp_path):
    """stdin is the text, not the keyboard: the screen must take its keys from the terminal."""
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- painted by me\\n- old colour stays\\n' | {sys.executable} -m decide.rank -o out.json",
    )
    child.expect("Which ending is better")
    wait_past_the_arm_delay(child)
    child.send("l")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text())["answer"] == [["old colour stays"], ["painted by me"]]


def test_real_terminal_cancel_writes_nothing_and_exits_1(tmp_path):
    write(tmp_path)
    child = spawn(tmp_path, f"{sys.executable} -m decide.rank q.txt -o out.json")
    child.expect("Which ending is better")
    wait_past_the_arm_delay(child)
    child.send("h")
    wait_past_the_arm_delay(child)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()


FAKE_EDITOR = """#!/bin/sh
cp "$1" seen.txt
if [ -t 0 ]; then touch has-a-terminal; fi
printf 'Which result is better?\\n\\n- painted by me\\n- old colour stays\\n- left\\n' > "$1"
sleep 0.5
"""


def test_real_terminal_e_edits_the_items_and_the_editor_keys_answer_nothing(tmp_path):
    editor = tmp_path / "editor.sh"
    editor.write_text(FAKE_EDITOR)
    editor.chmod(0o755)
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- painted by me\\n- old colour stays\\n' | {sys.executable} -m decide.rank -o out.json",
        DECIDE_ARM="0.5",
        VISUAL=str(editor),
    )
    child.expect("Which ending is better")
    child.expect(pexpect.TIMEOUT, timeout=0.8)  # past the arm delay
    child.send("e")
    child.expect(pexpect.TIMEOUT, timeout=0.2)  # the editor is running now (it takes half a second)
    child.send("h")  # typed into the editor's last moments
    child.expect("Which result is better")  # the screen is back with the edited text
    child.send("h")  # typed right after it closed
    child.expect(pexpect.TIMEOUT, timeout=1.0)
    assert child.isalive()  # nothing answered
    child.send("l")  # painted by me against old colour stays: old colour stays is better
    child.expect(pexpect.TIMEOUT, timeout=1.0)  # past the arm delay, which every answer starts again
    child.send("l")  # painted by me against left: left is better
    child.expect(pexpect.TIMEOUT, timeout=1.0)
    child.send("l")  # old colour stays against left: left is better
    assert finish(child) == EXIT_ANSWERED
    result = json.loads((tmp_path / "out.json").read_text())
    assert result["question"] == "Which result is better?"
    assert result["answer"] == [["left"], ["old colour stays"], ["painted by me"]]
    assert (tmp_path / "has-a-terminal").exists()
    assert (tmp_path / "seen.txt").read_text() == f"{QUESTION}\n\n- painted by me\n- old colour stays"
