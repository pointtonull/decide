"""The tree file reader (ADR 0019 decision 8, and the `cost` of ADR 0021 decision 5): what loads, and what is refused
with a message that names the row."""

from pathlib import Path

import pytest

from decide.common import EXIT_INPUT, Unusable
from decide.treefile import COSTS, load, load_file

PAINTERS = Path(__file__).parent / "data" / "painters.toml"

# The smallest file that loads: two options, one unknown, one outcome, one step that said the first option.
BASE = """
decision = "Tea or coffee?"

[[step]]
id = "q1"
how = "request"
reply = "Tea or coffee?"

[[option]]
id = "tea"
name = "tea"
by = "q1"

[[option]]
id = "coffee"
name = "coffee"

[[unknown]]
id = "sleep"
question = "did I sleep well?"
answers = ["yes", "no"]

[[outcome]]
id = "calm"
words = "a calm morning"
"""


def refused(text):
    with pytest.raises(Unusable) as error:
        load(text, "t.toml")
    assert error.value.code == EXIT_INPUT
    return str(error.value)


def test_the_painters_file_of_adr_0019_loads():
    tree = load_file(PAINTERS)
    assert [option.id for option in tree.options] == ["diy", "hire"]
    assert [unknown.id for unknown in tree.unknowns] == ["landlord", "quote", "weekend"]
    assert len(tree.cells) == 6
    assert [(order.kind, order.step) for order in tree.orders] == [("better", 2)]
    assert [step.id for step in tree.steps if not step.has_reply] == ["q5"]
    assert tree.possible() == {"landlord": ("yes", "no"), "quote": ("within",), "weekend": ("free",)}


def test_the_smallest_file_loads():
    tree = load(BASE)
    assert tree.decision == "Tea or coffee?"
    assert [option.id for option in tree.options] == ["tea", "coffee"]
    assert tree.unknowns[0].cost is None


def test_a_not_fact_takes_one_answer_away():
    tree = load(BASE + '\n[[fact]]\nunknown = "sleep"\nnot = "no"\nby = "q1"\n')
    assert tree.possible() == {"sleep": ("yes",)}


@pytest.mark.parametrize("cost", COSTS)
def test_every_rung_of_the_cost_order_is_a_cost(cost):
    text = BASE.replace('answers = ["yes", "no"]', f'answers = ["yes", "no"]\ncost = "{cost}"')
    assert load(text).unknowns[0].cost == cost


def test_the_cost_order_is_the_one_of_adr_0021():
    assert COSTS == ("lookup", "yesno", "choice", "threshold", "ranking", "errand")


def test_what_the_reader_leaves_to_the_engine_loads():
    # ADR 0019 decision 8: a gap in the table, an unknown no cell mentions and a node with no `by` are not refusals.
    tree = load(BASE + '\n[[cell]]\noption = "tea"\noutcome = "calm"\nwhen = { sleep = "yes" }\n')
    assert len(tree.cells) == 1


# ---- refusals: each one names its row ----


