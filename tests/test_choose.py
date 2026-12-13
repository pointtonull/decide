"""The choose screen: keys (Textual's pilot, headless), reading the options, input and output, and the real command on
a pty."""

import json
import os
import sys

import pexpect
import pytest
from textual.widgets._toast import Toast

from decide import choose
from decide.choose import LETTERS, ChooseApp, parse_options, run
from decide.common import EXIT_ANSWERED, EXIT_CANCELLED, EXIT_INPUT, EXIT_OUTPUT, Unusable, join_options

QUESTION = "Where do we meet?"
OPTIONS = ["the office", "the park", "online"]
TEXT = f"{QUESTION}\n- the office\n- the park\n- online\n"


def app(options=OPTIONS, context="", arm=0):
    return ChooseApp(QUESTION, context, options, arm=arm)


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


# ---- keys ----


@pytest.mark.parametrize("key, answer", [("a", "the office"), ("b", "the park"), ("c", "online"), ("B", "the park")])
async def test_one_letter_picks_its_option(key, answer):
    assert await press(app(), key) == {"screen": "choose", "question": QUESTION, "answer": answer}


def test_the_letters_skip_q_and_e():
    assert len(LETTERS) == 24
    assert "q" not in LETTERS and "e" not in LETTERS
    assert LETTERS[:5] == ("a", "b", "c", "d", "f")
    assert LETTERS[-1] == "z"


async def test_e_is_no_option_and_f_is_the_fifth():
    options = [f"option {n}" for n in range(1, 7)]
    screen = app(options)
    editing(screen, None)  # e opens the editor, which fails: nothing changes
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert screen.is_running  # e picks nothing and does not cancel
        await pilot.press("f")
        await pilot.pause()
    assert screen.return_value["answer"] == "option 5"


async def test_a_letter_past_the_options_does_nothing():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("d", "z", "D")
        await pilot.pause()
        assert screen.is_running
        assert screen.return_value is None
        await pilot.press("c")
        await pilot.pause()
    assert screen.return_value["answer"] == "online"


@pytest.mark.parametrize("keys", [("q",), ("Q",), ("escape",), ("ctrl+c",)])
async def test_cancel_returns_nothing(keys):
    assert await press(app(), *keys) is None


async def test_the_first_pick_is_the_only_one():
    """Two picks before the screen has closed (keys typed ahead, a double tap): the first one stands."""
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.action_pick("b")
        screen.action_pick("a")
        screen.action_back()
        await pilot.pause()
    assert screen.return_value["answer"] == "the park"


