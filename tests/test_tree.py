"""decide-tree: the stop test, the verdicts, the next question by ADR 0014's key with the order questions of ADR 0020 and
the cost of ADR 0021, and the command (ADR 0003: file or stdin in, JSON out, exit codes)."""

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from decide.common import EXIT_INPUT, EXIT_OUTPUT, Unusable
from decide.tree import MAX_STATES, Order, evaluate, run
from decide.treefile import load, load_file

PAINTERS = Path(__file__).parent / "data" / "painters.toml"

STEPS = """
decision = "d"

[[step]]
id = "q1"
how = "request"
reply = "the request"

[[step]]
id = "q2"
how = "chat"
reply = "the person said"

[[step]]
id = "q3"
how = "chat"
reply = "the person said later"
"""


def quoted(items):
    return "[" + ", ".join(f'"{item}"' for item in items) + "]"


def make(options, unknowns, outcomes, cells, orders=(), facts=(), steps="", dropped=()):
    """A tree file. `unknowns` maps an id to its fields (`answers`, `cost`, `tied_to`); a cell is
    `(option, {unknown: answer}, outcome)`; an order is `(kind, ids)` or `(kind, ids, step)` (step q2 by default)."""
    lines = [STEPS]
    for option in options:
        lines.append(f'[[option]]\nid = "{option}"\nname = "option {option}"')
        if option in dropped:
            lines.append('dropped = "q3"')
    for ident, fields in unknowns.items():
        answers = fields.get("answers", ("y", "n"))
        lines.append(f'[[unknown]]\nid = "{ident}"\nquestion = "is {ident}?"\nanswers = {quoted(answers)}')
        if "cost" in fields:
            lines.append(f'cost = "{fields["cost"]}"')
        if "tied_to" in fields:
            lines.append(f'tied_to = "{fields["tied_to"]}"')
    for outcome in outcomes:
        lines.append(f'[[outcome]]\nid = "{outcome}"\nwords = "{outcome}"')
    for option, when, outcome in cells:
        inline = ", ".join(f'{key} = "{value}"' for key, value in when.items())
        lines.append(f'[[cell]]\noption = "{option}"\noutcome = "{outcome}"')
        if when:
            lines.append(f"when = {{ {inline} }}")
    for kind, ids, *by in orders:
        lines.append(f'[[order]]\n{kind} = {quoted(ids)}\nby = "{by[0] if by else "q2"}"')
    for unknown, answer in facts:
        lines.append(f'[[fact]]\nunknown = "{unknown}"\nanswer = "{answer}"\nby = "q2"')
    return "\n".join(lines) + "\n" + steps


def go(text):
    return evaluate(load(text))


def candidates(result):
    return {candidate["id"]: candidate for candidate in result["candidates"]}


def asked(result, kind=None):
    """The ids of the candidates that are still to ask, in rank order (kind: only those of that kind)."""
    ranked = sorted((c for c in result["candidates"] if c["rank"]), key=lambda c: c["rank"])
    return [c["id"] for c in ranked if kind is None or c["kind"] == kind]


def painters(lines):
    return "".join(PAINTERS.read_text().splitlines(keepends=True)[:lines])


# ---- the painters file of ADR 0019, at three points of its story ----


def test_painters_after_the_look_up_the_two_open_unknowns_tie_and_the_file_order_decides():
    result = go(painters(98))
    assert result["stop"] is False and result["best"] == []
    assert result["standing"] == ["diy", "hire"] and result["classes"] == 2
    cards = candidates(result)
    assert cards["landlord"]["verdict"] == "zero" and cards["landlord"]["rank"] is None
    for unknown in ("quote", "weekend"):
        assert cards[unknown]["verdict"] == "undetermined"
        assert cards[unknown]["key"] == {"worst": 2, "mean": 1.5}
    assert asked(result, "unknown") == ["quote", "weekend"]
    assert result["next"]["id"] == "quote" and result["next"]["passed_over"] == []


def test_painters_with_the_weekend_free_the_quote_is_positive_and_its_errand_is_out():
    result = go(painters(115))
    assert result["settled"] == {"weekend": "free"}
    quote = candidates(result)["quote"]
    assert quote["verdict"] == "positive" and quote["key"] == {"worst": 1, "mean": 1.0}
    assert quote["errand_out"] is True and quote["rank"] == 1
    assert result["waiting"] == ["quote"]
    assert result["next"]["id"] != "quote"  # the interview goes on while the errand is out (ADR 0021 decision 3)
    assert candidates(result)["landlord"]["verdict"] == "zero"


def test_painters_whole_file_passes_the_stop_test_on_the_painter():
    result = go(painters(1000))
    assert result["stop"] is True and result["best"] == ["hire"] and result["standing"] == ["hire"]
    assert result["ruled_out"] == [{"option": "diy", "by": "hire", "name": "do it myself"}]
    assert result["settled"] == {"weekend": "free", "quote": "within"}
    assert result["next"] is None and result["waiting"] == []
    assert asked(result) == []
    assert result["gaps"]["count"] == 0 and result["contradictions"] == []


def test_the_painters_prefixes_load_from_the_real_file_too():
    assert evaluate(load_file(PAINTERS))["stop"] is True


