"""The tree file in SKILL.md (ADR 0007 decisions 15 to 17): its example loads, and each step the text tells the skill to
write (an errand sent and answered, a placement, a pair, a "depends") gives the reading the text says it gives."""

import json
import re
from pathlib import Path

from decide.tree import evaluate
from decide.treefile import load

SKILL = Path(__file__).parent.parent / "skills" / "decide-together" / "SKILL.md"
FENCED = re.search(r"```toml\n(.*?)```", SKILL.read_text(), re.S)
assert FENCED, "SKILL.md has lost its tree file example"
EXAMPLE = FENCED.group(1)


def read(extra=""):
    return evaluate(load(EXAMPLE + extra))


def by_id(result):
    return {c["id"]: c for c in result["candidates"]}


def test_the_example_has_an_errand_out_and_the_weekend_next():
    result = read()
    assert result["stop"] is False
    assert result["waiting"] == ["quote"]
    assert result["next"]["id"] == "weekend"
    assert result["next"]["passed_over"] == []
    assert by_id(result)["quote"]["errand_out"] is True


def test_the_fields_the_text_reads_are_in_the_result():
    result = read()
    for key in ("stop", "standing", "ruled_out", "gaps", "contradictions", "next", "waiting", "candidates"):
        assert key in result
    assert result["gaps"]["count"] == 0
    weekend = by_id(result)["weekend"]
    assert [a["answer"] for a in weekend["answers"]] == ["free", "busy"]
    # the line the text gives as its example: free leaves both standing, busy makes hiring best
    assert weekend["answers"][0]["standing"] == ["diy", "hire"]
    assert weekend["answers"][1]["best"] == ["hire"]
    assert {"verdict", "rank", "key", "cost", "errand", "errand_out"} <= weekend.keys()


def test_the_errand_is_tied_with_next_while_unsent():
    unsent = EXAMPLE[: EXAMPLE.index("[[step]]           # an errand sent")]
    result = evaluate(load(unsent))
    quote, weekend = by_id(result)["quote"], by_id(result)["weekend"]
    assert result["waiting"] == []
    assert result["next"]["id"] == "weekend"
    assert quote["errand"] and not quote["errand_out"]
    assert quote["key"] == weekend["key"]  # the case in which the text asks whether to send it now


def test_asking_the_rest_first_means_the_first_ranked_non_errand():
    unsent = EXAMPLE[: EXAMPLE.index("[[step]]           # an errand sent")]
    ranked = [c for c in evaluate(load(unsent))["candidates"] if c["rank"] is not None]
    assert [c["id"] for c in ranked if not c["errand"]][0] == "weekend"


def test_the_errand_answered_leaves_waiting():
    result = read(
        """
[[step]]
id = "q4"
how = "chat"
question = "What did the painter quote?"
reply = "Within what I can pay."
for = ["quote"]

[[fact]]
unknown = "quote"
answer = "within"
by = "q4"
"""
    )
    assert result["waiting"] == []
    assert result["settled"] == {"quote": "within"}


def test_the_stop_while_an_errand_is_out_empties_waiting():
    result = read(
        """
[[step]]
id = "q4"
how = "yesno"
question = "Is the weekend free to paint?"
reply = "no"
for = ["weekend"]

[[fact]]
unknown = "weekend"
answer = "busy"
by = "q4"
"""
    )
    assert result["stop"] is True
    assert result["waiting"] == []  # the text says to go by the step written, which has no reply
    assert [(r["option"], r["by"]) for r in result["ruled_out"]] == [("diy", "hire")]
    assert result["standing"] == ["hire"]


def test_a_placement_answered_yes_and_no_is_written_as_acceptable_and_not_acceptable():
    before = read()
    assert "placement:diy_done" in by_id(before)
    for kind in ("acceptable", "not_acceptable"):
        after = read(
            f"""
[[step]]
id = "q4"
how = "yesno"
question = "Is 'painted by me' acceptable to you?"
reply = "yes"

[[order]]
{kind} = ["diy_done"]
by = "q4"
"""
        )
        assert "placement:diy_done" not in by_id(after)


def test_a_depends_leaves_the_placement_open():
    after = read(
        """
[[step]]
id = "q4"
how = "yesno"
question = "Is 'painted by me' acceptable to you?"
reply = "depends"
note = "on how it looks"
"""
    )
    assert "placement:diy_done" in by_id(after)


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


