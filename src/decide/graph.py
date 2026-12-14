"""decide-graph: draw a tree file for the person, as monospace text (ADR 0015; the readings the code settled: ADR 0023).

A plain CLI (ADR 0003 contract, no screen): the tree file comes in as a path or on stdin and the drawing goes to stdout.
It stores nothing: every verdict is derived from the file each time, by `decide.tree.evaluate`, so the picture has no
state of its own and the person's edit of the file shows in the next one (ADR 0015 decision 1). The skill pastes the text
as it is, in a fenced block, and writes nothing inside it.

Two views, from the same file:

- `outline` (the default), *where we stand*: the answers so far, then each open unknown with its verdict and, under each
  of its answers, who is best. The marks are `●` worth asking, `◐` the order does not say, `○` not worth asking and `■`
  answered, always with their words beside them (decision 4). Lines are indented with spaces, never padded into columns
  (decision 5).
- `outcomes`, *what the verdicts rest on*: the options at the root, the unknowns under each and the outcome, in the
  person's own words, at each leaf. An answered unknown has the one branch given, marked with who said it. Past
  `LIMIT` lines it is cut to the part under one option or one unknown (`--only ID`), and says so.

Plain `print`, no rich: a label is never read as markup (ADR 0016 decision 5).
"""

import argparse
import sys
from collections import Counter
from dataclasses import dataclass, field
from itertools import groupby

from decide.common import EXIT_ANSWERED, EXIT_INPUT, Unusable
from decide.tree import evaluate
from decide.treefile import load_file

LIMIT = 35  # ADR 0015 decision 3: past about this many lines the outcomes view is cut to one part
ANSWERED = "■"
MARKS = {  # the verdict of ADR 0014 decision 3, as a mark that fills in steps and the words that carry it
    "positive": ("●", "worth asking"),
    "undetermined": ("◐", "the order does not say"),
    "zero": ("○", "not worth asking"),
}
GAP = "no outcome yet (a gap)"


def count(number, noun):
    return f"{number} {noun}{'s' * (number != 1)}"


@dataclass
class Node:
    """One line of a drawn tree and what hangs under it."""

    text: str
    children: list["Node"] = field(default_factory=list)


def draw(nodes, prefix=""):
    """The lines of `nodes` as siblings, with the three-column connectors of ADR 0015 decision 5."""
    for index, node in enumerate(nodes):
        last = index == len(nodes) - 1
        yield f"{prefix}{'└─' if last else '├─'} {node.text}"
        yield from draw(node.children, prefix + ("   " if last else "│  "))


def draw_root(node):
    yield node.text
    yield from draw(node.children)


@dataclass
class Leaf:
    outcome: str | None  # an outcome id; None is a gap: no cell gives this option an outcome here


@dataclass
class Split:
    unknown: str
    branches: list  # (answer, Leaf | Split), one per answer still possible


class Reading:
    """What the drawings need from the tree besides the engine's result."""

    def __init__(self, tree):
        self.tree = tree
        self.possible = tree.possible()
        self.steps = {step.id: step for step in tree.steps}
        self.words = {outcome.id: outcome.words for outcome in tree.outcomes}
        self.unknowns = {unknown.id: unknown for unknown in tree.unknowns}

    def said_by(self, unknown):
        """Who the facts about `unknown` came from, in the order they were said: `you`, or a look-up's source (ADR 0015
        decision 3)."""
        said = []
        for fact in self.tree.facts:
            if fact.unknown == unknown:
                step = self.steps[fact.by]
                who = step.source if step.how == "lookup" else "you"
                if who not in said:
                    said.append(who)
        return "; ".join(said)

    def settled(self, unknown):
        """True when the facts leave `unknown` one answer."""
        return len(self.possible[unknown]) == 1

    def answered(self):
        """The unknowns a fact has been said about, in the order the facts were said (the answers so far)."""
        first = {}
        for fact in self.tree.facts:
            first.setdefault(fact.unknown, self.steps[fact.by].number)
        return [self.unknowns[name] for name in sorted(first, key=first.__getitem__)]

    def answer_line(self, unknown):
        possible = self.possible[unknown.id]
        if len(possible) == 1:
            said = possible[0]
        else:  # some answers ruled out, more than one left: the unknown stays open
            said = "not " + ", ".join(answer for answer in unknown.answers if answer not in possible)
        return f"{unknown.question} → {said}  ({self.said_by(unknown.id)})"


