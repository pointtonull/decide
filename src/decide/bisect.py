"""decide-bisect: narrow a list of options in the terminal, by halves or to a threshold, and write what is left as JSON.

    decide-bisect --output narrowed.json question.txt
    printf 'Which name?\\n- Aurora\\n- Borealis\\n- Cirrus\\n- Drift\\n' | decide-bisect --output narrowed.json
    decide-bisect --mode threshold --output turn.json scale.txt

The text is the same as for `decide-choose` in both modes (the first line is the question, every bullet line is an
option, any other line is context), but there is no cap of 24, since a long list is what bisecting is for. Fewer than
two options, an empty or repeated one are refused (exit 2). Exit codes are in `decide.common`: 0 answered, 1 cancelled
with nothing written, 2 bad input, 3 bad output or no terminal.

Halving (the default, `--mode halving`): the screen splits the options still standing into a first half (`a`) and a
second half (`b`), in the order given; when the count is odd the first half has the extra one. Keeping a half drops the
other one, and the screen splits what is left. It ends by itself at one option, or earlier when the person stops with
what is left as a shortlist. The answer is a file:

    {"screen": "bisect", "mode": "halving", "question": "Which name?", "answer": ["Cirrus"],
     "steps": [{"kept": "second", "dropped": ["Aurora", "Borealis"]}]}

`answer` is a list: the options still standing, in the order given (one when it ran to the end). `steps` says what each
step kept (`first` or `second`) and dropped, oldest first; a step that was undone is not there.

Threshold (`--mode threshold`): the options are points on an ordered scale, running from where the answer to the
question is yes (the first) to where it is no (the last). The screen asks the question at the point in the middle of
those still undecided: a yes settles it and every point before it as yes, a no settles it and every point after it as
no. It ends by itself when every point is settled, or earlier when the person stops. The answer is a file:

    {"screen": "bisect", "mode": "threshold", "question": "Is the wait acceptable?",
     "answer": {"last_yes": "2 weeks", "first_no": "1 month", "undecided": []},
     "steps": [{"point": "1 week", "answer": "yes"}, {"point": "1 month", "answer": "no"}, ...]}

The answer turns between `last_yes` and `first_no`. `last_yes` is null when no point is a yes, `first_no` is null when
none is a no, and `undecided` lists the points between them that were not settled (empty when it ran to the end).
`steps` are the points asked and what was answered, oldest first; a step that was undone is not there. The screen cannot
tell an answer that contradicts an earlier one (a yes after a no further up the scale): undo is the way back.

Keys, in both modes:
  u         undo the last step (shown only when there is one)
  s         stop here: what is not settled is left as it is
  up, down  scroll, when the options do not fit
  q, esc    cancel: nothing is written
  ctrl+c    cancel as well
Halving: `a` keeps the first half, `b` the second. Threshold: `y` says yes at the point asked, `n` says no.

The first moments after the screen opens ignore keys (DECIDE_ARM sets how long, in seconds), and so do the moments after
every step, so a stray key from the pane before, or a double tap, cannot settle two steps.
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

CARD = (
    DARK
    + """
