"""decide-bisect: narrow a list of options by halves in the terminal and write what is left as JSON.

    decide-bisect --output narrowed.json question.txt
    printf 'Which name?\\n- Aurora\\n- Borealis\\n- Cirrus\\n- Drift\\n' | decide-bisect --output narrowed.json

This is the halving mode: the text is the same as for `decide-choose` (the first line is the question, every bullet
line is an option, any other line is context) but there is no cap of 24, since a long list is what halving is for. The
screen splits the options still standing into a first half (`a`) and a second half (`b`), in the order given; when the
count is odd the first half has the extra one. Keeping a half drops the other one, and the screen splits what is left.
It ends by itself at one option, or earlier when the person stops with what is left as a shortlist. The answer is a file:

    {"screen": "bisect", "mode": "halving", "question": "Which name?", "answer": ["Cirrus"],
     "steps": [{"kept": "second", "dropped": ["Aurora", "Borealis"]}]}

`answer` is a list: the options still standing, in the order given (one when it ran to the end). `steps` says what each
step kept (`first` or `second`) and dropped, oldest first; a step that was undone is not there. Fewer than two
options, an empty or repeated one are refused (exit 2). Exit codes are in `decide.common`: 0 answered, 1 cancelled
with nothing written, 2 bad input, 3 bad output or no terminal.

Keys:
  a         keep the first half, drop the second
  b         keep the second half, drop the first
  u         undo the last step (shown only when there is one)
  s         stop here: what is left is the answer
  up, down  scroll, when the options do not fit
  q, esc    cancel: nothing is written
  ctrl+c    cancel as well

The first moments after the screen opens ignore keys (DECIDE_ARM sets how long, in seconds), and so do the moments after
every step, so a stray key from the pane before, or a double tap, cannot drop two halves.
"""

import argparse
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


def halves(options):
    """The options as `(first, second)`, in order; the first has the extra one when the count is odd."""
    middle = (len(options) + 1) // 2
    return options[:middle], options[middle:]


def steps_to_go(count):
    """The most steps it takes to get from `count` options to one: ceil(log2(count))."""
    return (count - 1).bit_length()


def half_lines(key, options):
    out = Text()
    out.append(key, style="bold #cccccc")
    out.append("  keep this one" if len(options) == 1 else f"  keep these {len(options)}", style="bold")
    for option in options:
        out.append(f"\n      {option}")
    return out


class HalvingApp(ArmedApp):
    CSS = (
        DARK
        + """
    #card { max-height: 90vh; }
    #card:focus { background-tint: 0%; }
    #question { text-style: bold; width: 100%; }
    #context { color: #aaaaaa; margin-top: 1; width: 100%; }
    #status { color: #888888; margin-top: 1; width: 100%; }
    #first, #second { margin-top: 1; width: 100%; }
    """
    )
    BINDINGS = [
        Binding("a,A", "keep('first')", show=False),
        Binding("b,B", "keep('second')", show=False),
        Binding("u,U", "undo", show=False),
        Binding("s,S", "stop", show=False),
        Binding("q,Q,escape", "back", "cancel"),
        Binding("ctrl+c,ctrl+q", "cancel", "cancel", priority=True),
    ]

    def __init__(self, question, context, options, **kwargs):
        super().__init__(**kwargs)
        self.question, self.context = question, context
        self.remaining = list(options)
        self.history = []  # one `(side, dropped, before)` per step that stands, oldest first
        self.done = False  # the screen is closing with its answer: nothing else counts, whatever is pressed

    def compose(self) -> ComposeResult:
        first, second = halves(self.remaining)
        with VerticalScroll(id="card"):
            yield Static(self.question, id="question", markup=False)  # `[b]` in a question is text, not bold
            if self.context:
                yield Static(self.context, id="context", markup=False)
            yield Static(self.status(), id="status")
            yield Static(half_lines("a", first), id="first")
            yield Static(half_lines("b", second), id="second")
        yield Static(self.keys(scrolls=False), id="keys")

    def on_mount(self):
        # ArmedApp's on_mount, which starts the arm clock, runs too (Textual calls both).
        self.call_after_refresh(self.show_keys)

    def on_resize(self):
        self.call_after_refresh(self.show_keys)

    def status(self):
        count = len(self.remaining)
        steps = steps_to_go(count)
        return Text(f"{count} options left, {steps} step{'s' * (steps != 1)} at most")

    def keys(self, scrolls):
        return hint(
            (
                ("a", "keep first"),
                ("b", "keep second"),
                *((("u", "undo"),) if self.history else ()),
                ("s", "stop here"),
                *((("↑↓", "scroll"),) if scrolls else ()),
                ("q", "cancel"),
            )
        )

    def show_keys(self):
        cards = self.query("#card")
        if not cards:  # a refresh queued before the screen closed can run after its widgets are gone
            return
        self.query_one("#keys", Static).update(self.keys(scrolls=cards.first(VerticalScroll).max_scroll_y > 0))

    def show_step(self):
        """Draw what is left: the status, the two halves, back at the top, and the keys that fit now."""
        first, second = halves(self.remaining)
        self.query_one("#status", Static).update(self.status())
        self.query_one("#first", Static).update(half_lines("a", first))
        self.query_one("#second", Static).update(half_lines("b", second))
        self.query_one("#card", VerticalScroll).scroll_home(animate=False)
        self.call_after_refresh(self.show_keys)

    def finish(self):
        self.done = True
        self.exit(
            {
                "screen": "bisect",
                "mode": "halving",
                "question": self.question,
                "answer": list(self.remaining),
                "steps": [{"kept": side, "dropped": dropped} for side, dropped, _ in self.history],
            }
        )

    def action_keep(self, side):
        if not self.armed or self.done:
            return
        first, second = halves(self.remaining)
        kept, dropped = (first, second) if side == "first" else (second, first)
        self.history.append((side, dropped, self.remaining))
        self.remaining = kept
        if len(kept) == 1:
            self.finish()
            return
        self.arm()  # the keys typed while the new halves are being read are not for them
        self.show_step()

    def action_undo(self):
        if not self.armed or self.done or not self.history:
            return
        _, _, self.remaining = self.history.pop()
        self.arm()
        self.show_step()

    def action_stop(self):
        if self.armed and not self.done:
            self.finish()

    def action_back(self):
        if self.armed and not self.done:
            self.action_cancel()


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-bisect",
        description="Narrow a list of options by halves in the terminal; write what is left as JSON.",
        epilog="Exit codes: 0 answered, 1 cancelled (nothing written), 2 bad input, 3 bad output or no terminal.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="file with the question and its options as bullets (default or '-': stdin)",
    )
    parser.add_argument("-o", "--output", required=True, help="JSON file to write what is left to")
    return parser.parse_args(argv)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.input == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no question: give a file, or pipe the text in")
        check_output(args.output)
        question, context, options = common.parse_options(read_text(args.input))
        reattach_terminal()
    except Unusable as error:
        print(f"decide-bisect: {error}", file=sys.stderr)
        return error.code
    return run_app(HalvingApp(question, context, options), args.output)


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