@pytest.mark.parametrize(
    "text, said",
    [
        ("decision = [", "syntax"),
        ("", "decision"),
        ('decision = " "', "decision"),
        (BASE + 'colour = "red"\n', "unknown key 'colour'"),
        (BASE.replace("[[step]]", "extra = 1\n[[step]]", 1), "top level: unknown key 'extra'"),
        (BASE + "\n[[mystery]]\nid = 'x'\n", "top level: unknown key 'mystery'"),
        (BASE.replace('how = "request"', 'how = "request"\nmood = "up"'), "[[step]] 'q1': unknown key 'mood'"),
        (BASE.replace('id = "q1"', 'id = "first"'), "q followed by a number"),
        (BASE.replace('how = "request"', 'how = "shout"'), "unknown how 'shout'"),
        (BASE.replace('how = "request"', 'how = "lookup"'), "look-up needs a `source`"),
        (BASE.replace('id = "tea"', 'id = "Tea"'), "lowercase letters"),
        (BASE.replace('id = "tea"', 'id = "q7"'), "reserved for steps"),
        (BASE.replace('id = "coffee"', 'id = "tea"'), "already a option"),
        (BASE.replace('id = "sleep"', 'id = "tea"'), "already a option"),
        (BASE.replace('by = "q1"', 'by = "q9"'), "names no step"),
        (BASE.replace('[[option]]\nid = "coffee"\nname = "coffee"\n', ""), "1 option"),
        (BASE.replace('["yes", "no"]', '["yes"]'), "two or more distinct"),
        (BASE.replace('["yes", "no"]', '["yes", "yes"]'), "two or more distinct"),
        (BASE.replace('["yes", "no"]', '["yes", ""]'), "two or more distinct"),
        (BASE.replace('["yes", "no"]', '["yes", "no"]\nnotes = { maybe = "x" }'), "a note on 'maybe'"),
        (BASE.replace('["yes", "no"]', '["yes", "no"]\ncost = "cheap"'), "unknown cost 'cheap'"),
        (BASE.replace('["yes", "no"]', '["yes", "no"]\ncost = 3'), "'cost' must be a string"),
        (BASE.replace('["yes", "no"]', '["yes", "no"]\ntied_to = "sleep"'), "tied_to 'sleep' must name another"),
        (BASE.replace('["yes", "no"]', '["yes", "no"]\ntied_to = "nap"'), "tied_to 'nap' must name another"),
        (BASE.replace('answers = ["yes", "no"]', 'answers = "yes"'), "'answers' must be a list of strings"),
        (BASE.replace('words = "a calm morning"\n', ""), "missing 'words'"),
        (BASE + '\n[[cell]]\noption = "milk"\noutcome = "calm"\n', "option 'milk', which is not declared"),
        (BASE + '\n[[cell]]\noption = "tea"\noutcome = "rain"\n', "outcome 'rain', which is not declared"),
        (
            BASE + '\n[[cell]]\noption = "tea"\noutcome = "calm"\nwhen = { nap = "yes" }\n',
            "unknown 'nap', which is not declared",
        ),
        (
            BASE + '\n[[cell]]\noption = "tea"\noutcome = "calm"\nwhen = { sleep = "maybe" }\n',
            "'maybe', which is not an answer of 'sleep'",
        ),
        (BASE + '\n[[fact]]\nunknown = "nap"\nanswer = "yes"\nby = "q1"\n', "unknown 'nap', which is not declared"),
        (BASE + '\n[[fact]]\nunknown = "sleep"\nby = "q1"\n', "exactly one of `answer`"),
        (BASE + '\n[[fact]]\nunknown = "sleep"\nanswer = "yes"\nnot = "no"\nby = "q1"\n', "exactly one of `answer`"),
        (BASE + '\n[[fact]]\nunknown = "sleep"\nanswer = "maybe"\nby = "q1"\n', "'maybe' is not an answer"),
        (BASE + '\n[[fact]]\nunknown = "sleep"\nanswer = "yes"\n', "missing 'by'"),
        (BASE + '\n[[order]]\nbetter = ["calm", "calm"]\nby = "q1"\n', "an outcome twice"),
        (BASE + '\n[[order]]\nbetter = ["calm"]\nby = "q1"\n', "needs two or more outcomes"),
        (BASE + '\n[[order]]\nacceptable = []\nby = "q1"\n', "needs an outcome"),
        (BASE + '\n[[order]]\nbetter = ["calm", "rain"]\nby = "q1"\n', "outcome 'rain', which is not declared"),
        (BASE + '\n[[order]]\nby = "q1"\n', "needs exactly one of"),
        (BASE + '\n[[order]]\nacceptable = ["calm"]\nsame = ["calm", "calm"]\nby = "q1"\n', "needs exactly one of"),
    ],
)
def test_a_file_the_reader_refuses_says_what_and_where(text, said):
    assert said in refused(text)


def test_every_refusal_starts_with_the_file_name():
    assert refused("decision = [").startswith("t.toml: ")


def test_step_numbers_must_increase():
    text = BASE + '\n[[step]]\nid = "q1"\nhow = "chat"\nreply = "x"\n'
    assert "must increase" in refused(text)
    text = BASE.replace('id = "q1"', 'id = "q3"').replace('by = "q1"', 'by = "q3"')
    assert "must increase" in refused(text + '\n[[step]]\nid = "q2"\nhow = "chat"\nreply = "x"\n')