# ---- the stop test and the verdicts (ADR 0014 decisions 2 and 3) ----

GOOD_OK_BAD = [("better", ["good", "ok", "bad"])]


def test_one_option_best_in_every_state_stops_the_interview():
    text = make("ab", {"u": {}}, ["good", "bad"], [("a", {}, "good"), ("b", {}, "bad")], [("better", ["good", "bad"])])
    result = go(text)
    assert result["stop"] is True and result["best"] == ["a"] and result["next"] is None
    assert result["ruled_out"][0]["option"] == "b"
    assert candidates(result)["u"]["verdict"] == "zero"


def test_options_with_the_same_outcome_in_every_state_are_one_class_and_both_best():
    text = make("ab", {"u": {}}, ["good"], [("a", {}, "good"), ("b", {}, "good")])
    result = go(text)
    assert result["stop"] is True and result["best"] == ["a", "b"] and result["classes"] == 1


def test_an_unknown_whose_answers_are_each_settled_by_a_different_option_is_positive_not_zero():
    """ADR 0014's pitfall: one option wins under `y` and another under `n`, so asking it matters."""
    cells = [("a", {"u": "y"}, "good"), ("a", {"u": "n"}, "bad"), ("b", {}, "ok")]
    result = go(make("ab", {"u": {}}, ["good", "ok", "bad"], cells, GOOD_OK_BAD))
    card = candidates(result)["u"]
    assert result["stop"] is False
    assert card["verdict"] == "positive" and card["key"] == {"worst": 1, "mean": 1.0}
    assert [answer["best"] for answer in card["answers"]] == [["a"], ["b"]]
    assert result["next"]["id"] == "u"


def test_an_unknown_that_changes_nothing_is_zero_and_not_asked():
    cells = [("a", {}, "p"), ("b", {}, "q")]
    result = go(make("ab", {"u": {}}, ["p", "q"], cells))
    assert candidates(result)["u"]["verdict"] == "zero"
    assert "u" not in asked(result)
    assert result["next"]["kind"] == "pair"  # the one comparison that is missing


def test_tied_to_keeps_an_unknown_that_changes_nothing_in_the_list():
    cells = [("a", {"v": "y"}, "good"), ("a", {"v": "n"}, "bad"), ("b", {}, "ok")]
    tied = make("ab", {"u": {"tied_to": "v"}, "v": {}}, ["good", "ok", "bad"], cells, GOOD_OK_BAD)
    assert candidates(go(tied))["u"]["verdict"] == "undetermined"
    untied = make("ab", {"u": {}, "v": {}}, ["good", "ok", "bad"], cells, GOOD_OK_BAD)
    assert candidates(go(untied))["u"]["verdict"] == "zero"


def test_a_three_answer_unknown_with_different_winners_is_positive():
    # a is best in u=y and in u=n, b in u=m: no option stands under every answer.
    cells = [("a", {"u": "y"}, "good"), ("a", {"u": "n"}, "good"), ("a", {"u": "m"}, "bad"), ("b", {}, "ok")]
    unknowns = {"u": {"answers": ("y", "n", "m")}}
    result = go(make("ab", unknowns, ["good", "ok", "bad"], cells, GOOD_OK_BAD))
    card = candidates(result)["u"]
    assert [answer["best"] for answer in card["answers"]] == [["a"], ["a"], ["b"]]
    assert card["verdict"] == "positive"


def test_an_unknown_is_zero_when_all_but_one_answer_settle_the_choice_and_what_stands_in_the_last_is_best_in_them():
    # In u=y and u=n the options tie, so both are best; only u=m leaves them incomparable (it depends on v), and the two
    # that stand there are the two that are best in the others, so asking u cannot tell them apart.
    cells = [
        ("a", {"u": "y"}, "good"),
        ("a", {"u": "n"}, "good"),
        ("a", {"u": "m", "v": "p"}, "good"),
        ("a", {"u": "m", "v": "q"}, "ok"),
        ("b", {"u": "y"}, "good"),
        ("b", {"u": "n"}, "good"),
        ("b", {"u": "m", "v": "p"}, "ok"),
        ("b", {"u": "m", "v": "q"}, "good"),
    ]
    unknowns = {"u": {"answers": ("y", "n", "m")}, "v": {"answers": ("p", "q")}}
    result = go(make("ab", unknowns, ["good", "ok"], cells, [("better", ["good", "ok"])]))
    card = candidates(result)["u"]
    assert [answer["best"] for answer in card["answers"]] == [["a", "b"], ["a", "b"], []]
    assert [answer["standing"] for answer in card["answers"]] == [["a", "b"]] * 3
    assert card["verdict"] == "zero" and card["rank"] is None
    assert candidates(result)["v"]["verdict"] == "positive"


def test_no_option_standing_under_every_answer_is_positive_and_one_that_does_is_undetermined():
    # Both options stand under both answers of u, and neither is best: the order does not say.
    cells = [("a", {"u": "y"}, "p"), ("a", {"u": "n"}, "q"), ("b", {}, "r")]
    result = go(make("ab", {"u": {}}, ["p", "q", "r"], cells, [("better", ["p", "q"])]))
    assert candidates(result)["u"]["verdict"] == "undetermined"


