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


def test_a_pair_answered_better_or_the_same_is_written_as_better_and_same():
    # the example's own order puts hire_in above diy_done, so the pair asked is one it does not rank
    before = read()
    pair = by_id(before)["pair:hire_in:diy_done"]
    assert pair is None
    both = read(
        """
[[step]]
id = "q4"
how = "yesno"
question = "Is 'painted by me' acceptable to you?"
reply = "yes"

[[step]]
id = "q5"
how = "choose"
question = "Which is better?"
reply = "They are equally good to me"

[[order]]
acceptable = ["diy_done", "hire_in"]
by = "q4"

[[order]]
same = ["hire_in", "diy_done"]
by = "q5"
"""
    )
    assert "pair:hire_in:diy_done" not in by_id(both)
