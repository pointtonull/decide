"""decide-rank: put several options in the person's own order, two at a time, and write the order as JSON.

    decide-rank --output order.json question.txt
    printf 'Which ending is better?\\n- painted by me\\n- old colour stays\\n- hired out\\n' | decide-rank --output order.json

The text is the same as for `decide-choose` (the first line is the question, every bullet line is an item, any other
line is context), but there is no cap of 24: no letter is needed, and each item costs about log2 of the items placed
before it. Fewer than two items, an empty or repeated one are refused (exit 2). Exit codes are in `decide.common`: 0
answered, 1 cancelled with nothing written, 2 bad input, 3 bad output or no terminal.

The screen shows two items side by side and asks which is better; the person answers left, right or "the same". The
items are placed one at a time, in the order given, by binary insertion among the tiers placed so far: each is compared
with the first item of one tier, then of a tier above or below it, until its place is found, so a pair that earlier
answers settle is never asked. It ends by itself when every item is placed. The answer is a file:

    {"screen": "rank", "question": "Which ending is better?",
     "answer": [["hired out"], ["painted by me", "old colour stays"]],
     "steps": [{"left": "painted by me", "right": "old colour stays", "answer": "same"}, ...]}

`answer` is a list of tiers, best first, each a list of the items the person called the same (one item when no tie
was said). `steps` are the pairs asked and what was answered (`left`, `right` or `same`), oldest first; a step that was
undone is not there. The left item is always the one that comes first in the list.

What it cannot see: an item is compared with the first item of a tier, so one tied with several is placed by that first
one, and a taste that goes in a circle (a over b, b over c, c over a) is not noticed: the pair that would close the
circle is never asked, so the order comes out as a, b, c and `steps` holds what was said. Undo is the way back from a
mistaken key.

Keys:
  h, left   the left item is better
  l, right  the right item is better
  s         the two are the same
  u         undo the last answer (shown only when there is one)
  e         edit the question, its context and the items in $VISUAL, else $EDITOR, else nvim, as the same text; the
            screen shows what comes back, and the answer is made of those items, so it can hold one the caller never
            sent. The answers about items that are still there stay (and can still be undone); one about an item that
            is gone is dropped. Nothing changes when the editor fails, the text is no list (the reason is said in a
            toast) or it differs only in white space
  up, down  scroll, when the items do not fit
  q, esc    cancel: nothing is written
  ctrl+c    cancel as well

The first moments after the screen opens, and after the editor closes, ignore keys (DECIDE_ARM sets how long, in
seconds), and so do the moments after every answer, so a stray key from the pane before, or a double tap, cannot answer
two pairs.
"""

import argparse
import sys
from typing import NamedTuple

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, VerticalScroll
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


class Ask(NamedTuple):
    """The pair to ask next: `left` comes before `right` in the list. `placed` items are in the tiers, and `span` tiers
    are still possible places for `right`."""

    left: str
    right: str
    placed: int
    span: int


def sort(items, said):
    """`(tiers, ask)`: the items placed so far as tiers, best first, and the next pair to ask, or None when every item is
    placed. `said(left, right)` is `"left"`, `"right"`, `"same"` or None when the pair has not been answered.

    Binary insertion: an item is compared with the first item of the middle tier of the places still possible, and the
    answer cuts them in half. The pair asked is always (a placed item, the item being placed), so the left one comes
    first in `items`."""
    tiers = []
    for placed, item in enumerate(items):
        low, high = 0, len(tiers)
        while low < high:
            middle = (low + high) // 2
            pivot = tiers[middle][0]
            answer = said(pivot, item)
            if answer is None:
                return tiers, Ask(pivot, item, placed, high - low)
            if answer == "left":
                low = middle + 1
            elif answer == "right":
                high = middle
            else:
                tiers[middle].append(item)
                break
        else:
            tiers.insert(low, [item])
    return tiers, None


def asks_to_go(items, ask):
    """The most questions left once `ask` is the pair on the screen: the ones its own item may still need (`span` places
    left, so ceil(log2(span + 1)) answers, the pair on the screen counted), and for each item after it at most
    ceil(log2(k + 1)) when k items are placed."""
    return ask.span.bit_length() + sum(k.bit_length() for k in range(ask.placed + 1, len(items)))


def side(key, item):
    out = Text()
    out.append(key, style="bold #cccccc")
    out.append(f"\n{item}")
    return out