def test_the_trial_decision_at_the_start_has_the_key_of_adr_0017():
    """ADR 0017 decision 3, the row 'start': X and Y undetermined 2 / 2.0, Z undetermined 3 / 3.0."""
    result = go(trial())
    cards = candidates(result)
    assert {name: cards[name]["verdict"] for name in "xyz"} == dict.fromkeys("xyz", "undetermined")
    assert [cards[name]["key"] for name in "xyz"] == [{"worst": 2, "mean": 2.0}] * 2 + [{"worst": 3, "mean": 3.0}]
    assert result["stop"] is False and result["classes"] == 3


# ---- the next question: cost on ties, classes first (ADR 0021) ----


def trial(costs=None):
    """ADR 0017's table at the start, abstractly: A replaces (rests on z), B waits (x), C asks suppliers (y)."""
    costs = costs or {}
    unknowns = {name: ({"cost": costs[name]} if name in costs else {}) for name in "xyz"}
    cells = [
        ("a", {"z": "y"}, "swapped_ok"),
        ("a", {"z": "n"}, "swapped_high"),
        ("b", {"x": "y"}, "kept_ok"),
        ("b", {"x": "n"}, "kept_high"),
        ("c", {"y": "y"}, "kept_ok"),
        ("c", {"y": "n"}, "kept_high"),
    ]
    orders = [("better", ["kept_ok", "kept_high"]), ("better", ["swapped_ok", "swapped_high"])]
    return make("abc", unknowns, ["kept_ok", "kept_high", "swapped_ok", "swapped_high"], cells, orders)


def test_without_costs_the_unknowns_ask_in_key_order_then_file_order():
    assert asked(go(trial()), "unknown") == ["x", "y", "z"]


def test_the_dearest_rung_goes_last_on_a_tie_and_classes_still_beat_cost():
    result = go(trial({"x": "lookup", "y": "errand", "z": "choice"}))
    assert asked(result, "unknown") == ["x", "y", "z"]  # y is an errand, yet it leaves 2 classes against z's 3
    result = go(trial({"x": "errand", "y": "lookup", "z": "choice"}))
    assert asked(result, "unknown") == ["y", "x", "z"]  # x and y tie on the key, so the cheaper rung goes first


def test_the_cheaper_question_passed_over_is_named():
    result = go(trial({"x": "errand", "y": "errand", "z": "lookup"}))
    assert result["next"]["id"] == "x" and result["next"]["cost"] == "errand"
    assert "z" in result["next"]["passed_over"]
    assert go(trial({"x": "lookup"}))["next"]["passed_over"] == []


def test_a_wrong_cost_only_changes_ties_never_a_verdict():
    plain, costed = go(trial()), go(trial({"x": "errand", "y": "lookup", "z": "ranking"}))
    key = lambda result: {name: (c["verdict"], c["key"]) for name, c in candidates(result).items()}  # noqa: E731
    assert key(plain) == key(costed)


def symmetric(costs):
    """Three unknowns that matter alike: `a` is good only when all three are y."""
    cells = [
        ("a", {"u1": "n"}, "bad"),
        ("a", {"u1": "y", "u2": "n"}, "bad"),
        ("a", {"u1": "y", "u2": "y", "u3": "n"}, "bad"),
        ("a", {"u1": "y", "u2": "y", "u3": "y"}, "good"),
        ("b", {}, "ok"),
    ]
    unknowns = {name: ({"cost": cost} if cost else {}) for name, cost in costs.items()}
    return go(make("ab", unknowns, ["good", "ok", "bad"], cells, GOOD_OK_BAD))


def test_symmetric_unknowns_ask_in_file_order_when_nothing_breaks_the_tie():
    result = symmetric({"u1": None, "u2": None, "u3": None})
    assert asked(result, "unknown") == ["u1", "u2", "u3"]
    assert {c["key"]["worst"] for c in candidates(result).values() if c["kind"] == "unknown"} == {2}


def test_a_tie_with_an_unknown_that_has_no_cost_is_not_broken_by_cost():
    # ADR 0021 decision 5: absent means no tie-break, so one unset unknown keeps the whole tie in file order.
    result = symmetric({"u1": None, "u2": "yesno", "u3": "lookup"})
    assert asked(result, "unknown") == ["u1", "u2", "u3"]
    assert [candidates(result)[u]["cost"] for u in ("u1", "u2", "u3")] == [None, "yesno", "lookup"]
    assert result["next"]["id"] == "u1" and result["next"]["cost"] is None and result["next"]["passed_over"] == []


def test_a_tie_where_every_unknown_has_a_cost_goes_by_rung():
    result = symmetric({"u1": "choice", "u2": "yesno", "u3": "lookup"})
    assert asked(result, "unknown") == ["u3", "u2", "u1"]
    assert result["next"]["id"] == "u3" and result["next"]["passed_over"] == []
    assert symmetric({"u1": "lookup", "u2": "yesno", "u3": "choice"})["next"]["id"] == "u1"


