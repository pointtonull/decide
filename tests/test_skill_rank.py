"""The rows SKILL.md tells the skill to write for a `decide-rank` result (ADR 0027): `same` for each tier with more than
one outcome, and `better` once for every way to take one outcome from each tier. They must read back as the tiers say,
for every pair, since a `better` list is one statement and the tree does no closure across statements."""

import re
from itertools import combinations, product
from pathlib import Path

import pytest

from decide.tree import Order, evaluate
from decide.treefile import load

SKILL = Path(__file__).parent.parent / "skills" / "decide-together" / "SKILL.md"
FENCED = re.search(r"```toml\n(.*?)```", SKILL.read_text(), re.S)
assert FENCED, "SKILL.md has lost its tree file example"
EXAMPLE = FENCED.group(1)
# the example without what the person said at q2, so that only the rows under test say anything about the outcomes
NO_ORDER = re.sub(r"\[\[order\]\].*?by = \"q2\".*?\n", "", EXAMPLE, flags=re.S)
assert "better = " not in NO_ORDER

PLACED_TOGETHER = """
[[step]]
id = "q4"
how = "yesno"
question = "Is 'painted by me' acceptable to you?"
reply = "yes"

[[order]]
acceptable = ["diy_done", "hire_in"]
by = "q4"
"""


def ids(row):
    return "[" + ", ".join(f'"{one}"' for one in row) + "]"


def rows_for(tiers, step="q5"):
    """The step and the rows the text says to write for a rank result `tiers` (lists of outcome ids, best first)."""
    reply = ", ".join(f'"{" = ".join(tier)}"' for tier in tiers)
    out = [f'\n[[step]]\nid = "{step}"\nhow = "sort"\nquestion = "Which ending is better?"\nreply = [{reply}]\n']
    out += [f'[[order]]\nsame = {ids(tier)}\nby = "{step}"\n' for tier in tiers if len(tier) > 1]
    if len(tiers) > 1:
        out += [f'[[order]]\nbetter = {ids(row)}\nby = "{step}"\n' for row in product(*tiers)]
    return "\n".join(out)


def statements(text):
    return Order([(order.kind, order.ids, order.step) for order in load(text).orders])


def expected(tiers, one, other):
    place = {outcome: index for index, tier in enumerate(tiers) for outcome in tier}
    return "=" if place[one] == place[other] else ">" if place[one] < place[other] else "<"


TIERS = {
    "no tie": [["hire_in"], ["diy_done"], ["hire_over"], ["old"]],
    "a tie in the middle": [["hire_in"], ["diy_done", "hire_over"], ["old"]],
    "a tie at the top": [["hire_in", "diy_done"], ["hire_over"], ["old"]],
    "two ties": [["hire_in", "diy_done"], ["hire_over", "old"]],
    "a tie of three": [["hire_in"], ["diy_done", "hire_over", "old"]],
    "everything the same": [["hire_in", "diy_done", "hire_over", "old"]],
}


@pytest.mark.parametrize("tiers", TIERS.values(), ids=TIERS.keys())
def test_the_rows_read_back_as_the_tiers_say_for_every_pair(tiers):
    order = statements(NO_ORDER + rows_for(tiers))
    for one, other in combinations([outcome for tier in tiers for outcome in tier], 2):
        assert order.rel(one, other) == expected(tiers, one, other), (one, other)
        assert order.rel(other, one) == expected(tiers, other, one), (other, one)


@pytest.mark.parametrize("tiers", TIERS.values(), ids=TIERS.keys())
def test_the_rows_say_the_newest_thing_over_what_the_example_said_before(tiers):
    """The example's q2 ranks the four outcomes strictly: a rank run after it replaces what it says, ties included."""
    order = statements(EXAMPLE + rows_for(tiers))
    assert order.rel("diy_done", "hire_over") == expected(tiers, "diy_done", "hire_over")


def test_a_pair_a_rank_run_settled_is_asked_no_more():
    pair = "pair:hire_in:diy_done"
    assert pair in {c["id"] for c in evaluate(load(EXAMPLE + PLACED_TOGETHER))["candidates"]}
    for tiers in ([["hire_in"], ["diy_done"]], [["diy_done"], ["hire_in"]], [["hire_in", "diy_done"]]):
        result = evaluate(load(EXAMPLE + PLACED_TOGETHER + rows_for(tiers)))
        assert pair not in {c["id"] for c in result["candidates"]}, tiers


def test_a_run_of_one_tier_writes_a_same_row_and_no_better_row():
    text = rows_for([["hire_in", "diy_done"]])
    assert "same = " in text and "better = " not in text


def test_one_better_row_per_way_to_take_one_outcome_from_each_tier():
    text = rows_for(TIERS["two ties"])
    assert text.count("better = ") == 4 and text.count("same = ") == 2