def header(read, names):
    """The decision, the options in the order the person gave them, and any the person dropped, with the step that did."""
    lines = [read.tree.decision, "options: " + ", ".join(names)]
    return lines + [f"dropped: {option.name} ({option.dropped})" for option in read.tree.options if option.dropped]


# ---- the outline: where we stand ----


def verdict_line(names, ruled_out, standing, best):
    """Who is best under one answer, in ADR 0015 decision 3's words. An option ruled out is left out, as the skill has
    dropped it, so no line names it."""
    standing = [option for option in standing if option not in ruled_out]
    best = [option for option in best if option not in ruled_out]
    show = ", ".join
    if not standing:
        return "no option stands"
    if len(best) > 1 and set(best) == set(standing):
        return f"tied: {show(names[option] for option in best)}"
    if best:
        return f"best: {show(names[option] for option in best)}"
    return f"not settled: {show(names[option] for option in standing)}"


def outline(read, result):
    names = {option["id"]: option["name"] for option in result["options"]}
    ruled_out = {entry["option"] for entry in result["ruled_out"]}
    lines = header(read, names.values())
    for entry in result["ruled_out"]:
        lines.append(f"ruled out: {entry['name']} ({names[entry['by']]} is never worse and sometimes better)")

    answered = read.answered()
    if answered:
        lines += ["", "answered", *(f"  {ANSWERED} {read.answer_line(unknown)}" for unknown in answered)]
    if result["stop"]:
        lines += ["", "stop: no answer left would change the pick"]

    if result["candidates"]:
        lines += ["", "open, none worth asking" if result["stop"] else "open, in the order they would be asked"]
    # ADR 0020's placements and pairs rank in the same list as the unknowns, and ADR 0015 draws unknowns only: a run of
    # them is one line, without a mark, at the place where it falls in the ranking
    for is_unknown, run in groupby(result["candidates"], key=lambda candidate: candidate["kind"] == "unknown"):
        run = list(run)
        if not is_unknown:
            lines.append(f"  {count(len(run), 'question')} about the order of the outcomes")
            continue
        for candidate in run:
            mark, words = MARKS[candidate["verdict"]]
            errand = "  (errand out)" if candidate["errand_out"] else ""
            lines.append(f"  {mark} {candidate['question']}  {words}{errand}")
            answers = candidate["answers"]
            for index, entry in enumerate(answers):
                connector = "└─" if index == len(answers) - 1 else "├─"
                says = verdict_line(names, ruled_out, entry["standing"], entry["best"])
                lines.append(f"      {connector} {entry['answer']} → {says}")

    checks = []
    if result["gaps"]["count"]:
        checks.append(f"gaps: {result['gaps']['count']} (cases where an option has no outcome, so it cannot win there)")
    for found in result["contradictions"]:
        said = ", ".join(repr(read.words[outcome]) for outcome in found["outcomes"])
        checks.append(f"{found['kind']}: {said}")
    if checks:
        lines += ["", *(f"check: {line}" for line in checks)]
    return lines


# ---- the outcomes: what the verdicts rest on ----


def grow(read, cells, fixed):
    """The tree of one option's cells given the answers in `fixed`: a leaf where one cell decides the outcome, else a
    split on the unknown the most undecided cells mention (the first in the file on a tie), one branch per answer still
    possible. A split whose branches all lead to the same outcome is no split."""
    live = [
        cell
        for cell in cells
        if all(
            answer in read.possible[name] and fixed.get(name, answer) == answer for name, answer in cell.when.items()
        )
    ]
    if not live:
        return Leaf(None)
    for cell in live:
        if all(fixed.get(name) == answer for name, answer in cell.when.items()):
            return Leaf(cell.outcome)
    mentioned = Counter(name for cell in live for name in cell.when if name not in fixed)
    pick = max((name for name in read.unknowns if name in mentioned), key=mentioned.__getitem__)
    branches = [(answer, grow(read, cells, {**fixed, pick: answer})) for answer in read.possible[pick]]
    outcomes = {branch.outcome for _, branch in branches if isinstance(branch, Leaf)}
    if len(branches) > 1 and len(outcomes) == 1 and all(isinstance(branch, Leaf) for _, branch in branches):
        return Leaf(outcomes.pop())
    return Split(pick, branches)


def branch_label(read, unknown, answer):
    """An answer as a branch reads: the answer, who said it when the facts settled it."""
    label = answer
    if read.settled(unknown) and any(fact.unknown == unknown for fact in read.tree.facts):
        label += f"  ({read.said_by(unknown)})"
    return label


