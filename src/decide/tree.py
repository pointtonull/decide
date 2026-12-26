"""decide-tree: read a tree file (ADR 0019) and say where the decision stands, as JSON: the stop test, the verdict of
each open question and the next one to ask.

A plain CLI (ADR 0003 contract, no screen): the tree file comes in as a path or on stdin, the result goes to stdout or
to `--output`, and it never opens a pane. It computes only what ADRs 0014, 0020 and 0021 say, from the statements in the
file, and stores nothing: the verdicts are derived every time (ADR 0015 decision 1).

Vocabulary (ADR 0014): a *state* is one answer for each unknown; an option *stands* unless another is at least as good
in every state still possible and better in one; options that are at least as good as each other in every state are one
*class*. A question's *key* is the number of classes standing in the worst of its answers, then the mean over its
answers; fewer is asked first. A question is an unknown, or an order question (ADR 0020): a *placement* ("is this
outcome acceptable?") or a *pair* ("which of these two is better?").
"""

import argparse
import json
import sys
from collections import defaultdict
from dataclasses import dataclass, field, replace
from fractions import Fraction
from itertools import combinations, permutations, product
from math import inf

from decide.common import EXIT_ANSWERED, EXIT_INPUT, EXIT_OUTPUT, Unusable, check_output, write_result
from decide.treefile import COSTS, Fact, OrderStatement, load_file

ACCEPTABLE, NOT_ACCEPTABLE = "acceptable", "not_acceptable"
RUNG = {name: rank for rank, name in enumerate(COSTS)}
PLACEMENT_COST, PAIR_COST = "yesno", "choice"  # ADR 0020's Consequences: a placement is a yes/no, a pair a pick
MAX_STATES = 5000  # the table grows as a product of the answers (ADR 0014 Consequences): past this, say so


class Order:
    """The person's order of the outcomes, read as ADR 0019 decision 6 reads the statements: a pair of outcomes placed in
    different tiers goes by tier; a pair in one tier is tied, unless a `better` said at or after the later of the two
    placements ranks it; any other pair goes by the `better` and `same` statements. No transitive closure. A `better`
    list says each outcome beats every later one in it (one statement, so no closure across statements).

    Statements are a log (ADR 0019 decision 7), so a person who changes their mind says it again: **the newest statement
    about an outcome's placement or a pair wins**, and only statements at the same step disagree. That is what lets a
    question asked again settle a contradiction: its answer is the newest statement.

    `statements` are `(kind, outcome ids, step number)`. A hypothetical answer is one more, at step `inf`."""

    def __init__(self, statements):
        self.tier, self.placed_at, self.misplaced = {}, {}, set()
        self.said = defaultdict(list)  # (x, y) -> [(">" | "<" | "=", step)]
        placed = defaultdict(list)  # outcome -> [(step, kind)]
        for kind, ids, step in statements:
            if kind in (ACCEPTABLE, NOT_ACCEPTABLE):
                for outcome in ids:
                    placed[outcome].append((step, kind))
            elif kind == "better":
                for index, high in enumerate(ids):
                    for low in ids[index + 1 :]:
                        self.said[high, low].append((">", step))
                        self.said[low, high].append(("<", step))
            else:
                for one, other in permutations(ids, 2):
                    self.said[one, other].append(("=", step))
        for outcome, placements in placed.items():
            latest = max(step for step, _ in placements)
            kinds = {kind for step, kind in placements if step == latest}
            if len(kinds) == 1:
                self.tier[outcome], self.placed_at[outcome] = kinds.pop(), latest
            else:  # placed both ways at once: no placement is taken, and it is reported to ask again
                self.misplaced.add(outcome)
        self.cache = {}

    def rel(self, x, y):
        """`">"` x is better, `"<"` y is better, `"="` tied (the same outcome, or said so), `"tier"` tied only by
        sharing a tier, `"conflict"` the statements disagree, None never compared. A gap (None) compares with nothing."""
        if x is None or y is None:
            return None
        if x == y:
            return "="
        if (x, y) not in self.cache:
            self.cache[x, y] = self.read(x, y)
        return self.cache[x, y]

    def read(self, x, y):
        said = self.said.get((x, y), ())
        tier_x, tier_y = self.tier.get(x), self.tier.get(y)
        if tier_x and tier_y:
            if tier_x != tier_y:
                return ">" if tier_x == ACCEPTABLE else "<"
            since = max(self.placed_at[x], self.placed_at[y])
            said = [(symbol, step) for symbol, step in said if symbol == "=" or step >= since]
            if not said:
                return "tier"
        elif not said:
            return None
        latest = max(step for _, step in said)
        symbols = {symbol for symbol, step in said if step == latest}
        return symbols.pop() if len(symbols) == 1 else "conflict"

    def cyclic(self, ids):
        """The outcomes on a cycle of `better` (each reaches the other), over the outcomes `ids`."""
        reach = {x: {y for y in ids if self.better(x, y)} for x in ids}
        changed = True
        while changed:
            changed = False
            for x in ids:
                more = set().union(*(reach[y] for y in reach[x])) - reach[x]
                if more:
                    reach[x] |= more
                    changed = True
        return {x for x in ids if x in reach[x]}

    def at_least(self, x, y):
        return self.rel(x, y) in (">", "=", "tier")

    def better(self, x, y):
        return self.rel(x, y) == ">"


