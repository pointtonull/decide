"""The tree file in SKILL.md (ADR 0007 decisions 15 to 17): its example loads, and each step the text tells the skill to
write (an errand sent and answered, a placement, a pair, a "depends") gives the reading the text says it gives."""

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
