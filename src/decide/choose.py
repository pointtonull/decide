"""decide-choose: ask the person to pick one of several options in the terminal and write the choice as JSON.

    decide-choose --output choice.json question.txt
    printf 'Where do we meet?\\n- the office\\n- the park\\n- online\\n' | decide-choose --output choice.json

The text holds the question and its options. The first line is the question, shown in bold; every line that is a
bullet (`- `, `* ` or `+ `) is an option, in order; any other line is context, shown dimmed under the question. Each
option gets a letter, a to z without q and e (q cancels, e edits the options), so at most 24 options.
The answer is a file:

    {"screen": "choose", "question": "Where do we meet?", "answer": "the park"}

`answer` is the text of the option picked, as it was given. Fewer than two options, an empty or repeated one, or more
than 24 are refused (exit 2). Exit codes are in `decide.common`: 0 answered, 1 cancelled with nothing written, 2 bad
input, 3 bad output or no terminal.

Keys:
  a, b, c, ...  pick the option with that letter (capitals too)
  e             edit the question, its context and the options as this same text, in $VISUAL, else $EDITOR, else nvim;
                the screen shows what comes back, and the answer is one of those options, so it can be one the caller
                never sent. Nothing changes when the editor fails, the text is no choice (the reason is said in a
                toast) or it differs only in white space
  up, down      scroll, when the options do not fit
  q, esc        cancel: nothing is written
  ctrl+c        cancel as well

The first moments after the screen opens, and after the editor closes, ignore keys (DECIDE_ARM sets how long, in
seconds), so a stray key from the pane before, or from the editor's last moments, cannot pick.
"""

import argparse
import string
import sys

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Static

from decide import common
from decide.common import (
    DARK,
    EXIT_INPUT,
    ArmedApp,
    Unusable,
    check_output,
    hint,
    read_text,
    reattach_terminal,
    run_app,
)

LETTERS = tuple(letter for letter in string.ascii_lowercase if letter not in "qe")


def parse_options(text):
    """The text as `(question, context, options)`; `Unusable` (exit 2) when it is not a choice, or has more options
    than there are letters."""
    question, context, options = common.parse_options(text)
    if len(options) > len(LETTERS):
        raise Unusable(EXIT_INPUT, f"{len(options)} options: at most {len(LETTERS)} fit the letters a to z")
    return question, context, options


def option_lines(options):
    out = Text()
    for letter, option in zip(LETTERS, options):
        out.append("\n" if out else "")
        out.append(letter, style="bold #cccccc")
        out.append(f"  {option}")
    return out


class ChooseApp(ArmedApp):
    CSS = (
        DARK
        + """
    #card { max-height: 80vh; }
    #card:focus { background-tint: 0%; }
    #question { text-style: bold; width: 100%; }
    #context { color: #aaaaaa; margin-top: 1; width: 100%; }
    #options { margin-top: 1; width: 100%; }
    """
    )
    BINDINGS = [
        *(Binding(f"{letter},{letter.upper()}", f"pick('{letter}')", show=False) for letter in LETTERS),
        Binding("e,E", "edit", show=False),
        Binding("q,Q,escape", "back", "cancel"),
        Binding("ctrl+c,ctrl+q", "cancel", "cancel", priority=True),
    ]

    def __init__(self, question, context, options, **kwargs):
        super().__init__(**kwargs)
        self.question, self.context, self.options = question, context, list(options)
        self.done = False  # an option was picked: no second one, whatever is pressed before the screen closes

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="card"):
            yield Static(self.question, id="question", markup=False)  # `[b]` in a question is text, not bold
            if self.context:
                yield Static(self.context, id="context", markup=False)
            yield Static(option_lines(self.options), id="options")
        yield Static(self.keys(scrolls=False), id="keys")

    def on_mount(self):
        # ArmedApp's on_mount, which starts the arm clock, runs too (Textual calls both). The card is the one widget
        # that takes focus, so Textual focuses it: up and down scroll a list that does not fit.
        self.call_after_refresh(self.show_keys)

    def on_resize(self):
        self.call_after_refresh(self.show_keys)

    def keys(self, scrolls):
        letters = f"{LETTERS[0]}-{LETTERS[len(self.options) - 1]}"
        return hint(((letters, "pick"), ("e", "edit"), *((("↑↓", "scroll"),) if scrolls else ()), ("q", "cancel")))

    def show_keys(self):
        cards, keys = self.query("#card"), self.query("#keys")
        if not cards or not keys:  # a refresh queued before the screen closed can run after its widgets are gone
            return
        keys.first(Static).update(self.keys(scrolls=cards.first(VerticalScroll).max_scroll_y > 0))

    def action_pick(self, letter):
        index = LETTERS.index(letter)
        if self.armed and not self.done and index < len(self.options):
            self.done = True
            self.exit({"screen": "choose", "question": self.question, "answer": self.options[index]})

    async def action_edit(self):
        """e: the question, the context and the options open in the editor; the screen then shows what came back. An
        edit that changes nothing, fails or is no choice leaves the screen as it was."""
        if not self.armed or self.done:
            return
        edited = self.edit_options(self.question, self.context, self.options, parse_options)
        if edited is None:
            return
        self.question, self.context, options = edited
        self.options = list(options)
        await self.recompose()
        self.query_one("#card", VerticalScroll).focus()  # the new card is not focused by itself: up and down scroll it
        self.call_after_refresh(self.show_keys)

    def action_back(self):
        if self.armed and not self.done:
            self.action_cancel()


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-choose",
        description="Ask the person to pick one of several options in the terminal; write the choice as JSON.",
        epilog="Exit codes: 0 answered, 1 cancelled (nothing written), 2 bad input, 3 bad output or no terminal.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="file with the question and its options as bullets (default or '-': stdin)",
    )
    parser.add_argument("-o", "--output", required=True, help="JSON file to write the choice to")
    return parser.parse_args(argv)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.input == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no question: give a file, or pipe the text in")
        check_output(args.output)
        question, context, options = parse_options(read_text(args.input))
        reattach_terminal()
    except Unusable as error:
        print(f"decide-choose: {error}", file=sys.stderr)
        return error.code
    return run_app(ChooseApp(question, context, options), args.output)


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