@dataclass(frozen=True)
class Judgement:
    """What stands over some states under some order."""

    standing: tuple[str, ...]  # options not dominated
    best: tuple[str, ...]  # standing options at least as good as every other standing one in every state
    classes: int  # classes among the standing options
    ruled_out: tuple[tuple[str, str], ...] = ()  # (option, the first option that dominates it)


class Table:
    """The options' outcomes in every state still possible: facts shrink an unknown's answers, an unknown left with one
    is settled. A state no cell matches is a gap (ADR 0019 decision 4)."""

    def __init__(self, tree):
        self.tree = tree
        self.options = [option for option in tree.options if not option.dropped]
        self.possible = tree.possible()
        self.open = [unknown for unknown in tree.unknowns if len(self.possible[unknown.id]) > 1]
        names = [unknown.id for unknown in tree.unknowns]
        count = 1
        for name in names:
            count *= len(self.possible[name])
        if count > MAX_STATES:
            raise Unusable(
                EXIT_INPUT,
                f"{count} states from {len(self.open)} open unknowns: more than {MAX_STATES}. "
                "Settle an unknown or drop one before this tree is read",
            )
        self.states = [
            dict(zip(names, answers, strict=True)) for answers in product(*(self.possible[n] for n in names))
        ]
        by_option = defaultdict(list)
        for cell in tree.cells:
            by_option[cell.option].append(cell)
        self.cols = {
            option.id: [self.outcome(by_option[option.id], state) for state in self.states] for option in self.options
        }
        self.everything = list(range(len(self.states)))

    @staticmethod
    def outcome(cells, state):
        for cell in cells:
            if all(state[unknown] == answer for unknown, answer in cell.when.items()):
                return cell.outcome
        return None

    def where(self, unknown, answer):
        """The indexes of the states in which `unknown` is `answer`."""
        return [index for index, state in enumerate(self.states) if state[unknown] == answer]

    def judge(self, indexes, order):
        """Who stands, who is best and how many classes stand, over the states at `indexes` under `order`."""
        ids = [option.id for option in self.options]
        at_least, better_somewhere = {}, {}
        for one, other in permutations(ids, 2):
            seen = {(self.cols[one][i], self.cols[other][i]) for i in indexes}
            at_least[one, other] = all(order.at_least(x, y) for x, y in seen)
            better_somewhere[one, other] = any(order.better(x, y) for x, y in seen)
        standing, ruled_out = [], []
        for option in ids:
            beaten_by = [o for o in ids if o != option and at_least[o, option] and better_somewhere[o, option]]
            if beaten_by:
                ruled_out.append((option, beaten_by[0]))
            else:
                standing.append(option)
        best = [o for o in standing if all(at_least[o, other] for other in standing if other != o)]
        classes = []
        for option in standing:
            if not any(at_least[option, c] and at_least[c, option] for c in classes):
                classes.append(option)
        return Judgement(tuple(standing), tuple(best), len(classes), tuple(ruled_out))

    def changes_nothing(self, unknown):
        """True when no option's outcome depends on `unknown`, in any state still possible."""
        seen = {}
        for index, state in enumerate(self.states):
            rest = tuple(answer for name, answer in state.items() if name != unknown)
            row = tuple(self.cols[option.id][index] for option in self.options)
            if seen.setdefault(rest, row) != row:
                return False
        return True

    def gaps(self):
        """The `(option, state)` pairs no cell matches, the state written over the open unknowns only."""
        open_names = [unknown.id for unknown in self.open]
        return [
            (option.id, {name: self.states[index][name] for name in open_names})
            for option in self.options
            for index in self.everything
            if self.cols[option.id][index] is None
        ]


