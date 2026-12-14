"""The tree file of ADR 0019: a TOML file of statements, read and checked, never derived from.

The skill writes the file (ADR 0019 decision 1); this module only reads it. `load` turns the text into a `Tree` of plain
rows, or raises `Unusable` (exit code 2) with a message that names the row at fault. What the reader refuses is ADR 0019
decision 8, and nothing else: a cycle in the person's order, a gap in the table, an unknown no cell mentions and a node
with no `by` all load, because the engine reports them (`decide.tree`).

The one field beyond ADR 0019 is `cost` on `[[unknown]]` (ADR 0021 decision 5, amending ADR 0019 decision 10): the rung
of the cost order that breaks a tie in the ranking.
"""

import re
import tomllib
from dataclasses import dataclass, field

from decide.common import EXIT_INPUT, Unusable, read_text

# ADR 0014 decision 5 and ADR 0021 decision 2: what a question costs the person, cheapest first.
COSTS = ("lookup", "yesno", "choice", "threshold", "ranking", "errand")
# ADR 0019 decision 7: how a step was asked.
HOWS = ("request", "yesno", "choose", "bisect", "threshold", "sort", "chat", "lookup")
ORDER_KINDS = ("better", "same", "acceptable", "not_acceptable")

ID = re.compile(r"^[a-z0-9_]+$")
STEP_ID = re.compile(r"^q([0-9]+)$")

# Every key a table may hold, with the shape of its value. A key not here is refused (a typo, or the TOML trap of a
# top-level key written below a table header), and so is a value of the wrong shape.
STR, STRS, STR_OR_STRS, TABLE = "a string", "a list of strings", "a string or a list of strings", "a table"
SCHEMA = {
    "step": {"id": STR, "how": STR, "question": STR, "reply": STR_OR_STRS, "source": STR, "for": STRS, "note": STR},
    "option": {"id": STR, "name": STR, "by": STR, "dropped": STR},
    "unknown": {
        "id": STR,
        "question": STR,
        "answers": STRS,
        "notes": TABLE,
        "tied_to": STR_OR_STRS,
        "cost": STR,
        "by": STR,
    },
    "outcome": {"id": STR, "words": STR, "by": STR},
    "cell": {"option": STR, "when": TABLE, "outcome": STR, "by": STR},
    "fact": {"unknown": STR, "answer": STR, "not": STR, "by": STR},
    "order": {"better": STRS, "same": STRS, "acceptable": STRS, "not_acceptable": STRS, "by": STR},
}
REQUIRED = {
    "step": ("id", "how"),
    "option": ("id", "name"),
    "unknown": ("id", "question", "answers"),
    "outcome": ("id", "words"),
    "cell": ("option", "outcome"),
    "fact": ("unknown", "by"),
    "order": ("by",),
}


@dataclass
class Step:
    id: str
    number: int
    how: str
    question: str | None = None
    reply: str | list[str] | None = None
    source: str | None = None
    served: tuple[str, ...] = ()  # the `for` key: the ids of the nodes the step served
    note: str | None = None

    @property
    def has_reply(self):
        return bool(self.reply)


@dataclass
class Option:
    id: str
    name: str
    by: str | None = None
    dropped: str | None = None


@dataclass
class Unknown:
    id: str
    question: str
    answers: tuple[str, ...]
    notes: dict[str, str] = field(default_factory=dict)
    tied_to: tuple[str, ...] = ()
    cost: str | None = None
    by: str | None = None


@dataclass
class Outcome:
    id: str
    words: str
    by: str | None = None


@dataclass
class Cell:
    option: str
    when: dict[str, str]
    outcome: str
    by: str | None = None


@dataclass
class Fact:
    unknown: str
    by: str
    answer: str | None = None
    ruled_out: str | None = None  # the `not` key


@dataclass
class OrderStatement:
    kind: str  # one of ORDER_KINDS
    ids: tuple[str, ...]
    by: str
    step: int  # the number of the step that said it: statements are read by it (ADR 0019 decision 6)