def test_an_errand_is_flagged_and_goes_last_among_equals():
    result = symmetric({"u1": "errand", "u2": "choice", "u3": "ranking"})
    assert asked(result, "unknown") == ["u2", "u3", "u1"]
    assert [candidates(result)[u]["errand"] for u in ("u1", "u2", "u3")] == [True, False, False]


# ---- an errand that is out (ADR 0021 decision 3, ADR 0019 decision 7) ----

LATER_ORDER = [
    ("better", ["good", "ok", "bad"], "q3"),
    ("acceptable", ["good", "ok"], "q2"),
    ("not_acceptable", ["bad"], "q2"),
]
OPEN_ERRAND = '\n[[step]]\nid = "q4"\nhow = "chat"\nquestion = "could you fetch it?"\nfor = ["u"]\n'
CELLS = [("a", {"u": "y"}, "good"), ("a", {"u": "n"}, "bad"), ("b", {}, "ok")]


def test_with_every_order_question_answered_the_only_open_unknown_is_next():
    result = go(make("ab", {"u": {}}, ["good", "ok", "bad"], CELLS, LATER_ORDER))
    assert asked(result) == ["u"] and result["next"]["id"] == "u"


def test_an_errand_out_is_waited_for_when_nothing_else_is_live():
    result = go(make("ab", {"u": {}}, ["good", "ok", "bad"], CELLS, LATER_ORDER, steps=OPEN_ERRAND))
    assert result["stop"] is False and result["next"] is None
    assert result["waiting"] == ["u"] and candidates(result)["u"]["errand_out"] is True


def test_an_errand_that_has_come_back_is_no_longer_out():
    answered = OPEN_ERRAND + '\n[[step]]\nid = "q5"\nhow = "chat"\nreply = "here it is"\nfor = ["u"]\n'
    result = go(make("ab", {"u": {}}, ["good", "ok", "bad"], CELLS, LATER_ORDER, steps=answered))
    assert candidates(result)["u"]["errand_out"] is False and result["next"]["id"] == "u"


def test_the_stop_test_passing_without_the_errand_says_it_is_not_needed():
    text = make("ab", {"u": {}}, ["good", "ok", "bad"], CELLS, LATER_ORDER, steps=OPEN_ERRAND, facts=[("u", "y")])
    result = go(text)
    assert result["stop"] is True and result["best"] == ["a"] and result["waiting"] == []


# ---- the order questions as candidates (ADR 0020) ----


def test_a_missing_comparison_between_standing_options_is_a_pair_that_ranks_first():
    result = go(make("ab", {}, ["good", "ok"], [("a", {}, "good"), ("b", {}, "ok")]))
    pair = candidates(result)["pair:good:ok"]
    assert result["stop"] is False and result["next"]["id"] == "pair:good:ok"
    assert [answer["answer"] for answer in pair["answers"]] == ["better", "worse", "same"]
    assert [answer["best"] for answer in pair["answers"]] == [["a"], ["b"], ["a", "b"]]
    assert pair["verdict"] == "positive" and pair["key"] == {"worst": 1, "mean": 1.0}
    assert pair["answers"][0]["says"] == "'good' is better than 'ok'"
    assert pair["outcomes"] == ["good", "ok"]
    placements = [c for c in result["candidates"] if c["kind"] == "placement"]
    assert {c["id"] for c in placements} == {"placement:good", "placement:ok"}
    assert all(c["rank"] > pair["rank"] for c in placements)


def test_a_placement_answers_yes_or_no_and_a_hypothetical_one_is_dated_after_every_step():
    result = go(make("ab", {}, ["good", "ok"], [("a", {}, "good"), ("b", {}, "ok")], [("acceptable", ["good"])]))
    ids = set(candidates(result))
    assert "placement:good" not in ids and "placement:ok" in ids  # good is placed already
    placement = candidates(result)["placement:ok"]
    assert [answer["answer"] for answer in placement["answers"]] == ["yes", "no"]
    assert placement["outcome"] == "ok"
    # ok acceptable puts it in good's tier: tied, so both options are best; ok not acceptable puts a ahead.
    assert [answer["best"] for answer in placement["answers"]] == [["a", "b"], ["a"]]


def test_no_order_question_is_asked_for_an_outcome_no_standing_option_reaches():
    cells = [("a", {}, "p"), ("b", {}, "q")]
    result = go(make("ab", {}, ["p", "q", "r"], cells))
    assert not [name for name in candidates(result) if name.endswith(":r") or ":r:" in name]


def test_a_pair_in_one_tier_is_tied_until_a_later_statement_ranks_it():
    cells = [("a", {}, "good"), ("b", {}, "ok")]
    tied = go(make("ab", {}, ["good", "ok"], cells, [("acceptable", ["good", "ok"])]))
    assert tied["stop"] is True and tied["best"] == ["a", "b"] and tied["classes"] == 1
    ranked = go(
        make("ab", {}, ["good", "ok"], cells, [("acceptable", ["good", "ok"]), ("better", ["good", "ok"], "q3")])
    )
    assert ranked["stop"] is True and ranked["best"] == ["a"]
    said_before = go(
        make("ab", {}, ["good", "ok"], cells, [("better", ["good", "ok"], "q2"), ("acceptable", ["good", "ok"], "q3")])
    )
    assert said_before["best"] == ["a", "b"]  # the tier is newer: a `better` said before it is not read (decision 6)