def verdict(judgements, stop, inert):
    """ADR 0014 decision 3, over any number of answers (ADR 0020 decision 4): `zero`, `positive` or `undetermined`.

    Zero: a stop; or the question changes nothing and is independent of the rest (`inert`); or one option is best under
    every answer; or all its answers but one settle the choice and every option standing in the one that does not is
    also best in each of the others. Positive: no option stands under every answer. Otherwise the order does not say."""
    if stop or inert:
        return "zero"
    best = [set(j.best) for j in judgements]
    if all(best) and set.intersection(*best):
        return "zero"
    unsettled = [index for index, answer_best in enumerate(best) if not answer_best]
    if len(unsettled) == 1:
        stands = set(judgements[unsettled[0]].standing)
        if all(stands <= answer_best for index, answer_best in enumerate(best) if index != unsettled[0]):
            return "zero"
    if not set.intersection(*(set(j.standing) for j in judgements)):
        return "positive"
    return "undetermined"


@dataclass(eq=False)
class Question:
    """One candidate for the next question: an unknown or an order question, with a scenario per answer."""

    kind: str  # "unknown", "placement" or "pair"
    id: str
    question: str
    labels: list[str]
    says: list[str | None]  # what each answer states, for an order question
    scenarios: list  # per answer: (state indexes, order)
    cost: str | None  # None: the file sets none, so this question is not tie-broken by cost (ADR 0021 decision 5)
    position: int
    inert: bool = False
    errand_out: bool = False
    extra: dict = field(default_factory=dict)
    hypotheses: list = field(default_factory=list)  # an order question: per answer, the (kind, ids) statement it says
    judgements: list = field(default_factory=list)
    verdict: str = ""
    worst: int = 0
    mean: Fraction = Fraction(0)
    use_cost: bool = False  # set once the tie group is known: every question tied with this one has a cost

    @property
    def rung(self):
        return RUNG[self.cost] if self.cost is not None else None

    @property
    def sort_key(self):
        """ADR 0021 decision 1: classes first (the worst answer, then the mean), then the cheaper rung when every
        question of the tie has one, then an unknown before an order question (ADR 0020 decision 3), then the order the
        file names them."""
        return (self.worst, self.mean, self.rung if self.use_cost else 0, self.kind != "unknown", self.position)


def errands_out(tree):
    """The nodes a step asked for and nothing has answered yet (ADR 0019 decision 7: a step with no reply, its answer
    coming as a later step with the same `for`)."""
    out = set()
    for index, step in enumerate(tree.steps):
        if step.has_reply:
            continue
        for node in step.served:
            if not any(later.has_reply and node in later.served for later in tree.steps[index + 1 :]):
                out.add(node)
    return out