async def test_keys_are_ignored_until_armed():
    """A stray key from the pane before must not answer: nothing counts before `ready_at`, everything after."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("a", "b", "c", "q", "escape")
        await pilot.pause()
        assert screen.return_value is None
        assert screen.is_running  # not even q or esc cancelled it
        screen.ready_at = 0  # time passes
        await pilot.press("c")
        await pilot.pause()
    assert screen.return_value["answer"] == "online"


async def test_ctrl_c_cancels_even_before_it_is_armed():
    """Leaving is always allowed: only answers need the guard."""
    screen = app(arm=3600)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("ctrl+c")
        await pilot.pause()
    assert not screen.is_running
    assert screen.return_value is None


# ---- what the screen shows ----


async def test_the_options_are_shown_with_their_letters():
    screen = app(context="We are four.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert str(screen.query_one("#question").render()) == QUESTION
        assert str(screen.query_one("#context").render()) == "We are four."
        assert str(screen.query_one("#options").render()) == "a  the office\nb  the park\nc  online"
        assert str(screen.query_one("#keys").render()).split() == ["a-c", "pick", "e", "edit", "q", "cancel"]


async def test_no_context_box_without_context():
    screen = app()
    async with screen.run_test(size=(80, 24)):
        assert not screen.query("#context")


async def test_brackets_are_shown_as_written():
    """`[b]`, `[d]` and `[i]` are Textual markup: a question about keys or types must not lose them."""
    screen = ChooseApp("Is [b] better than [e]?", "keys [d] and list[int]", ["[i] first", "[u] second"], arm=0)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert str(screen.query_one("#question").render()) == "Is [b] better than [e]?"
        assert str(screen.query_one("#context").render()) == "keys [d] and list[int]"
        assert str(screen.query_one("#options").render()) == "a  [i] first\nb  [u] second"


async def test_24_options_fit_80x24_by_scrolling():
    """The most options there are letters for: the keys stay on screen, say the list scrolls, and z picks the last."""
    options = [f"option {n}" for n in range(1, 25)]
    screen = app(options, context="Some context.\nOn two lines.")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        card, keys = screen.query_one("#card"), screen.query_one("#keys")
        assert card.max_scroll_y > 0
        assert keys.region.bottom <= 24
        assert "scroll" in str(keys.render())
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y
        await pilot.press("z")
        await pilot.pause()
    assert screen.return_value["answer"] == "option 24"


async def test_a_short_list_does_not_say_scroll():
    screen = app()
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.pause()
        assert "scroll" not in str(screen.query_one("#keys").render())


# ---- the e key ----


async def test_e_edits_the_text_and_the_screen_shows_it_and_picks_from_it():
    screen = app(context="We are four.")
    given = editing(screen, "Where do we eat?\n\nWe are five.\n\n- the cafe\n- the park\n- online\n- home")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Where do we eat?"
        assert shown(screen, "#context") == "We are five."
        assert shown(screen, "#options") == "a  the cafe\nb  the park\nc  online\nd  home"
        assert shown(screen, "#keys").split()[:2] == ["a-d", "pick"]
        await pilot.press("d")
        await pilot.pause()
    # the editor was given the text as the input has it: question, context, bullets, a blank line between the parts
    assert given == [("Where do we meet?\n\nWe are four.\n\n- the office\n- the park\n- online", "options.md")]
    # the answer is to the edited question, and an option the caller never sent
    assert screen.return_value == {"screen": "choose", "question": "Where do we eat?", "answer": "home"}


async def test_e_can_give_a_context_and_take_it_away_again():
    screen = app()
    given = editing(screen, "Where?\nIt is late.\n- here\n- there", "Where?\n* here\n* there")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#context") == "It is late."
        await pilot.press("e")  # armed at once: the test screen has no delay
        await pilot.pause()
        assert not screen.query("#context")
        assert shown(screen, "#options") == "a  here\nb  there"
    assert [text for text, _ in given] == [
        "Where do we meet?\n\n- the office\n- the park\n- online",
        "Where?\n\nIt is late.\n\n- here\n- there",
    ]


async def test_e_shows_brackets_as_written_and_keeps_them_in_the_answer():
    screen = app()
    editing(screen, "Is [b] better than [e]?\n\nkeys [d] and list[int]\n\n- [i] first\n- [u] second")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == "Is [b] better than [e]?"
        assert shown(screen, "#context") == "keys [d] and list[int]"
        assert shown(screen, "#options") == "a  [i] first\nb  [u] second"
        await pilot.press("b")
        await pilot.pause()
    assert screen.return_value["answer"] == "[u] second"


@pytest.mark.parametrize(
    "reply, said",
    [
        (None, None),  # the editor failed or was left with :cq: it says so itself
        ("Where do we meet?\n- only one", "1 option"),
        ("Where do we meet?\n- the park\n- the park", "there twice"),
        ("Where do we meet?\n- the park\n-\n- online", "option 2 is empty"),
        ("- the park\n- online", "first line is the question"),
        ("Where?\n" + "\n".join(f"- option {n}" for n in range(1, 26)), "at most 24"),
        ("   \n\n", "empty"),
        ("Where do we meet?\n\n*  the office \n+ the park\n- online\n\n", None),  # nothing changed but white space
    ],
)
async def test_e_keeps_the_screen_when_nothing_usable_came_back(reply, said):
    screen = app()
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert shown(screen, "#question") == QUESTION
        assert shown(screen, "#options") == "a  the office\nb  the park\nc  online"
        notices = [note.message for note in screen._notifications]
        assert bool(notices) == bool(said) and (said is None or said in notices[0])
        await pilot.press("b")
        await pilot.pause()
    assert screen.return_value == {"screen": "choose", "question": QUESTION, "answer": "the park"}


async def test_a_refusal_with_brackets_in_it_is_said_as_written():
    """The toast quotes the option: `[b]` must not be read as markup (it vanished, and `[/` could raise)."""
    screen = app()
    editing(screen, "Where?\n- [b]\n- [b]")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        (notice,) = screen._notifications
        assert not notice.markup
        assert "[b]" in notice.message
        assert "[b]" in Toast(notice).render().plain
        assert screen.is_running


async def test_e_on_a_long_list_keeps_scrolling_and_the_keys_line_true():
    """The card is built again: it needs the focus for up and down, and the keys line must say `scroll` again."""
    many = "Which one?\n\n" + "\n".join(f"- option {n}" for n in range(1, 25))
    screen = app()
    editing(screen, many, "Which one?\n- one\n- two")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        card = screen.query_one("#card")
        assert card.max_scroll_y > 0
        assert "scroll" in shown(screen, "#keys")
        await pilot.press("end")
        await pilot.pause()
        assert card.scroll_y == card.max_scroll_y
        await pilot.press("e")  # and back to a list that fits
        await pilot.pause()
        assert "scroll" not in shown(screen, "#keys")
        await pilot.press("b")
        await pilot.pause()
    assert screen.return_value["answer"] == "two"


async def test_e_does_nothing_before_the_screen_is_armed_or_after_a_pick():
    screen = app(arm=3600)
    given = editing(screen, "never used")
    async with screen.run_test(size=(80, 24)) as pilot:
        await pilot.press("e")
        await pilot.pause()
        assert given == []
        screen.ready_at = 0
        screen.action_pick("a")
        await screen.action_edit()  # a pick is made: the screen is closing
    assert given == []
    assert screen.return_value["answer"] == "the office"


@pytest.mark.parametrize("reply", [None, "Where?\n- here\n- there"])
async def test_the_keys_are_ignored_again_after_the_editor_closes(reply):
    """The editor's last keys (`:wq` and its enter, a letter typed ahead) must not pick for the person."""
    screen = app(arm=3600)
    editing(screen, reply)
    async with screen.run_test(size=(80, 24)) as pilot:
        screen.ready_at = 0  # the opening delay is over
        await pilot.press("e")
        await pilot.pause()
        assert not screen.armed
        await pilot.press("a", "b", "q", "escape")
        await pilot.pause()
        assert screen.is_running and screen.return_value is None
        screen.ready_at = 0  # time passes
        await pilot.press("b")
        await pilot.pause()
    assert screen.return_value["answer"] == ("there" if reply else "the park")