def test_an_inert_order_question_ranks_after_the_unknowns_and_an_unknown_goes_first_on_a_tie():
    result = go(trial())
    unknowns = asked(result, "unknown")
    others = asked(result, "placement") + asked(result, "pair")
    ranks = {c["id"]: c["rank"] for c in result["candidates"] if c["rank"]}
    assert max(ranks[u] for u in unknowns[:2]) < min(ranks[o] for o in others)
    z = candidates(result)["z"]
    tied = [c for c in result["candidates"] if c["kind"] != "unknown" and c["key"] == z["key"]]
    assert tied and all(c["rank"] > z["rank"] for c in tied)  # equal key, equal cost: the unknown first


def test_a_cheaper_order_question_goes_before_a_dearer_unknown_on_the_same_key():
    result = go(trial({"z": "choice"}))
    z = candidates(result)["z"]
    placements = [c for c in result["candidates"] if c["kind"] == "placement" and c["key"] == z["key"]]
    assert placements and all(c["rank"] < z["rank"] for c in placements)


# ---- what the person said that cannot all hold (ADR 0019 decision 6: loaded, never refused) ----


def kinds(result):
    return {found["kind"]: found["outcomes"] for found in result["contradictions"]}


CELLS_PQR = [("a", {}, "p"), ("b", {}, "q")]


def test_two_statements_that_disagree_on_a_pair_are_reported_and_the_pair_is_incomparable():
    orders = [("better", ["p", "q"]), ("better", ["q", "p"])]
    result = go(make("ab", {}, ["p", "q"], CELLS_PQR, orders))
    assert kinds(result) == {"statements disagree": ["p", "q"]}
    assert result["stop"] is False and result["standing"] == ["a", "b"]


def test_a_cycle_in_the_order_is_reported_and_does_not_stop_the_reading():
    cells = [("a", {}, "p"), ("b", {}, "q"), ("c", {}, "r")]
    orders = [("better", ["p", "q"]), ("better", ["q", "r"]), ("better", ["r", "p"])]
    result = go(make("abc", {}, ["p", "q", "r"], cells, orders))
    assert set(kinds(result)["cycle"]) == {"p", "q", "r"} and result["stop"] is False


def test_an_outcome_placed_both_ways_at_one_step_is_reported_and_has_no_placement():
    orders = [("acceptable", ["p"]), ("not_acceptable", ["p"])]
    result = go(make("ab", {}, ["p", "q"], CELLS_PQR, orders))
    assert kinds(result) == {"placed both ways": ["p"]}
    assert "placement:p" in candidates(result)  # asked again


def test_an_outcome_placed_both_ways_at_different_steps_takes_the_newer_placement():
    orders = [("acceptable", ["p", "q"], "q2"), ("not_acceptable", ["p"], "q3")]
    result = go(make("ab", {}, ["p", "q"], CELLS_PQR, orders))
    assert result["contradictions"] == [] and result["stop"] is True and result["best"] == ["b"]  # q acceptable, p not


def test_an_asked_again_placement_has_answers_that_differ_and_the_newer_one_settles_it():
    orders = [("acceptable", ["p"]), ("not_acceptable", ["p"]), ("acceptable", ["q"])]
    result = go(make("ab", {}, ["p", "q"], CELLS_PQR, orders))
    again = candidates(result)["placement:p"]
    assert [answer["best"] for answer in again["answers"]] == [["a", "b"], ["b"]]
    settled = go(make("ab", {}, ["p", "q"], CELLS_PQR, [*orders, ("not_acceptable", ["p"], "q3")]))
    assert settled["contradictions"] == [] and settled["best"] == ["b"]


def test_a_pair_the_person_contradicted_is_asked_again_and_the_newer_answer_settles_it():
    orders = [("better", ["p", "q"]), ("better", ["q", "p"])]
    result = go(make("ab", {}, ["p", "q"], CELLS_PQR, orders))
    again = candidates(result)["pair:p:q"]
    assert [answer["best"] for answer in again["answers"]] == [["a"], ["b"], ["a", "b"]]
    assert result["next"]["id"] == "pair:p:q"
    settled = go(make("ab", {}, ["p", "q"], CELLS_PQR, [*orders, ("better", ["q", "p"], "q3")]))
    assert settled["contradictions"] == [] and settled["stop"] is True and settled["best"] == ["b"]


def test_the_pairs_on_a_cycle_are_asked_again_and_a_newer_statement_breaks_it():
    cells = [("a", {}, "p"), ("b", {}, "q"), ("c", {}, "r")]
    orders = [("better", ["p", "q"]), ("better", ["q", "r"]), ("better", ["r", "p"])]
    result = go(make("abc", {}, ["p", "q", "r"], cells, orders))
    assert {"pair:p:q", "pair:p:r", "pair:q:r"} <= set(candidates(result))
    settled = go(make("abc", {}, ["p", "q", "r"], cells, [*orders, ("better", ["p", "q", "r"], "q3")]))
    assert settled["contradictions"] == [] and settled["best"] == ["a"]