def unknown_questions(table, order, pending):
    questions = []
    unknowns = table.tree.unknowns
    open_ids = {unknown.id for unknown in table.open}
    for position, unknown in enumerate(unknowns):
        if unknown.id not in open_ids:
            continue
        answers = table.possible[unknown.id]
        tied = bool(unknown.tied_to) or any(unknown.id in other.tied_to for other in unknowns)
        questions.append(
            Question(
                "unknown",
                unknown.id,
                unknown.question,
                list(answers),
                [None] * len(answers),
                [(table.where(unknown.id, answer), order) for answer in answers],
                unknown.cost,
                position,
                inert=not tied and table.changes_nothing(unknown.id),
                errand_out=unknown.id in pending,
            )
        )
    return questions


def order_questions(table, statements, order, base, first):
    """ADR 0020 decisions 1 and 2: the placements and pairs a standing option needs. `first` is where their positions
    start, so they sort after the unknowns on a full tie."""
    words = {outcome.id: outcome.words for outcome in table.tree.outcomes}
    ids = list(words)
    cyclic = order.cyclic(ids)
    # The options a question could help: those that stand, and those that lead to an outcome on a cycle of the person's
    # order, since a cycle can rule every option out and the comparisons on it are the ones to ask again.
    involved = [
        option
        for option in (o.id for o in table.options)
        if option in base.standing or any(outcome in cyclic for outcome in table.cols[option])
    ]
    reached = defaultdict(set)  # state index -> the outcomes those options lead to there
    for option in involved:
        for index, outcome in enumerate(table.cols[option]):
            if outcome is not None:
                reached[index].add(outcome)
    questions = []

    def add(kind, ident, text, labels, says, hypotheses, extra):
        scenarios = [(table.everything, Order([*statements, (*hypothesis, inf)])) for hypothesis in hypotheses]
        cost = PLACEMENT_COST if kind == "placement" else PAIR_COST
        questions.append(
            Question(
                kind,
                ident,
                text,
                labels,
                says,
                scenarios,
                cost,
                first + len(questions),
                extra=extra,
                hypotheses=hypotheses,
            )
        )

    for outcome in ids:
        if outcome in order.tier or not any(outcome in outcomes for outcomes in reached.values()):
            continue
        add(
            "placement",
            f"placement:{outcome}",
            f"is {words[outcome]!r} acceptable?",
            ["yes", "no"],
            [f"{words[outcome]!r} is acceptable", f"{words[outcome]!r} is not acceptable"],
            [(ACCEPTABLE, (outcome,)), (NOT_ACCEPTABLE, (outcome,))],
            {"outcome": outcome},
        )
    # Two standing options must lead to the two outcomes in one state: the pair is a comparison the choice needs.
    needed = {
        frozenset(pair)
        for index in table.everything
        for pair in combinations(sorted({table.cols[o][index] for o in involved} - {None}), 2)
    }
    for one, other in combinations(ids, 2):
        if frozenset((one, other)) not in needed:
            continue
        # Uncompared or tied by tier (ADR 0020 decision 2), or one the person contradicted, to ask again (ADR 0019 d6).
        if order.rel(one, other) not in (None, "tier", "conflict") and not (one in cyclic and other in cyclic):
            continue
        add(
            "pair",
            f"pair:{one}:{other}",
            f"which is better: {words[one]!r} or {words[other]!r}?",
            ["better", "worse", "same"],
            [
                f"{words[one]!r} is better than {words[other]!r}",
                f"{words[other]!r} is better than {words[one]!r}",
                f"{words[one]!r} and {words[other]!r} are the same",
            ],
            [("better", (one, other)), ("better", (other, one)), ("same", (one, other))],
            {"outcomes": [one, other]},
        )
    return questions


def contradictions(table, order):
    """What the person said that cannot all hold, to ask again about (ADR 0019 decision 6: loaded, never refused)."""
    ids = [outcome.id for outcome in table.tree.outcomes]
    found = []
    if order.misplaced:
        found.append(
            {"kind": "placed both ways", "outcomes": [i for i in ids if i in order.misplaced]},
        )
    for one, other in combinations(ids, 2):
        if order.rel(one, other) == "conflict":
            found.append({"kind": "statements disagree", "outcomes": [one, other]})
    cyclic = order.cyclic(ids)
    if cyclic:
        found.append({"kind": "cycle", "outcomes": [i for i in ids if i in cyclic]})
    return found