# ---- reading the options ----


def test_parse_options():
    text = "Where do we meet?\nWe are four.\n- the office\n* the park\n+   online,  at  noon \n\nIt is cold.\n---"
    assert parse_options(text) == (
        "Where do we meet?",
        "We are four.\n\nIt is cold.\n---",
        ["the office", "the park", "online, at noon"],
    )


@pytest.mark.parametrize(
    "text, why",
    [
        ("Where?\n- only one", "1 option"),
        ("Where?\nno bullets at all", "0 options"),
        ("Where?\n- here\n-\n- there", "option 2 is empty"),
        ("Where?\n- here\n-   \n- there", "option 2 is empty"),
        ("Where?\n- here\n- there\n-  here ", "'here' is there twice"),
        ("- here\n- there\n- elsewhere", "the first line is the question"),
        ("Where?\n" + "\n".join(f"- place {n}" for n in range(25)), "25 options: at most 24"),
    ],
)
def test_parse_options_refuses_what_is_no_choice(text, why):
    with pytest.raises(Unusable) as refused:
        parse_options(text)
    assert refused.value.code == EXIT_INPUT
    assert why in str(refused.value)


@pytest.mark.parametrize(
    "text",
    [
        "Where do we meet?\n- the office\n- the park",
        "Where?\nWe are four.\n- the office\n* the park\n+   online,  at  noon \n\nIt is cold.\n---",  # context all around
        "Where?\n\nOne.\n\n\nTwo.\n- here\n- there",  # a blank line inside the context
        "Where?\n- ---\n- - a dash\n- [b] and [/]\n- * star",  # options that look like something else
        "Where?\n  - a\n\t* b",
    ],
)
def test_join_options_is_the_inverse_of_parse_options(text):
    """What the editor is given must read back as the same choice, or an edit that changes nothing would change it."""
    parsed = parse_options(text)
    assert parse_options(join_options(*parsed)) == parsed


def test_join_options_puts_a_blank_line_between_the_parts():
    assert join_options("Q?", "", ["a", "b"]) == "Q?\n\n- a\n- b"
    assert join_options("Q?", "Some.\nContext.", ["a", "b"]) == "Q?\n\nSome.\nContext.\n\n- a\n- b"


def test_24_options_are_accepted():
    _, _, options = parse_options("Where?\n" + "\n".join(f"- place {n}" for n in range(24)))
    assert len(options) == 24


# ---- input and output ----