def test_a_clean_order_reports_nothing():
    assert go(make("ab", {}, ["p", "q"], CELLS_PQR, [("better", ["p", "q"])]))["contradictions"] == []


# ---- the person's order, read as ADR 0019 decision 6 reads it ----


def test_a_better_list_ranks_every_later_outcome_below_every_earlier_one():
    order = Order([("better", ("x", "y", "z"), 2)])
    assert order.rel("x", "z") == ">" and order.rel("z", "x") == "<" and order.rel("y", "z") == ">"


def test_two_statements_are_not_closed_over_each_other():
    order = Order([("better", ("x", "y"), 2), ("better", ("y", "z"), 3)])
    assert order.rel("x", "z") is None and order.rel("z", "x") is None


def test_the_same_outcome_ties_itself_and_a_gap_compares_with_nothing():
    order = Order([])
    assert order.rel("x", "x") == "=" and order.rel(None, "x") is None and order.rel(None, None) is None
    assert not order.at_least(None, "x") and not order.at_least("x", None) and not order.better("x", None)


def test_tiers_go_before_everything_and_a_same_outcome_statement_always_counts():
    order = Order([("acceptable", ("x",), 2), ("not_acceptable", ("y",), 2), ("same", ("x", "y"), 1)])
    assert order.rel("x", "y") == ">"  # the tiers differ: they decide, the older `same` does not
    order = Order([("same", ("x", "y"), 1), ("acceptable", ("x", "y"), 2)])
    assert order.rel("x", "y") == "=" and order.rel("y", "x") == "="
    order = Order([("acceptable", ("x", "y"), 2)])
    assert order.rel("x", "y") == "tier"


def test_a_better_said_before_a_placement_does_not_break_the_tier_but_one_said_at_it_does():
    before = Order([("better", ("x", "y"), 2), ("acceptable", ("x", "y"), 3)])
    assert before.rel("x", "y") == "tier"
    after = Order([("acceptable", ("x", "y"), 2), ("better", ("x", "y"), 2)])
    assert after.rel("x", "y") == ">"
    later_placed = Order([("acceptable", ("x",), 2), ("better", ("x", "y"), 3), ("acceptable", ("y",), 4)])
    assert later_placed.rel("x", "y") == "tier"  # the later placement is newer than the `better`


def test_an_outcome_placed_both_ways_at_one_step_loses_its_placement():
    order = Order([("acceptable", ("x",), 2), ("not_acceptable", ("x",), 2)])
    assert order.misplaced == {"x"} and "x" not in order.tier


def test_the_newest_placement_of_an_outcome_wins():
    order = Order([("acceptable", ("x",), 2), ("not_acceptable", ("x",), 3)])
    assert order.misplaced == set() and order.tier == {"x": "not_acceptable"} and order.placed_at == {"x": 3}


def test_the_newest_statement_about_a_pair_wins_and_only_one_at_the_same_step_conflicts():
    assert Order([("better", ("x", "y"), 2), ("better", ("y", "x"), 3)]).rel("x", "y") == "<"
    assert Order([("better", ("x", "y"), 2), ("same", ("x", "y"), 3)]).rel("x", "y") == "="
    assert Order([("better", ("x", "y"), 2), ("better", ("y", "x"), 2)]).rel("x", "y") == "conflict"


def test_cyclic_names_the_outcomes_on_a_cycle_and_not_the_ones_that_lead_into_it():
    order = Order([("better", ids, 2) for ids in (("p", "q"), ("q", "r"), ("r", "p"), ("s", "p"))])
    assert order.cyclic(["p", "q", "r", "s"]) == {"p", "q", "r"}
    assert Order([("better", ("p", "q", "r"), 2)]).cyclic(["p", "q", "r"]) == set()


# ---- gaps, dropped options and the size of the table ----


def test_a_state_no_cell_matches_is_a_gap_that_compares_with_nothing():
    cells = [("a", {"u": "y"}, "good"), ("b", {}, "ok")]
    result = go(make("ab", {"u": {}}, ["good", "ok"], cells, [("better", ["good", "ok"])]))
    assert result["gaps"] == {"count": 1, "examples": [{"option": "a", "state": {"u": "n"}}]}
    assert result["stop"] is False  # in the gap `a` is at least as good as nothing, and `b` is not worse than it


def test_a_dropped_option_is_out_of_the_table_and_listed():
    cells = [("a", {}, "good"), ("b", {}, "ok"), ("c", {}, "bad")]
    text = make("abc", {}, ["good", "ok", "bad"], cells, GOOD_OK_BAD, dropped=("a",))
    result = go(text)
    assert result["dropped"] == ["a"] and [option["id"] for option in result["options"]] == ["b", "c"]
    assert result["stop"] is True and result["best"] == ["b"]


def test_a_table_too_big_to_enumerate_is_refused_with_a_way_out():
    unknowns = {f"u{n}": {} for n in range(13)}
    with pytest.raises(Unusable) as error:
        go(make("ab", unknowns, [], []))
    assert (
        error.value.code == EXIT_INPUT
        and str(MAX_STATES) in str(error.value)
        and "Settle an unknown" in str(error.value)
    )