def evaluate(tree, ahead=None):
    """The whole reading of a tree, as the JSON result. `ahead` is the id of a question (or `next`) to read one answer
    ahead of (ADR 0026): the result then holds an `ahead` key with the reading after each of its answers."""
    table = Table(tree)
    statements = [(order.kind, order.ids, order.step) for order in tree.orders]
    order = Order(statements)
    base = table.judge(table.everything, order)
    stop = bool(base.best)
    pending = errands_out(tree)

    questions = unknown_questions(table, order, pending)
    if not stop:
        questions += order_questions(table, statements, order, base, len(tree.unknowns))
    for question in questions:
        question.judgements = [table.judge(indexes, scenario) for indexes, scenario in question.scenarios]
        question.verdict = verdict(question.judgements, stop, question.inert)
        classes = [j.classes for j in question.judgements]
        question.worst, question.mean = max(classes), Fraction(sum(classes), len(classes))
    asked = [q for q in questions if q.verdict != "zero"]
    ties = defaultdict(list)
    for question in asked:
        ties[question.worst, question.mean].append(question)
    for tie in ties.values():  # a cost breaks a tie only when every question in it has one (ADR 0021 decision 5)
        for question in tie:
            question.use_cost = all(other.cost is not None for other in tie)
    ranked = sorted(asked, key=lambda q: q.sort_key)
    zero = [q for q in questions if q.verdict == "zero"]
    ordered = [*ranked, *zero]
    waiting = [q for q in ranked if q.errand_out]
    live = [q for q in ranked if not q.errand_out]
    chosen = live[0] if live else None
    gaps = table.gaps()
    names = {option.id: option.name for option in tree.options}
    open_ids = {unknown.id for unknown in table.open}
    result = {
        "tool": "tree",
        "decision": tree.decision,
        "options": [{"id": option.id, "name": option.name} for option in table.options],
        "dropped": [option.id for option in tree.options if option.dropped],
        "ruled_out": [{"option": option, "by": by, "name": names[option]} for option, by in base.ruled_out],
        "stop": stop,
        "best": list(base.best) if stop else [],
        "standing": list(base.standing),
        "classes": base.classes,
        "settled": {
            unknown.id: table.possible[unknown.id][0] for unknown in tree.unknowns if unknown.id not in open_ids
        },
        "gaps": {
            "count": len(gaps),
            "examples": [{"option": option, "state": state} for option, state in gaps[:10]],
        },
        "contradictions": contradictions(table, order),
        "candidates": [describe(question, ranked) for question in ordered],
        "next": None
        if chosen is None
        else {
            "kind": chosen.kind,
            "id": chosen.id,
            "question": chosen.question,
            "cost": chosen.cost,
            # ADR 0021 decision 1: a cheaper question ranked below it, which the skill says it passed over
            "passed_over": [
                q.id
                for q in ranked[ranked.index(chosen) + 1 :]
                if chosen.cost is not None and q.cost is not None and q.rung < chosen.rung
            ],
        },
        "waiting": [q.id for q in waiting] if not stop else [],
    }
    if ahead is not None:
        result["ahead"] = look_ahead(tree, result, questions, ahead)
    return result