def test_two_outcomes_in_one_tier_are_a_pair_to_ask():
    # a placement ties the outcomes in its tier, so which is better is a question of its own
    result = read(PLACED_TOGETHER)
    pair = by_id(result)["pair:hire_in:diy_done"]
    assert pair["kind"] == "pair"
    assert [a["answer"] for a in pair["answers"]] == ["better", "worse", "same"]


def test_a_pair_answered_is_written_as_better_or_same_and_asked_no_more():
    for row in (
        'better = ["hire_in", "diy_done"]',
        'better = ["diy_done", "hire_in"]',
        'same = ["hire_in", "diy_done"]',
    ):
        answered = read(
            PLACED_TOGETHER
            + f"""
[[step]]
id = "q5"
how = "choose"
question = "Which is better?"
reply = "the person's pick"

[[order]]
{row}
by = "q5"
"""
        )
        assert "pair:hire_in:diy_done" not in by_id(answered), row


UNSENT = EXAMPLE[: EXAMPLE.index("[[step]]           # an errand sent")]

SEND_NOW = """
[[step]]
id = "q3"
how = "yesno"
question = "Send the painter a request for a quote now, and go on with the other questions meanwhile?"
reply = "yes"

[[step]]
id = "q4"
how = "chat"
question = "Ask the painter for a quote."
for = ["quote"]
"""


def test_send_now_asked_then_sent_leaves_the_errand_waiting():
    result = evaluate(load(UNSENT + SEND_NOW))
    assert result["waiting"] == ["quote"]
    assert result["next"]["id"] == "weekend"


def test_send_now_answered_no_leaves_the_errand_unsent_and_the_rest_first():
    answered_no = """
[[step]]
id = "q3"
how = "yesno"
question = "Send the painter a request for a quote now, and go on with the other questions meanwhile?"
reply = "no"
"""
    result = evaluate(load(UNSENT + answered_no))
    assert result["waiting"] == []
    assert by_id(result)["quote"]["errand_out"] is False
    assert result["next"]["id"] == "weekend"


def test_with_only_the_errand_left_next_is_an_inert_order_question_ranked_last():
    # ADR 0022's consequence, which the text tells the skill to say: asked because nothing else is live
    result = read(
        """
[[step]]
id = "q4"
how = "yesno"
question = "Is the weekend free to paint?"
reply = "yes"

[[fact]]
unknown = "weekend"
answer = "free"
by = "q4"
"""
    )
    assert result["stop"] is False
    assert result["waiting"] == ["quote"]
    asked = by_id(result)[result["next"]["id"]]
    assert asked["kind"] in ("placement", "pair")
    assert len({tuple(a["standing"]) for a in asked["answers"]}) == 1  # no answer moves who stands


def test_next_is_null_when_nothing_but_the_errand_is_live():
    tiny = """
decision = "d"

[[step]]
id = "q1"
how = "request"
reply = "a or b?"

[[step]]
id = "q2"
how = "chat"
reply = ["ax", "b0", "ay"]

[[step]]
id = "q3"
how = "chat"
question = "Ask for u."
for = ["u"]

[[option]]
id = "a"
name = "a"

[[option]]
id = "b"
name = "b"

[[unknown]]
id = "u"
question = "which?"
answers = ["x", "y"]
cost = "errand"

[[outcome]]
id = "ax"
words = "ax"

[[outcome]]
id = "ay"
words = "ay"

[[outcome]]
id = "b0"
words = "b0"

[[cell]]
option = "a"
when = { u = "x" }
outcome = "ax"

[[cell]]
option = "a"
when = { u = "y" }
outcome = "ay"

[[cell]]
option = "b"
outcome = "b0"

[[order]]
better = ["ax", "b0", "ay"]
by = "q2"

[[order]]
acceptable = ["ax", "b0", "ay"]
by = "q2"
"""
    result = evaluate(load(tiny))
    assert result["stop"] is False
    assert result["next"] is None
    assert result["waiting"] == ["u"]


def inert(candidate):
    return len({tuple(a["standing"]) for a in candidate["answers"]}) == 1