def test_a_table_of_the_biggest_size_still_reads():
    unknowns = {f"u{n}": {} for n in range(12)}
    assert go(make("ab", unknowns, [], []))["stop"] is False


def test_evaluate_is_deterministic():
    text = painters(115)
    assert json.dumps(go(text)) == json.dumps(go(text))


# ---- the command ----


def test_run_prints_the_result_as_json_and_exits_0(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(painters(98))
    assert run([str(path)]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed == json.loads(json.dumps(go(painters(98))))
    assert printed["tool"] == "tree" and printed["next"]["id"] == "quote"


def test_run_writes_the_result_to_the_output_file_and_prints_nothing(tmp_path, capsys):
    path, out = tmp_path / "tree.toml", tmp_path / "result.json"
    path.write_text(painters(127))
    assert run([str(path), "--output", str(out)]) == 0
    assert capsys.readouterr().out == "" and json.loads(out.read_text())["best"] == ["hire"]
    assert [p.name for p in tmp_path.iterdir() if p.name.startswith(".")] == []  # no temporary file left


def test_run_reads_the_tree_from_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(painters(98)))
    assert run([]) == 0
    assert json.loads(capsys.readouterr().out)["next"]["id"] == "quote"
    monkeypatch.setattr(sys, "stdin", io.StringIO(painters(98)))
    assert run(["-"]) == 0


def test_run_with_a_terminal_for_stdin_and_no_file_says_so(monkeypatch, capsys):
    class Terminal(io.StringIO):
        def isatty(self):
            return True

    monkeypatch.setattr(sys, "stdin", Terminal())
    assert run([]) == EXIT_INPUT
    assert "no tree file" in capsys.readouterr().err


def test_run_refuses_an_unusable_tree_with_exit_2_and_the_row_named(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(painters(98).replace('answers = ["within", "over"]', 'answers = ["within"]'))
    assert run([str(path)]) == EXIT_INPUT
    err = capsys.readouterr().err
    assert err.startswith("decide-tree: ") and "[[unknown]] 'quote'" in err and capsys.readouterr().out == ""


def test_run_refuses_a_missing_file_and_a_table_too_big(tmp_path, capsys):
    assert run([str(tmp_path / "none.toml")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err
    path = tmp_path / "big.toml"
    path.write_text(make("ab", {f"u{n}": {} for n in range(13)}, [], []))
    assert run([str(path)]) == EXIT_INPUT
    assert "states" in capsys.readouterr().err


def test_run_checks_the_output_folder_before_reading(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(painters(98))
    assert run([str(path), "-o", str(tmp_path / "missing" / "out.json")]) == EXIT_OUTPUT
    assert "not a writable folder" in capsys.readouterr().err


def test_the_module_runs_as_a_command(tmp_path):
    path = tmp_path / "tree.toml"
    path.write_text(painters(115))
    done = subprocess.run([sys.executable, "-m", "decide.tree", str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and done.stderr == ""
    assert json.loads(done.stdout)["waiting"] == ["quote"]
    bad = subprocess.run(
        [sys.executable, "-m", "decide.tree", str(tmp_path / "x")], capture_output=True, text=True, timeout=60
    )
    assert bad.returncode == EXIT_INPUT and bad.stdout == ""


# ---- reading one answer ahead (ADR 0026) ----

# a is good when u is y and bad when n; b is ok: u decides, and the order is said, so u is next and each answer stops
AHEAD_CELLS = [("a", {"u": "y"}, "good"), ("a", {"u": "n"}, "bad"), ("b", {}, "ok")]
AHEAD_ORDER = [("better", ["good", "ok", "bad"])]
# a leads to good and b to bad, whatever happens: the pair (good, bad) is the one comparison the choice needs
PAIR_CELLS = [("a", {}, "good"), ("b", {}, "bad")]

READ = ("stop", "best", "standing", "ruled_out", "contradictions", "waiting")


def ahead_text(**extra):
    return make("ab", {"u": {}}, ["good", "ok", "bad"], AHEAD_CELLS, **extra)


def pair_text(**extra):
    return make("ab", {}, ["good", "bad"], PAIR_CELLS, **extra)


def reading(result):
    """What a branch of `ahead` promises and the real file's result delivers: the stop test, who stands, what is next."""
    nxt = result["next"]
    out = {key: result[key] for key in READ}
    out["next"] = None if nxt is None else (nxt["id"], nxt["passed_over"], candidates(result)[nxt["id"]]["answers"])
    return out


def branch_reading(entry):
    nxt = entry["next"]
    out = {key: entry[key] for key in READ}
    out["next"] = None if nxt is None else (nxt["id"], nxt["passed_over"], nxt["answers"])
    return out


def test_without_ahead_the_result_has_no_ahead_key_and_with_it_nothing_else_changes():
    tree = load(painters(98))
    plain = evaluate(tree)
    assert "ahead" not in plain
    with_ahead = evaluate(tree, ahead="next")
    assert json.dumps({k: v for k, v in with_ahead.items() if k != "ahead"}) == json.dumps(plain)


def test_ahead_of_an_unknown_reads_each_answer_as_the_fact_written():
    result = evaluate(load(ahead_text(orders=AHEAD_ORDER)), ahead="next")
    assert result["next"]["id"] == "u" and result["ahead"]["id"] == "u" and result["ahead"]["kind"] == "unknown"
    assert [entry["answer"] for entry in result["ahead"]["then"]] == ["y", "n"]
    for entry in result["ahead"]["then"]:
        written = go(ahead_text(orders=AHEAD_ORDER, facts=[("u", entry["answer"])]))
        assert branch_reading(entry) == reading(written), entry["answer"]
    stops = {entry["answer"]: (entry["stop"], entry["best"]) for entry in result["ahead"]["then"]}
    assert stops == {"y": (True, ["a"]), "n": (True, ["b"])}


def test_ahead_of_a_placement_reads_yes_as_acceptable_and_no_as_not_acceptable():
    text = pair_text()
    result = evaluate(load(text), ahead="placement:good")
    assert [(e["answer"], e["says"]) for e in result["ahead"]["then"]] == [
        ("yes", "'good' is acceptable"),
        ("no", "'good' is not acceptable"),
    ]
    for entry, kind in zip(result["ahead"]["then"], ("acceptable", "not_acceptable"), strict=True):
        written = go(pair_text(orders=[(kind, ["good"], "q3")]))
        assert branch_reading(entry) == reading(written), kind


def test_ahead_of_a_pair_reads_better_worse_and_same_as_the_statements_written():
    result = evaluate(load(pair_text()), ahead="next")
    assert result["next"]["id"] == "pair:good:bad" and result["ahead"]["kind"] == "pair"
    rows = {
        "better": ("better", ["good", "bad"]),
        "worse": ("better", ["bad", "good"]),
        "same": ("same", ["good", "bad"]),
    }
    assert [e["answer"] for e in result["ahead"]["then"]] == list(rows)
    for entry in result["ahead"]["then"]:
        kind, ids = rows[entry["answer"]]
        written = go(pair_text(orders=[(kind, ids, "q3")]))
        assert branch_reading(entry) == reading(written), entry["answer"]
    stops = {e["answer"]: (e["stop"], e["best"]) for e in result["ahead"]["then"]}
    assert stops == {"better": (True, ["a"]), "worse": (True, ["b"]), "same": (True, ["a", "b"])}


def test_ahead_of_a_question_that_is_not_next_is_allowed_and_an_unknown_id_is_not():
    result = evaluate(load(ahead_text()), ahead="placement:good")
    assert result["next"]["id"] != "placement:good" and result["ahead"]["id"] == "placement:good"
    with pytest.raises(Unusable) as error:
        evaluate(load(ahead_text()), ahead="nothing")
    assert error.value.code == EXIT_INPUT and "nothing" in str(error.value) and "placement:good" in str(error.value)


def test_ahead_of_next_with_no_next_question_is_refused():
    stopped = go(painters(1000))
    assert stopped["next"] is None
    with pytest.raises(Unusable) as error:
        evaluate(load(painters(1000)), ahead="next")
    assert error.value.code == EXIT_INPUT and "no next question" in str(error.value)


def test_a_branch_names_the_question_after_it_with_the_answers_its_why_line_needs():
    result = evaluate(load(painters(98)), ahead="next")
    assert result["next"]["id"] == "quote"
    branches = {e["answer"]: e for e in result["ahead"]["then"]}
    assert branches["within"]["stop"] is True and branches["within"]["next"] is None  # nothing left to ask
    after = branches["over"]
    assert after["next"]["id"] == "weekend" and after["next"]["passed_over"] == []
    assert [a["answer"] for a in after["next"]["answers"]] == ["free", "busy"]
    assert all({"standing", "best", "classes"} <= a.keys() for a in after["next"]["answers"])


def test_reading_ahead_leaves_the_tree_it_was_given_alone():
    tree = load(ahead_text(orders=AHEAD_ORDER))
    facts, orders = list(tree.facts), list(tree.orders)
    first = json.dumps(evaluate(tree, ahead="next"))
    assert tree.facts == facts and tree.orders == orders
    assert json.dumps(evaluate(tree, ahead="next")) == first


def test_run_with_ahead_prints_the_branches_and_refuses_an_unknown_question(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(ahead_text(orders=AHEAD_ORDER))
    assert run([str(path), "--ahead", "next"]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert [e["answer"] for e in printed["ahead"]["then"]] == ["y", "n"]
    assert run([str(path), "--ahead", "nothing"]) == EXIT_INPUT
    captured = capsys.readouterr()
    assert captured.out == "" and captured.err.startswith("decide-tree: --ahead nothing")


def test_reading_ahead_works_on_a_table_of_twelve_unknowns():
    # ADR 0026: the work is one reading per answer (0.3 s for these 4096 states, against 0.14 s without `ahead`)
    tree = load(make("ab", {f"u{n}": {} for n in range(12)}, ["good", "bad"], [("a", {}, "good"), ("b", {}, "bad")]))
    assert evaluate(tree, ahead="next")["ahead"]["then"]