def look_ahead(tree, result, questions, wanted):
    """ADR 0026: the reading of this tree after each answer to one question, a level deep and never stored.

    `wanted` is a question's id, or `next`. Each answer is added to a copy of the tree as the row the skill writes for it
    (a fact for an unknown; a statement of the order, dated after every step, for a placement or a pair), and the copy is
    read like the file. What it says is what the file would say once the answer is in, and the skill checks it by
    running `decide-tree` on the real file."""
    if wanted == "next":
        if result["next"] is None:
            raise Unusable(EXIT_INPUT, "--ahead next: there is no next question to read ahead of")
        wanted = result["next"]["id"]
    asked = next((q for q in questions if q.id == wanted), None)
    if asked is None:
        known = ", ".join(q.id for q in questions) or "none"
        raise Unusable(EXIT_INPUT, f"--ahead {wanted}: not an open question of this tree (open: {known})")
    step = max((s.number for s in tree.steps), default=0) + 1
    then = []
    for index, label in enumerate(asked.labels):
        if asked.kind == "unknown":
            changed = replace(tree, facts=[*tree.facts, Fact(asked.id, "(ahead)", answer=label)])
        else:
            kind, ids = asked.hypotheses[index]
            changed = replace(tree, orders=[*tree.orders, OrderStatement(kind, ids, "(ahead)", step)])
        after = evaluate(changed)
        entry = {"answer": label}
        if asked.says[index] is not None:
            entry["says"] = asked.says[index]
        entry.update(
            {key: after[key] for key in ("stop", "best", "standing", "ruled_out", "contradictions", "waiting")}
        )
        entry["next"] = None
        if after["next"] is not None:
            candidate = next(c for c in after["candidates"] if c["id"] == after["next"]["id"])
            entry["next"] = {**candidate, "passed_over": after["next"]["passed_over"]}
        then.append(entry)
    return {"id": asked.id, "kind": asked.kind, "question": asked.question, "then": then}


def describe(question, ranked):
    """One candidate as JSON: its key, its verdict and who stands under each answer."""
    answers = []
    for label, says, judgement in zip(question.labels, question.says, question.judgements, strict=True):
        entry = {"answer": label}
        if says is not None:
            entry["says"] = says
        entry.update(standing=list(judgement.standing), best=list(judgement.best), classes=judgement.classes)
        answers.append(entry)
    return {
        "kind": question.kind,
        "id": question.id,
        "question": question.question,
        **question.extra,
        "verdict": question.verdict,
        "rank": ranked.index(question) + 1 if question in ranked else None,
        "key": {"worst": question.worst, "mean": round(float(question.mean), 4)},
        "cost": question.cost,
        "errand": question.cost == "errand",
        "errand_out": question.errand_out,
        "answers": answers,
    }


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="decide-tree",
        description=(
            "Read a decision's tree file (ADR 0019) and print, as JSON, whether to stop, the verdict of each open "
            "question and the next one to ask (ADRs 0014, 0020 and 0021). Nothing is stored: the file is the only state."
        ),
        epilog=(
            "Exit codes: 0 read, 2 the tree file is unusable (the message names the row), 3 the output is unusable. "
            "Result keys: stop, best, standing, ruled_out, settled, gaps, contradictions, candidates (every open unknown "
            "and order question: verdict, rank, key, cost and who stands under each answer), next, waiting; with "
            "--ahead, ahead (the reading after each answer to one question)."
        ),
    )
    parser.add_argument("tree", nargs="?", default="-", help="the tree file, TOML (default or '-': stdin)")
    parser.add_argument("-o", "--output", help="write the JSON to this file, replaced whole (default: stdout)")
    parser.add_argument(
        "--ahead",
        metavar="ID",
        help=(
            "also read one answer ahead of the question ID (a candidate's id, or `next`): the result gains an `ahead` "
            "key with, for each of its answers, the stop test, who stands and the next question after it (ADR 0026). "
            "Nothing is written; the file is read as it is"
        ),
    )
    return parser.parse_args(argv)


def run(argv):
    """The command, as a function: returns the exit code."""
    args = parse_args(argv)
    try:
        if args.tree == "-" and sys.stdin.isatty():
            raise Unusable(EXIT_INPUT, "no tree file: give a path, or pipe the file in")
        if args.output:
            check_output(args.output)
        result = evaluate(load_file(args.tree), ahead=args.ahead)
    except Unusable as error:
        print(f"decide-tree: {error}", file=sys.stderr)
        return error.code
    if args.output:
        try:
            write_result(args.output, result)
        except OSError as error:
            print(f"decide-tree: cannot write {args.output}: {error}", file=sys.stderr)
            return EXIT_OUTPUT
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return EXIT_ANSWERED


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