def leaf_text(read, leaf):
    return read.words[leaf.outcome] if leaf.outcome else GAP


def note(read, unknown, answer):
    """The note in words on a branch (ADR 0013 decision 3), after everything else on its line."""
    text = read.unknowns[unknown].notes.get(answer)
    return f"  note: {text}" if text else ""


def branch_nodes(read, split):
    nodes = []
    for answer, grown in split.branches:
        text = branch_label(read, split.unknown, answer)
        if isinstance(grown, Leaf):
            text += f" → {leaf_text(read, grown)}"
        children = [] if isinstance(grown, Leaf) else [question_node(read, grown)]
        nodes.append(Node(text + note(read, split.unknown, answer), children))
    return nodes


def question_node(read, split):
    return Node(read.unknowns[split.unknown].question, branch_nodes(read, split))


def option_node(read, option, fixed):
    grown = grow(read, [cell for cell in read.tree.cells if cell.option == option.id], fixed)
    if isinstance(grown, Leaf):
        return Node(f"{option.name} → {leaf_text(read, grown)}")
    return Node(option.name, [question_node(read, grown)])


def options_in_play(read):
    return [option for option in read.tree.options if not option.dropped]


def part_lines(read, part):
    """The lines of the outcomes tree under `part`: an option id, an unknown id, or None for the whole."""
    options = options_in_play(read)
    if part in read.unknowns:  # the unknown at the root, and under each answer what each option leads to
        branches = [
            Node(
                branch_label(read, part, answer) + note(read, part, answer),
                [option_node(read, option, {part: answer}) for option in options],
            )
            for answer in read.possible[part]
        ]
        roots = [Node(read.unknowns[part].question, branches)]
    else:
        roots = [option_node(read, option, {}) for option in options if part in (None, option.id)]
    return [line for root in roots for line in draw_root(root)]


def outcomes(read, only):
    top = [*header(read, (option.name for option in options_in_play(read))), ""]
    parts = {option.id: option.name for option in options_in_play(read)} | {
        unknown.id: unknown.question for unknown in read.tree.unknowns
    }
    if only is not None and only not in parts:
        raise Unusable(
            EXIT_INPUT, f"--only {only!r} is no option or unknown: " + ", ".join(parts) + " (the ids of the tree file)"
        )
    lines = part_lines(read, only)
    if only is not None:
        return [*top, f"the outcomes, cut to the part under: {parts[only]}", *lines]
    if len(lines) <= LIMIT:
        return [*top, "the outcomes", *lines]
    pick = [f"  --only {name}: {words} ({count(len(part_lines(read, name)), 'line')})" for name, words in parts.items()]
    return [*top, f"the outcomes: {len(lines)} lines, too long to draw at once. Draw one part", *pick]


# ---- the command ----


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-graph",
        description=(
            "Draw a decision's tree file (ADR 0019) as monospace text for the person (ADR 0015): where things stand "
            "(the answers so far and each open unknown's verdict), or the outcomes the verdicts rest on. Nothing is "
            "stored: the file is the only state."
        ),
        epilog=(
            "Exit codes: 0 drawn, 2 the tree file is unusable (the message names the row) or --only names nothing. "
            "Marks: ● worth asking, ◐ the order does not say, ○ not worth asking, ■ answered; every mark has its words."
        ),
    )
    parser.add_argument("tree", nargs="?", default="-", help="the tree file, TOML (default or '-': stdin)")
    parser.add_argument(
        "--view",
        choices=("outline", "outcomes"),
        default="outline",
        help="outline: where things stand (default). outcomes: the tree the verdicts rest on, when the person asks",
    )
    parser.add_argument(
        "--only",
        metavar="ID",
        help="with --view outcomes: draw only the part under this option or unknown (its id in the tree file)",
    )
    args = parser.parse_args(argv)
    if args.only is not None and args.view != "outcomes":
        parser.error("--only goes with --view outcomes")
    return args


def draw_file(tree, view, only):
    read = Reading(tree)
    lines = outcomes(read, only) if view == "outcomes" else outline(read, evaluate(tree))
    return "\n".join(lines)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.tree == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no tree file: give a path, or pipe the file in")
        text = draw_file(load_file(args.tree), args.view, args.only)
    except Unusable as error:
        print(f"decide-graph: {error}", file=sys.stderr)
        return error.code
    print(text)
    return EXIT_ANSWERED


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