@dataclass
class Tree:
    decision: str
    steps: list[Step]
    options: list[Option]
    unknowns: list[Unknown]
    outcomes: list[Outcome]
    cells: list[Cell]
    facts: list[Fact]
    orders: list[OrderStatement]

    def possible(self):
        """Each unknown's answers still possible after the facts: `{unknown id: tuple of answers}`, in the order the
        file lists them. An `answer` fact keeps that one, a `not` fact takes one away."""
        out = {u.id: list(u.answers) for u in self.unknowns}
        for fact in self.facts:
            answers = out[fact.unknown]
            if fact.answer is not None:
                out[fact.unknown] = [a for a in answers if a == fact.answer]
            else:
                out[fact.unknown] = [a for a in answers if a != fact.ruled_out]
        return {key: tuple(value) for key, value in out.items()}


def where(kind, index, row):
    """How a message names a row: its id when it has one, else its place among the rows of its kind."""
    ident = row.get("id")
    return f"[[{kind}]] {ident!r}" if isinstance(ident, str) else f"[[{kind}]] #{index + 1}"


def shape_ok(value, shape):
    if shape == STR:
        return isinstance(value, str)
    if shape == STRS:
        return isinstance(value, list) and all(isinstance(item, str) for item in value)
    if shape == TABLE:
        return isinstance(value, dict)
    return isinstance(value, str) or shape_ok(value, STRS)  # a string, or a list of strings