WEEKEND_FREE = """
[[step]]
id = "q4"
how = "yesno"
question = "Is the weekend free to paint?"
reply = "yes"

[[fact]]
unknown = "weekend"
answer = "free"
by = "q4"
"""


def test_after_the_weekend_only_inert_questions_are_left_besides_the_errand():
    # ADR 0022's consequence: the errand alone moves who stands, so "ask the rest first" goes down the inert ones
    result = evaluate(load(UNSENT + WEEKEND_FREE))
    others = [c for c in result["candidates"] if c["rank"] is not None and not c["errand"]]
    assert others and all(inert(c) for c in others)
    quote = by_id(result)["quote"]
    assert quote["verdict"] == "positive" and not inert(quote)
    assert result["next"]["id"] == "quote"  # the errand, unsent, is what the tree keeps returning


def test_with_the_errand_out_next_is_an_inert_question_ranked_last_and_the_text_asks_it_all_the_same():
    result = read(WEEKEND_FREE)
    assert result["waiting"] == ["quote"]
    assert inert(by_id(result)[result["next"]["id"]])


def test_send_now_step_naming_the_unknown_before_the_request_still_leaves_it_out():
    with_for = SEND_NOW.replace('reply = "yes"', 'reply = "yes"\nfor = ["quote"]', 1)
    assert 'for = ["quote"]' in with_for.split("[[step]]")[1]
    result = evaluate(load(UNSENT + with_for))
    assert result["waiting"] == ["quote"]


def test_a_yesno_step_naming_the_unknown_after_the_request_clears_the_errand():
    # the reason the text keeps `for` off the send-now step
    late = """
[[step]]
id = "q3"
how = "chat"
question = "Ask the painter for a quote."
for = ["quote"]

[[step]]
id = "q4"
how = "yesno"
question = "Send the painter a request for a quote now?"
reply = "yes"
for = ["quote"]
"""
    assert evaluate(load(UNSENT + late))["waiting"] == []


# ---- a look-up that stays silent on the point (ADR 0025 finding 3) ----

TO_LOOK_UP = UNSENT.replace('cost = "errand"', 'cost = "lookup"')

SILENT = """
[[step]]
id = "q3"
how = "lookup"
source = "the painter's price page (first-hand)"
reply = "Prices by room size."
note = "silent on whether the ceiling is extra, so on what the quote would be"
"""


def sent(step, *unknowns):
    """The request step for one or several errands: no reply."""
    return f'\n[[step]]\nid = "{step}"\nhow = "chat"\nquestion = "asked"\nfor = {json.dumps(unknowns)}\n'


def came_back(step, *unknowns):
    """A reply that settles the quote, with the `for` given. "over" leaves the choice open: a stop would empty
    `waiting` whatever the `for` says."""
    return (
        f'\n[[step]]\nid = "{step}"\nhow = "chat"\nreply = "More than I can pay."\nfor = {json.dumps(unknowns)}\n'
        f'\n[[fact]]\nunknown = "quote"\nanswer = "over"\nby = "{step}"\n'
    )


def test_a_silent_look_up_left_as_a_look_up_is_handed_back():
    assert TO_LOOK_UP != UNSENT
    result = evaluate(load(TO_LOOK_UP + SILENT))  # why the text changes the cost
    assert result["settled"] == {}
    assert (result["next"]["id"], result["next"]["cost"]) == ("quote", "lookup")


def test_the_open_point_made_an_errand_and_sent_is_waited_for():
    result = evaluate(load(UNSENT + SILENT + sent("q4", "quote")))
    assert result["waiting"] == ["quote"]
    assert result["next"]["id"] == "weekend"


def test_a_silent_look_up_step_naming_the_unknown_after_the_request_clears_the_errand():
    # why the text puts no `for` on it
    late = sent("q3", "quote") + SILENT.replace('id = "q3"', 'id = "q4"') + 'for = ["quote"]\n'
    assert evaluate(load(UNSENT + late))["waiting"] == []


def test_one_request_for_two_errands_waits_for_both_until_each_is_answered():
    # any two unknowns will do: the reader does not ask who the request goes to
    both = UNSENT + sent("q3", "quote", "weekend")
    assert sorted(evaluate(load(both))["waiting"]) == ["quote", "weekend"]
    assert evaluate(load(both + came_back("q4", "quote")))["waiting"] == ["weekend"]
    # why the reply's `for` names only what it answers
    assert evaluate(load(both + came_back("q4", "quote", "weekend")))["waiting"] == []