#card { max-height: 90vh; }
#card:focus { background-tint: 0%; }
#question { text-style: bold; width: 100%; }
#context { color: #aaaaaa; margin-top: 1; width: 100%; }
#status { color: #888888; margin-top: 1; width: 100%; }
"""
)


def plural(count, word):
    return f"{count} {word}{'s' * (count != 1)}"


def halves(options):
    """The options as `(first, second)`, in order; the first has the extra one when the count is odd."""
    middle = (len(options) + 1) // 2
    return options[:middle], options[middle:]


def steps_to_go(count):
    """The most steps it takes to get from `count` options to one: ceil(log2(count))."""
    return (count - 1).bit_length()


def probe(low, high):
    """The point to ask about when the points before `low` are settled as yes and those from `high` on as no: the
    middle of the ones left (the earlier of two middles). Only when something is left, that is `low < high`."""
    return low + (high - low - 1) // 2


def asks_to_go(undecided):
    """The most questions it takes to settle `undecided` points: the answer turns at one of `undecided + 1` places, so
    ceil(log2(undecided + 1)). Not halving's count: there a last option is left standing, here the turn can be at
    either end."""
    return undecided.bit_length()


class BisectApp(ArmedApp):
    """What the two modes share: the card, the keys line, the guards and the one ending.

    A mode keeps its own state, with one entry in `history` per step that stands (oldest first), and says how to draw
    it (`status`, `body`, `keys`, `show_step`), how to take a step back (`restore`) and what it answers (`result`)."""

    CSS = CARD
    BINDINGS = [
        Binding("u,U", "undo", show=False),
        Binding("s,S", "stop", show=False),
        Binding("q,Q,escape", "back", "cancel"),
        Binding("ctrl+c,ctrl+q", "cancel", "cancel", priority=True),
    ]

    def __init__(self, question, context, **kwargs):
        super().__init__(**kwargs)
        self.question, self.context = question, context
        self.history = []
        self.done = False  # the screen is closing with its answer: nothing else counts, whatever is pressed

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="card"):
            yield Static(self.question, id="question", markup=False)  # `[b]` in a question is text, not bold
            if self.context:
                yield Static(self.context, id="context", markup=False)
            yield Static(self.status(), id="status")
            yield from self.body()
        yield Static(self.keys(scrolls=False), id="keys")

    def on_mount(self):
        # ArmedApp's on_mount, which starts the arm clock, runs too (Textual calls both).
        self.call_after_refresh(self.show_keys)

    def on_resize(self):
        self.call_after_refresh(self.show_keys)

    def show_keys(self):
        cards = self.query("#card")
        if not cards:  # a refresh queued before the screen closed can run after its widgets are gone
            return
        self.query_one("#keys", Static).update(self.keys(scrolls=cards.first(VerticalScroll).max_scroll_y > 0))

    def finish(self):
        self.done = True
        self.exit(self.result())

    def action_undo(self):
        if not self.armed or self.done or not self.history:
            return
        self.restore(self.history.pop())
        self.arm()
        self.show_step()

    def action_stop(self):
        if self.armed and not self.done:
            self.finish()

    def action_back(self):
        if self.armed and not self.done:
            self.action_cancel()


# ---- halving ----


def half_lines(key, options):
    out = Text()
    out.append(key, style="bold #cccccc")
    out.append("  keep this one" if len(options) == 1 else f"  keep these {len(options)}", style="bold")
    for option in options:
        out.append(f"\n      {option}")
    return out


class HalvingApp(BisectApp):
    CSS = CARD + "#first, #second { margin-top: 1; width: 100%; }\n"
    BINDINGS = [
        Binding("a,A", "keep('first')", show=False),
        Binding("b,B", "keep('second')", show=False),
    ]

    def __init__(self, question, context, options, **kwargs):
        super().__init__(question, context, **kwargs)
        self.remaining = list(options)
        # `history` holds one `(side, dropped, before)` per step that stands

    def status(self):
        count = len(self.remaining)
        return Text(f"{plural(count, 'option')} left, {plural(steps_to_go(count), 'step')} at most")

    def body(self):
        first, second = halves(self.remaining)
        yield Static(half_lines("a", first), id="first")
        yield Static(half_lines("b", second), id="second")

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

    def show_step(self):
        """Draw what is left: the status, the two halves, back at the top, and the keys that fit now."""
        first, second = halves(self.remaining)
        self.query_one("#status", Static).update(self.status())
        self.query_one("#first", Static).update(half_lines("a", first))
        self.query_one("#second", Static).update(half_lines("b", second))
        self.query_one("#card", VerticalScroll).scroll_home(animate=False)
        self.call_after_refresh(self.show_keys)

    def restore(self, step):
        _, _, self.remaining = step

    def result(self):
        return {
            "screen": "bisect",
            "mode": "halving",
            "question": self.question,
            "answer": list(self.remaining),
            "steps": [{"kept": side, "dropped": dropped} for side, dropped, _ in self.history],
        }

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


# ---- threshold ----

ORDER = "yes at the top of the list, no at the bottom"
VERDICTS = {"yes": "#7fbf7f", "no": "#bf7f7f"}


def ask_line(point):
    return Text.assemble("At ", (point, "bold"), ": yes or no?")


def scale_lines(options, low, high):
    """The scale as lines, one per point: what is settled (`yes` before `low`, `no` from `high` on), `?` for the rest,
    and an arrow at the point to ask about, when there is one."""
    asked = probe(low, high) if low < high else None
    out = Text()
    for index, option in enumerate(options):
        verdict = "yes" if index < low else "no" if index >= high else "?"
        if index:
            out.append("\n")
        out.append("▶ " if index == asked else "  ", style="bold")
        out.append(f"{verdict:<5}", style=VERDICTS.get(verdict, "#888888"))
        out.append(option, style="bold" if index == asked else "")
    return out


class ThresholdApp(BisectApp):
    CSS = (
        CARD
        + """
    #order { color: #888888; width: 100%; }
    #ask { margin-top: 1; width: 100%; }
    #scale { margin-top: 1; width: 100%; }
    """
    )
    BINDINGS = [
        Binding("y,Y", "answer('yes')", show=False),
        Binding("n,N", "answer('no')", show=False),
    ]

    def __init__(self, question, context, options, **kwargs):
        super().__init__(question, context, **kwargs)
        self.options = list(options)
        self.low, self.high = 0, len(self.options)  # the points before `low` are yes, from `high` on no
        # `history` holds one `(index, answer, (low, high) before)` per step that stands

    @property
    def point(self):
        return self.options[probe(self.low, self.high)]

    def status(self):
        left = self.high - self.low
        return Text(f"{plural(left, 'point')} undecided, {plural(asks_to_go(left), 'question')} at most")

    def body(self):
        yield Static(ORDER, id="order", markup=False)
        yield Static(ask_line(self.point), id="ask")
        yield Static(scale_lines(self.options, self.low, self.high), id="scale")

    def keys(self, scrolls):
        return hint(
            (
                ("y", "yes"),
                ("n", "no"),
                *((("u", "undo"),) if self.history else ()),
                ("s", "stop here"),
                *((("↑↓", "scroll"),) if scrolls else ()),
                ("q", "cancel"),
            )
        )

    def show_step(self):
        """Draw what is settled: the status, the point to ask about and the scale, back at the top, and the keys."""
        self.query_one("#status", Static).update(self.status())
        self.query_one("#ask", Static).update(ask_line(self.point))
        self.query_one("#scale", Static).update(scale_lines(self.options, self.low, self.high))
        self.query_one("#card", VerticalScroll).scroll_home(animate=False)
        self.call_after_refresh(self.show_keys)

    def restore(self, step):
        _, _, (self.low, self.high) = step

    def result(self):
        return {
            "screen": "bisect",
            "mode": "threshold",
            "question": self.question,
            "answer": {
                "last_yes": self.options[self.low - 1] if self.low else None,
                "first_no": self.options[self.high] if self.high < len(self.options) else None,
                "undecided": self.options[self.low : self.high],
            },
            "steps": [{"point": self.options[index], "answer": answer} for index, answer, _ in self.history],
        }

    def action_answer(self, answer):
        if not self.armed or self.done:
            return
        index = probe(self.low, self.high)
        self.history.append((index, answer, (self.low, self.high)))
        if answer == "yes":
            self.low = index + 1
        else:
            self.high = index
        if self.low == self.high:
            self.finish()
            return
        self.arm()  # the keys typed while the new scale is being read are not for it
        self.show_step()


MODES = {"halving": HalvingApp, "threshold": ThresholdApp}


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-bisect",
        description="Narrow a list of options in the terminal, by halves or to a threshold; write the result as JSON.",
        epilog="Exit codes: 0 answered, 1 cancelled (nothing written), 2 bad input, 3 bad output or no terminal.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="file with the question and its options as bullets (default or '-': stdin)",
    )
    parser.add_argument("-o", "--output", required=True, help="JSON file to write the result to")
    parser.add_argument(
        "--mode",
        choices=MODES,
        default="halving",
        help="halving: keep one half of the options at a time; threshold: find where yes turns to no on a scale "
        "ordered from yes to no (default: halving)",
    )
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
    return run_app(MODES[args.mode](question, context, options), args.output)


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