def write(tmp_path, text=TEXT):
    path = tmp_path / "q.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_a_text_that_is_no_choice_is_refused_before_any_screen(tmp_path, capsys):
    question = write(tmp_path, "Where?\n- only here\n")
    assert run([str(question), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "a choice needs two or more" in capsys.readouterr().err


def test_an_empty_text_is_refused(tmp_path, capsys):
    question = write(tmp_path, " \n\n")
    assert run([str(question), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "empty" in capsys.readouterr().err


def test_a_missing_file_is_refused(tmp_path, capsys):
    assert run([str(tmp_path / "nope.txt"), "-o", str(tmp_path / "out.json")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err


def test_an_unwritable_output_is_refused_before_asking(tmp_path, capsys):
    question = write(tmp_path)
    assert run([str(question), "-o", str(tmp_path / "missing-folder" / "out.json")]) == EXIT_OUTPUT
    assert "not a writable folder" in capsys.readouterr().err


def test_the_output_option_is_required(tmp_path):
    with pytest.raises(SystemExit) as stop:
        run([str(write(tmp_path))])
    assert stop.value.code == 2


def test_run_writes_the_choice_and_exits_0(tmp_path, monkeypatch):
    """`run` end to end with the terminal part stubbed: what the app returns is what lands in the file."""
    out = tmp_path / "out.json"
    monkeypatch.setattr(choose, "reattach_terminal", lambda: None)
    monkeypatch.setattr(ChooseApp, "run", lambda self, **kw: {"screen": "choose", "answer": self.options[1]})
    assert run([str(write(tmp_path)), "-o", str(out)]) == EXIT_ANSWERED
    assert json.loads(out.read_text()) == {"screen": "choose", "answer": "the park"}


def test_run_cancelled_writes_nothing(tmp_path, monkeypatch):
    out = tmp_path / "out.json"
    monkeypatch.setattr(choose, "reattach_terminal", lambda: None)
    monkeypatch.setattr(ChooseApp, "run", lambda self, **kw: None)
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


def test_real_terminal_with_a_question_file(tmp_path):
    write(tmp_path, f"{QUESTION}\nWe are four.\n- the office\n- the park\n- online\n")
    child = spawn(tmp_path, f"{sys.executable} -m decide.choose q.txt -o out.json")
    child.expect("Where do we meet")
    child.expect("We are four")
    child.expect("online")
    child.expect(pexpect.TIMEOUT, timeout=0.5)  # past the arm delay (0.2 s; the delay itself is tested with the pilot)
    child.send("b")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == {
        "screen": "choose",
        "question": QUESTION,
        "answer": "the park",
    }


def test_real_terminal_with_the_options_piped_in(tmp_path):
    """stdin is the text, not the keyboard: the screen must take its keys from the terminal."""
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- the office\\n- the park\\n- online\\n' | "
        f"{sys.executable} -m decide.choose -o out.json",
    )
    child.expect("Where do we meet")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("c")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text())["answer"] == "online"


def test_real_terminal_with_24_options_picks_the_last(tmp_path):
    write(tmp_path, "Which one?\n" + "\n".join(f"- place {n}" for n in range(1, 25)) + "\n")
    child = spawn(tmp_path, f"{sys.executable} -m decide.choose q.txt -o out.json")
    child.expect("Which one")
    child.expect("scroll")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("z")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text())["answer"] == "place 24"


def test_real_terminal_cancel_writes_nothing_and_exits_1(tmp_path):
    write(tmp_path)
    child = spawn(tmp_path, f"{sys.executable} -m decide.choose q.txt -o out.json")
    child.expect("Where do we meet")
    child.expect(pexpect.TIMEOUT, timeout=0.5)
    child.send("q")
    assert finish(child) == EXIT_CANCELLED
    assert not (tmp_path / "out.json").exists()


FAKE_EDITOR = """#!/bin/sh
cp "$1" seen.txt
basename "$1" > name.txt
if [ -t 0 ]; then touch has-a-terminal; fi
printf 'Where do we eat?\\n\\nWe are five.\\n\\n- the cafe\\n- the park\\n- online\\n- home\\n' > "$1"
sleep 0.5
"""


def test_real_terminal_e_edits_the_options_and_the_editor_keys_do_not_pick(tmp_path):
    """The editor gets the pane (with a keyboard: the options came in on a pipe), and a letter typed while it runs or
    right after it closes picks nothing: only one after the arm delay does, from the edited list."""
    editor = tmp_path / "editor.sh"
    editor.write_text(FAKE_EDITOR)
    editor.chmod(0o755)
    child = spawn(
        tmp_path,
        f"printf '{QUESTION}\\n- the office\\n- the park\\n- online\\n' | {sys.executable} -m decide.choose -o out.json",
        DECIDE_ARM="0.5",
        VISUAL=str(editor),
    )
    child.expect("Where do we meet")
    child.expect(pexpect.TIMEOUT, timeout=0.8)  # past the arm delay
    child.send("e")
    child.expect(pexpect.TIMEOUT, timeout=0.2)  # the editor is running now (it takes half a second)
    child.send("a")  # typed into the editor's last moments
    child.expect("Where do we eat")  # the screen is back with the edited text
    child.expect("We are five")
    child.expect("the cafe")
    child.send("a")  # typed right after it closed
    child.expect(pexpect.TIMEOUT, timeout=1.0)
    assert child.isalive()  # nothing picked
    child.send("d")
    assert finish(child) == EXIT_ANSWERED
    assert json.loads((tmp_path / "out.json").read_text()) == {
        "screen": "choose",
        "question": "Where do we eat?",
        "answer": "home",
    }
    assert (tmp_path / "seen.txt").read_text() == f"{QUESTION}\n\n- the office\n- the park\n- online"
    assert (tmp_path / "name.txt").read_text().strip() == "options.md"
    assert (tmp_path / "has-a-terminal").exists()