def test_with_no_order_at_all_every_question_is_inert_and_the_errand_ties_the_weekend():
    # the first turn of most decisions: nothing the person said about the outcomes, so no fact can move who stands.
    # A smoke run on a text that held inert questions back asked nothing and sent the errand unasked here.
    no_order = re.sub(r"\[\[order\]\].*?by = \"q2\".*?\n", "", UNSENT, flags=re.S)
    assert "[[order]]" not in no_order
    result = evaluate(load(no_order))
    ranked = [c for c in result["candidates"] if c["rank"] is not None]
    assert ranked and all(inert(c) for c in ranked)
    assert result["next"]["id"] == "weekend"
    quote, weekend = by_id(result)["quote"], by_id(result)["weekend"]
    assert quote["errand"] and not quote["errand_out"] and quote["key"] == weekend["key"]


# ---- reading one answer ahead (ADR 0026) ----
# The skill prepares the next question from `decide-tree --ahead`, so each branch must equal what the real file says once
# the rows the text tells it to write for that answer are in. If they drift, a prepared screen asks the wrong question.

READ = ("stop", "best", "standing", "ruled_out", "contradictions", "waiting")


def rows(step, how, reply, row):
    """The step and the row the text says to append for one answer."""
    return f'\n[[step]]\nid = "{step}"\nhow = "{how}"\nquestion = "asked"\nreply = {json.dumps(reply)}\n\n{row}\n'


def fact(unknown, answer, step="q4"):
    return f'[[fact]]\nunknown = "{unknown}"\nanswer = "{answer}"\nby = "{step}"'


def order(kind, ids, step="q4"):
    return f'[[order]]\n{kind} = [{", ".join(f"{i!r}" for i in ids)}]\nby = "{step}"'.replace("'", '"')


def what_it_says(result):
    nxt = result["next"]
    out = {key: result[key] for key in READ}
    out["next"] = None if nxt is None else (nxt["id"], nxt["passed_over"], by_id(result)[nxt["id"]]["answers"])
    return out


def what_a_branch_says(entry):
    nxt = entry["next"]
    out = {key: entry[key] for key in READ}
    out["next"] = None if nxt is None else (nxt["id"], nxt["passed_over"], nxt["answers"])
    return out


NO_ORDER = re.sub(r"\[\[order\]\].*?by = \"q2\".*?\n", "", EXAMPLE, flags=re.S)
PAIR_STATE = EXAMPLE + PLACED_TOGETHER

# (the state's tree text, the question, each answer with the rows the text says to write for it)
AHEAD_CASES = {
    "weekend, the order known": (
        EXAMPLE,
        "weekend",
        {
            "free": rows("q4", "yesno", "yes", fact("weekend", "free")),
            "busy": rows("q4", "yesno", "no", fact("weekend", "busy")),
        },
    ),
    "weekend, no order yet": (
        NO_ORDER,
        "weekend",
        {
            "free": rows("q4", "yesno", "yes", fact("weekend", "free")),
            "busy": rows("q4", "yesno", "no", fact("weekend", "busy")),
        },
    ),
    "a placement": (
        EXAMPLE,
        "placement:diy_done",
        {
            "yes": rows("q4", "yesno", "yes", order("acceptable", ["diy_done"])),
            "no": rows("q4", "yesno", "no", order("not_acceptable", ["diy_done"])),
        },
    ),
    # A pair is a `decide-rank` run (ADR 0007 decision 20), and the skill prepares nothing for it. For a list of just the
    # two outcomes its rows are these, so the tool's reading of a pair holds for that run all the same.
    "a pair, as a rank run of two": (
        PAIR_STATE,
        "pair:hire_in:diy_done",
        {
            "better": rows("q5", "sort", ["hire_in", "diy_done"], order("better", ["hire_in", "diy_done"], "q5")),
            "worse": rows("q5", "sort", ["diy_done", "hire_in"], order("better", ["diy_done", "hire_in"], "q5")),
            "same": rows("q5", "sort", ["hire_in = diy_done"], order("same", ["hire_in", "diy_done"], "q5")),
        },
    ),
}