def test_a_step_with_no_reply_cannot_be_what_someone_said():
    text = BASE + '\n[[step]]\nid = "q2"\nhow = "chat"\nquestion = "x?"\nfor = ["sleep"]\n'
    text += '\n[[fact]]\nunknown = "sleep"\nanswer = "yes"\nby = "q2"\n'
    assert "no reply" in refused(text)


def test_a_for_names_a_node_that_exists():
    text = BASE + '\n[[step]]\nid = "q2"\nhow = "chat"\nquestion = "x?"\nfor = ["nap"]\n'
    assert "`for` names 'nap'" in refused(text)


def test_a_dropped_option_names_a_step():
    assert "dropped 'q4' names no step" in refused(BASE.replace('name = "coffee"', 'name = "coffee"\ndropped = "q4"'))


def test_every_option_dropped_is_refused():
    text = BASE.replace('name = "coffee"', 'name = "coffee"\ndropped = "q1"')
    text = text.replace('name = "tea"', 'name = "tea"\ndropped = "q1"')
    assert "every option is dropped" in refused(text)


def test_an_order_by_a_look_up_is_refused():
    text = BASE.replace('how = "request"', 'how = "lookup"\nsource = "a book"')
    assert "a look-up" in refused(text + '\n[[order]]\nacceptable = ["calm"]\nby = "q1"\n')


def test_two_cells_that_disagree_on_one_state_are_refused():
    cells = (
        '\n[[cell]]\noption = "tea"\noutcome = "calm"\nwhen = { sleep = "yes" }\n'
        '\n[[cell]]\noption = "tea"\noutcome = "calm2"\nwhen = { sleep = "yes" }\n'
    )
    text = BASE + '\n[[outcome]]\nid = "calm2"\nwords = "another"\n' + cells
    assert "[[cell]] #2: disagrees with [[cell]] #1" in refused(text)


def test_a_cell_with_a_partial_when_disagrees_with_a_narrower_one():
    cells = (
        '\n[[cell]]\noption = "tea"\noutcome = "calm"\n'
        '\n[[cell]]\noption = "tea"\noutcome = "calm2"\nwhen = { sleep = "no" }\n'
    )
    text = BASE + '\n[[outcome]]\nid = "calm2"\nwords = "another"\n' + cells
    assert "disagrees" in refused(text)


def test_cells_of_different_states_do_not_disagree():
    cells = (
        '\n[[cell]]\noption = "tea"\noutcome = "calm"\nwhen = { sleep = "yes" }\n'
        '\n[[cell]]\noption = "tea"\noutcome = "calm2"\nwhen = { sleep = "no" }\n'
    )
    assert len(load(BASE + '\n[[outcome]]\nid = "calm2"\nwords = "another"\n' + cells).cells) == 2


def test_facts_that_leave_an_unknown_no_answer_are_refused():
    text = BASE + '\n[[fact]]\nunknown = "sleep"\nanswer = "yes"\nby = "q1"\n'
    text += '\n[[fact]]\nunknown = "sleep"\nanswer = "no"\nby = "q1"\n'
    assert "[[unknown]] 'sleep': the facts leave it no answer" in refused(text)


def test_a_key_written_below_a_table_header_gets_the_hint():
    said = refused(BASE + 'decision = "again"\n')
    assert "move it above the first one" in said


def test_a_row_is_named_by_its_id_or_its_place():
    assert "[[unknown]] 'sleep'" in refused(BASE.replace('["yes", "no"]', '["yes"]'))
    assert "[[cell]] #1" in refused(BASE + '\n[[cell]]\noption = "milk"\noutcome = "calm"\n')


def test_a_missing_file_and_an_empty_one_are_refused(tmp_path):
    with pytest.raises(Unusable) as error:
        load_file(tmp_path / "nothing.toml")
    assert error.value.code == EXIT_INPUT and "cannot read" in str(error.value)
    empty = tmp_path / "empty.toml"
    empty.write_text("  \n")
    with pytest.raises(Unusable) as error:
        load_file(empty)
    assert "empty" in str(error.value)