class RankApp(ArmedApp):
    CSS = (
        DARK
        + """
    #card { max-height: 90vh; }
    #card:focus { background-tint: 0%; }
    #question { text-style: bold; width: 100%; }
    #context { color: #aaaaaa; margin-top: 1; width: 100%; }
    #status { color: #888888; margin-top: 1; width: 100%; }
    #pair { height: auto; margin-top: 1; }
    .side { width: 1fr; height: auto; padding: 1 2; border: round #444444; }
    #right { margin-left: 1; }
    """
    )
    BINDINGS = [
        Binding("h,H,left", "say('left')", show=False),
        Binding("l,L,right", "say('right')", show=False),
        Binding("s,S", "say('same')", show=False),
        Binding("u,U", "undo", show=False),
        Binding("e,E", "edit", show=False),
        Binding("q,Q,escape", "back", "cancel"),
        Binding("ctrl+c,ctrl+q", "cancel", "cancel", priority=True),
    ]

    def __init__(self, question, context, items, **kwargs):
        super().__init__(**kwargs)
        self.question, self.context, self.items = question, context, list(items)
        self.history = []  # `(left, right, answer)` per answer that stands, oldest first
        self.done = False  # the screen is closing with its answer: nothing else counts, whatever is pressed
        self.tiers, self.ask = self.place()

    def said(self, left, right):
        for one, other, answer in self.history:
            if (one, other) == (left, right):
                return answer
            if (one, other) == (right, left):
                return {"left": "right", "right": "left"}.get(answer, answer)
        return None

    def place(self):
        return sort(self.items, self.said)

    def status(self):
        if self.ask is None:
            return Text("")
        count = asks_to_go(self.items, self.ask)
        return Text(
            f"{self.ask.placed} of {len(self.items)} placed, {count} question{'s' * (count != 1)} at most, this one included"
        )

    def keys(self, scrolls):
        return hint(
            (
                ("h", "left is better"),
                ("l", "right is better"),
                ("s", "the same"),
                *((("u", "undo"),) if self.history else ()),
                ("e", "edit"),
                *((("↑↓", "scroll"),) if scrolls else ()),
                ("q", "cancel"),
            )
        )

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="card"):
            yield Static(self.question, id="question", markup=False)  # `[b]` in a question is text, not bold
            if self.context:
                yield Static(self.context, id="context", markup=False)
            yield Static(self.status(), id="status")
            with Horizontal(id="pair"):
                yield Static(side("h  ←", self.ask.left), id="left", classes="side")
                yield Static(side("→  l", self.ask.right), id="right", classes="side")
        yield Static(self.keys(scrolls=False), id="keys")

    def on_mount(self):
        # ArmedApp's on_mount, which starts the arm clock, runs too (Textual calls both).
        self.call_after_refresh(self.show_keys)

    def on_resize(self):
        self.call_after_refresh(self.show_keys)

    def show_keys(self):
        cards, keys = self.query("#card"), self.query("#keys")
        if not cards or not keys:  # a refresh queued before the screen closed can run after its widgets are gone
            return
        keys.first(Static).update(self.keys(scrolls=cards.first(VerticalScroll).max_scroll_y > 0))

    def show_pair(self):
        """Draw the pair now asked: the status, the two items, back at the top, and the keys that fit now."""
        self.query_one("#status", Static).update(self.status())
        self.query_one("#left", Static).update(side("h  ←", self.ask.left))
        self.query_one("#right", Static).update(side("→  l", self.ask.right))
        self.query_one("#card", VerticalScroll).scroll_home(animate=False)
        self.call_after_refresh(self.show_keys)

    def result(self):
        return {
            "screen": "rank",
            "question": self.question,
            "answer": self.tiers,
            "steps": [{"left": left, "right": right, "answer": answer} for left, right, answer in self.history],
        }

    def finish(self):
        self.done = True
        self.exit(self.result())

    def action_say(self, answer):
        if not self.armed or self.done:
            return
        self.history.append((self.ask.left, self.ask.right, answer))
        self.tiers, self.ask = self.place()
        if self.ask is None:
            self.finish()
            return
        self.arm()  # the keys typed while the new pair is being read are not for it
        self.show_pair()

    def action_undo(self):
        if not self.armed or self.done or not self.history:
            return
        self.history.pop()
        self.tiers, self.ask = self.place()
        self.arm()
        self.show_pair()

    async def action_edit(self):
        """e: the question, the context and the items open in the editor; the screen then shows what came back. An edit
        that changes nothing, fails or is no list leaves the screen as it was."""
        if not self.armed or self.done:
            return
        edited = self.edit_options(self.question, self.context, self.items, common.parse_options)
        if edited is None:
            return
        self.question, self.context, items = edited
        self.items = list(items)
        self.history = [step for step in self.history if step[0] in self.items and step[1] in self.items]
        self.tiers, self.ask = self.place()
        if self.ask is None:  # what the edit left answered settles every item
            self.finish()
            return
        await self.recompose()
        self.query_one("#card", VerticalScroll).focus()  # the new card is not focused by itself: up and down scroll it
        self.call_after_refresh(self.show_keys)

    def action_back(self):
        if self.armed and not self.done:
            self.action_cancel()


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-rank",
        description="Ask the person which of two is better, as many times as it takes to put the items in their order; "
        "write the order as JSON.",
        epilog="Exit codes: 0 answered, 1 cancelled (nothing written), 2 bad input, 3 bad output or no terminal.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="file with the question and its items as bullets (default or '-': stdin)",
    )
    parser.add_argument("-o", "--output", required=True, help="JSON file to write the order to")
    return parser.parse_args(argv)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.input == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no question: give a file, or pipe the text in")
        check_output(args.output)
        question, context, items = common.parse_options(read_text(args.input))
        reattach_terminal()
    except Unusable as error:
        print(f"decide-rank: {error}", file=sys.stderr)
        return error.code
    return run_app(RankApp(question, context, items), args.output)


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