def test_every_branch_of_the_look_ahead_equals_the_file_with_that_answer_written():
    assert "[[order]]" not in NO_ORDER  # the state with no order really has none
    for name, (state, question, answers) in AHEAD_CASES.items():
        ahead = evaluate(load(state), ahead=question)["ahead"]
        assert ahead["id"] == question, name
        assert [e["answer"] for e in ahead["then"]] == list(answers), name
        for entry in ahead["then"]:
            written = evaluate(load(state + answers[entry["answer"]]))
            assert what_a_branch_says(entry) == what_it_says(written), (name, entry["answer"])


def test_the_look_ahead_of_next_is_the_look_ahead_of_its_id():
    result = evaluate(load(EXAMPLE), ahead="next")
    assert result["next"]["id"] == "weekend"
    assert result["ahead"] == evaluate(load(EXAMPLE), ahead="weekend")["ahead"]


def test_the_branches_the_text_says_to_use_and_the_ones_it_says_to_skip_both_exist_in_the_example():
    # the text prepares a screen only for a branch with a next question that is neither an errand nor a look-up, and no stop
    free, busy = evaluate(load(EXAMPLE), ahead="next")["ahead"]["then"]
    assert busy["stop"] is True and busy["next"] is None  # nothing to prepare: the stop is a full turn
    assert free["stop"] is False and free["next"]["kind"] == "placement" and free["next"]["cost"] == "yesno"


def test_an_option_found_by_a_look_up_loads_and_has_gaps_until_its_cells_are_drawn():
    result = read(
        """
[[step]]
id = "q4"
how = "lookup"
question = "Who else repaints rooms around here?"
reply = "Kept: a student crew. Left out: a decorator, over budget."
source = "a local listings page (made up)"

[[option]]
id = "crew"
name = "hire a student crew"
by = "q4"
"""
    )
    assert "crew" in result["standing"]
    assert result["gaps"]["count"] > read()["gaps"]["count"]


# ---- a fact the person does not know (ADR 0025 finding 1, ADR 0007) ----

DO_NOT_KNOW = """
[[step]]
id = "q4"
how = "yesno"
question = "Is the weekend free to paint?"
reply = "depends"
note = "I don't know; now an errand"
"""

ASKED_FOR_THE_WEEKEND = """
[[step]]
id = "q5"
how = "chat"
question = "Find out whether the weekend is free."
for = ["weekend"]
"""


def weekend_an_errand(text):
    changed = text.replace('cost = "yesno"', 'cost = "errand"')
    assert changed != text
    return changed


def test_a_depends_on_an_unknown_alone_gets_the_same_question_back():
    # the loop the text's rule is for: no fact, so the reading does not move
    assert evaluate(load(UNSENT + DO_NOT_KNOW))["next"]["id"] == "weekend"


def test_the_unknown_made_an_errand_is_passed_over_by_asking_the_rest_first():
    result = evaluate(load(weekend_an_errand(UNSENT) + DO_NOT_KNOW))
    ranked = [c for c in result["candidates"] if c["rank"] is not None]
    assert by_id(result)["weekend"]["errand"]
    assert [c["id"] for c in ranked if not c["errand"]][0] != "weekend"


def test_the_unknown_sent_as_an_errand_waits_and_another_question_is_next():
    result = evaluate(load(weekend_an_errand(EXAMPLE) + DO_NOT_KNOW + ASKED_FOR_THE_WEEKEND))
    assert result["waiting"] == ["quote", "weekend"]
    assert result["next"]["id"] != "weekend"


VISIT = """
[[unknown]]
id = "visit"
question = "is the family visit on?"
answers = ["on", "off"]
cost = "yesno"
"""


def test_a_named_fact_takes_over_the_cells_so_the_old_unknown_is_not_asked():
    added_only = evaluate(load(UNSENT + DO_NOT_KNOW + VISIT))
    assert added_only["next"]["id"] == "weekend"  # why the text says to edit the cells too
    moved = UNSENT.replace('when = { weekend = "free" }', 'when = { visit = "off" }')
    moved = moved.replace('when = { weekend = "busy" }', 'when = { visit = "on" }')
    result = evaluate(load(moved + DO_NOT_KNOW + VISIT))
    assert result["next"]["id"] == "visit"
    assert by_id(result)["weekend"]["verdict"] == "zero"