class Reader:
    """One read of one file. Every method that finds a fault raises `Unusable`, so the first fault is the message."""

    def __init__(self, name):
        self.name = name

    def refuse(self, where_, problem):
        raise Unusable(EXIT_INPUT, f"{self.name}: {where_}: {problem}")

    def rows(self, data, kind):
        """The rows of one kind, each checked for unknown keys, required keys and the shape of every value."""
        rows = data.get(kind, [])
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            self.refuse(f"[[{kind}]]", f"must be written as [[{kind}]] tables, one per {kind}")
        for index, row in enumerate(rows):
            at = where(kind, index, row)
            for key, value in row.items():
                if key not in SCHEMA[kind]:
                    hint = ""
                    if key in ("decision", *SCHEMA):
                        hint = (
                            " (a key written below a table header belongs to that table: move it above the first one)"
                        )
                    self.refuse(at, f"unknown key {key!r}{hint}")
                if not shape_ok(value, SCHEMA[kind][key]):
                    self.refuse(at, f"{key!r} must be {SCHEMA[kind][key]}")
            for key in REQUIRED[kind]:
                if key not in row:
                    self.refuse(at, f"missing {key!r}")
        return rows

    def read(self, text):
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            self.refuse("syntax", str(error))
        for key in data:
            if key != "decision" and key not in SCHEMA:
                self.refuse("top level", f"unknown key {key!r}")
        decision = data.get("decision")
        if not isinstance(decision, str) or not decision.strip():
            self.refuse("top level", "needs a `decision` line: the question, as a string")
        rows = {kind: self.rows(data, kind) for kind in SCHEMA}

        steps = self.steps(rows["step"])
        options, unknowns, outcomes = self.nodes(rows, steps)
        self.references(rows["step"], options, unknowns, outcomes)
        cells = self.cells(rows["cell"], options, unknowns, outcomes, steps)
        facts = self.facts(rows["fact"], unknowns, steps)
        orders = self.orders(rows["order"], outcomes, steps)
        tree = Tree(decision.strip(), list(steps.values()), options, unknowns, outcomes, cells, facts, orders)
        self.check_possible(tree)
        return tree

    # ---- the steps ----

    def steps(self, rows):
        steps = {}
        last = 0
        for index, row in enumerate(rows):
            at = where("step", index, row)
            match = STEP_ID.match(row["id"])
            if match is None:
                self.refuse(at, "a step id is q followed by a number: q1, q2, ...")
            number = int(match.group(1))
            if number <= last:
                self.refuse(at, f"step numbers must increase down the file: q{number} comes after q{last}")
            last = number
            if row["how"] not in HOWS:
                self.refuse(at, f"unknown how {row['how']!r}: one of {', '.join(HOWS)}")
            if row["how"] == "lookup" and not row.get("source"):
                self.refuse(at, "a look-up needs a `source`")
            steps[row["id"]] = Step(
                row["id"],
                number,
                row["how"],
                row.get("question"),
                row.get("reply"),
                row.get("source"),
                tuple(row.get("for", ())),
                row.get("note"),
            )
        return steps

    def step_by(self, at, steps, by, what="by"):
        """The step a `by` names. It must exist and have a reply: someone said the thing."""
        step = steps.get(by)
        if step is None:
            self.refuse(at, f"{what} {by!r} names no step")
        if not step.has_reply:
            self.refuse(at, f"{what} {by!r} is a step with no reply, so nobody said this at it")
        return step

    # ---- the nodes: options, unknowns, outcomes ----

    def nodes(self, rows, steps):
        seen = {}  # id -> kind
        built = {"option": [], "unknown": [], "outcome": []}
        for kind in built:
            for index, row in enumerate(rows[kind]):
                at = where(kind, index, row)
                ident = row["id"]
                if not ID.match(ident):
                    self.refuse(at, "an id is lowercase letters, digits and underscores")
                if STEP_ID.match(ident):
                    self.refuse(at, f"{ident!r} is reserved for steps: q followed by a number")
                if ident in seen:
                    self.refuse(at, f"the id {ident!r} is already a {seen[ident]}")
                seen[ident] = kind
                if "by" in row:
                    self.step_by(at, steps, row["by"])
                built[kind].append((at, row))
        options = [self.option(at, row, steps) for at, row in built["option"]]
        unknowns = [self.unknown(at, row, built["unknown"]) for at, row in built["unknown"]]
        outcomes = [Outcome(row["id"], row["words"], row.get("by")) for _, row in built["outcome"]]
        if len(options) < 2:
            self.refuse("[[option]]", f"{len(options)} option{'s' * (len(options) != 1)}: a decision needs two or more")
        if all(option.dropped for option in options):
            self.refuse("[[option]]", "every option is dropped: nothing is left to decide")
        return options, unknowns, outcomes

    def option(self, at, row, steps):
        dropped = row.get("dropped")
        if dropped is not None and dropped not in steps:
            self.refuse(at, f"dropped {dropped!r} names no step")
        return Option(row["id"], row["name"], row.get("by"), dropped)

    def unknown(self, at, row, all_unknowns):
        answers = row["answers"]
        if len(answers) < 2 or len(set(answers)) != len(answers) or not all(answers):
            self.refuse(at, "`answers` must be two or more distinct, non-empty strings")
        for key in row.get("notes", {}):
            if key not in answers:
                self.refuse(at, f"a note on {key!r}, which is not one of its answers")
        for key, note in row.get("notes", {}).items():
            if not isinstance(note, str):
                self.refuse(at, f"the note on {key!r} must be a string")
        cost = row.get("cost")
        if cost is not None and cost not in COSTS:
            self.refuse(at, f"unknown cost {cost!r}: one of {', '.join(COSTS)}")
        tied = row.get("tied_to", ())
        tied = (tied,) if isinstance(tied, str) else tuple(tied)
        ids = {other["id"] for _, other in all_unknowns}
        for other in tied:
            if other not in ids or other == row["id"]:
                self.refuse(at, f"tied_to {other!r} must name another unknown")
        return Unknown(
            row["id"], row["question"], tuple(answers), dict(row.get("notes", {})), tied, cost, row.get("by")
        )

    def references(self, step_rows, options, unknowns, outcomes):
        """A `for` names nodes that exist."""
        ids = {node.id for node in (*options, *unknowns, *outcomes)}
        for index, row in enumerate(step_rows):
            for ident in row.get("for", ()):
                if ident not in ids:
                    self.refuse(
                        where("step", index, row), f"`for` names {ident!r}, which is no option, unknown or outcome"
                    )

    # ---- the table, the facts and the order ----

    def cells(self, rows, options, unknowns, outcomes, steps):
        option_ids = {option.id for option in options}
        outcome_ids = {outcome.id for outcome in outcomes}
        answers = {unknown.id: unknown.answers for unknown in unknowns}
        cells = []
        for index, row in enumerate(rows):
            at = f"[[cell]] #{index + 1}"
            if row["option"] not in option_ids:
                self.refuse(at, f"names the option {row['option']!r}, which is not declared")
            if row["outcome"] not in outcome_ids:
                self.refuse(at, f"names the outcome {row['outcome']!r}, which is not declared")
            when = row.get("when", {})
            for unknown, answer in when.items():
                if unknown not in answers:
                    self.refuse(at, f"`when` names the unknown {unknown!r}, which is not declared")
                if answer not in answers[unknown]:
                    self.refuse(at, f"`when` gives {answer!r}, which is not an answer of {unknown!r}")
            if "by" in row:
                self.step_by(at, steps, row["by"])
            cells.append(Cell(row["option"], dict(when), row["outcome"], row.get("by")))
        for index, one in enumerate(cells):
            for other_index, other in enumerate(cells[:index]):
                same_state_possible = all(other.when.get(key, value) == value for key, value in one.when.items())
                if one.option == other.option and same_state_possible and one.outcome != other.outcome:
                    self.refuse(
                        f"[[cell]] #{index + 1}",
                        f"disagrees with [[cell]] #{other_index + 1}: both match one state of {one.option!r}, "
                        f"one gives {other.outcome!r} and the other {one.outcome!r}",
                    )
        return cells

    def facts(self, rows, unknowns, steps):
        answers = {unknown.id: unknown.answers for unknown in unknowns}
        facts = []
        for index, row in enumerate(rows):
            at = f"[[fact]] #{index + 1}"
            if row["unknown"] not in answers:
                self.refuse(at, f"names the unknown {row['unknown']!r}, which is not declared")
            if ("answer" in row) == ("not" in row):
                self.refuse(at, "needs exactly one of `answer` (the one that holds) and `not` (the one that does not)")
            value = row.get("answer", row.get("not"))
            if value not in answers[row["unknown"]]:
                self.refuse(at, f"{value!r} is not an answer of {row['unknown']!r}")
            self.step_by(at, steps, row["by"])
            facts.append(Fact(row["unknown"], row["by"], row.get("answer"), row.get("not")))
        return facts

    def orders(self, rows, outcomes, steps):
        outcome_ids = {outcome.id for outcome in outcomes}
        statements = []
        for index, row in enumerate(rows):
            at = f"[[order]] #{index + 1}"
            kinds = [kind for kind in ORDER_KINDS if kind in row]
            if len(kinds) != 1:
                self.refuse(at, f"needs exactly one of {', '.join(ORDER_KINDS)}")
            kind = kinds[0]
            ids = row[kind]
            for ident in ids:
                if ident not in outcome_ids:
                    self.refuse(at, f"names the outcome {ident!r}, which is not declared")
            if len(set(ids)) != len(ids):
                self.refuse(at, "names an outcome twice")
            if len(ids) < (2 if kind in ("better", "same") else 1):
                self.refuse(
                    at, f"`{kind}` needs {'two or more outcomes' if kind in ('better', 'same') else 'an outcome'}"
                )
            step = self.step_by(at, steps, row["by"])
            if step.how == "lookup":
                self.refuse(
                    at, f"by {row['by']!r} is a look-up, which is a source of facts and never of the person's order"
                )
            statements.append(OrderStatement(kind, tuple(ids), row["by"], step.number))
        return statements

    def check_possible(self, tree):
        """Facts that leave an unknown no answer are refused (ADR 0019 decision 5)."""
        for unknown_id, answers in tree.possible().items():
            if not answers:
                self.refuse(f"[[unknown]] {unknown_id!r}", "the facts leave it no answer")


def load(text, name="the tree file"):
    """The `Tree` the text says, or `Unusable` (exit 2) naming the first fault."""
    return Reader(name).read(text)


def load_file(source):
    """`load` of the file at `source`, or of stdin when it is `-`."""
    return load(read_text(source), "stdin" if source == "-" else str(source))
