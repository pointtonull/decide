"""decide-yesno: ask one yes/no question in the terminal and write the answer as JSON.

    decide-yesno --output answer.json question.txt
    echo "Is a week enough to try it?" | decide-yesno --output answer.json

The text is the question: its first line is shown in bold, the rest as context under it. The answer is a file:

    {"screen": "yesno", "question": "Is a week enough to try it?", "answer": "depends", "note": "on the budget"}

`answer` is "yes", "no" or "depends"; `note` is what "depends" hangs on, or null (always null for yes and no).
Exit codes are in `decide.common`: 0 answered, 1 cancelled with nothing written, 2 bad input, 3 bad output or no terminal.

Keys:
  y         yes
  n         no
  d         depends: a line asks "depends on what?"; enter confirms (empty is fine), esc goes back to the question
  q, esc    cancel: nothing is written
  ctrl+c    cancel as well

The first moments after the screen opens ignore keys (DECIDE_ARM sets how long, in seconds), so a stray key from the
pane before cannot answer.
"""

import argparse
import sys

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.widgets import Input, Static

from decide.common import (
    DARK,
    EXIT_INPUT,
    ArmedApp,
    Unusable,
    check_output,
    read_text,
    reattach_terminal,
    run_app,
)

ANSWER_KEYS = (("y", "yes"), ("n", "no"), ("d", "depends"), ("q", "cancel"))
NOTE_KEYS = (("enter", "confirm"), ("esc", "back"))


def split_question(text):
    """The text as `(question, context)`: the first line, and what follows it."""
    question, _, context = text.strip().partition("\n")
    return question.strip(), context.strip()


def hint(keys):
    out = Text()
    for key, what in keys:
        out.append(key, style="bold #cccccc")
        out.append(f" {what}   ")
    return out


class YesNoApp(ArmedApp):
    CSS = (
        DARK
        + """
    #question { text-style: bold; width: 100%; }
    #context { color: #aaaaaa; margin-top: 1; width: 100%; }
    #note { margin-top: 1; }
    """
    )
    BINDINGS = [
        Binding("y,Y", "answer('yes')", "yes"),
        Binding("n,N", "answer('no')", "no"),
        Binding("d,D", "depends", "depends"),
        Binding("q,Q,escape", "back", "cancel"),
        Binding("ctrl+c,ctrl+q", "cancel", "cancel", priority=True),
    ]

    def __init__(self, text, **kwargs):
        super().__init__(**kwargs)
        self.question, self.context = split_question(text)
        self.noting = False  # the "depends on what?" line is open
        self.done = False  # an answer was given: no second one, whatever is pressed before the screen closes

    def compose(self) -> ComposeResult:
        with Vertical(id="card"):
            yield Static(self.question, id="question")
            if self.context:
                yield Static(self.context, id="context")
        yield Static(hint(ANSWER_KEYS), id="keys")

    def conclude(self, answer, note=None):
        self.done = True
        self.exit({"screen": "yesno", "question": self.question, "answer": answer, "note": note})

    def action_answer(self, answer):
        if self.armed and not self.done and not self.noting:
            self.conclude(answer)

    async def action_depends(self):
        if not self.armed or self.done or self.noting:
            return
        self.noting = True
        note = Input(placeholder="depends on what?", id="note")
        await self.query_one("#card").mount(note)
        note.focus()
        self.query_one("#keys", Static).update(hint(NOTE_KEYS))

    async def action_back(self):
        """esc: close the "depends on what?" line, or cancel when it is not open. (`q` and esc reach here only when
        the line is not taking text: while it is open it keeps every printable key, `q` included.)"""
        if self.done or not self.armed:
            return
        if not self.noting:
            self.action_cancel()
            return
        self.noting = False
        await self.query_one("#note").remove()
        self.query_one("#keys", Static).update(hint(ANSWER_KEYS))

    def on_input_submitted(self, event):
        if self.noting and not self.done:
            self.conclude("depends", event.value.strip() or None)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-yesno",
        description="Ask one yes/no question in the terminal; write the answer as JSON.",
        epilog="Exit codes: 0 answered, 1 cancelled (nothing written), 2 bad input, 3 bad output or no terminal.",
    )
    parser.add_argument("input", nargs="?", default="-", help="file with the question (default or '-': stdin)")
    parser.add_argument("-o", "--output", required=True, help="JSON file to write the answer to")
    return parser.parse_args(argv)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.input == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no question: give a file, or pipe the text in")
        check_output(args.output)
        text = read_text(args.input)
        reattach_terminal()
    except Unusable as error:
        print(f"decide-yesno: {error}", file=sys.stderr)
        return error.code
    return run_app(YesNoApp(text), args.output)


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
