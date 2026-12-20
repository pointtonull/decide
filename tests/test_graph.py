"""decide-graph: the outline and the outcomes view of ADR 0015, drawn from a tree file (ADR 0023), and the command."""

import io
import re
import subprocess
import sys
from itertools import product
from pathlib import Path

import pytest
from test_tree import make

from decide.common import EXIT_INPUT
from decide.graph import LIMIT, draw_file, parse_args, run, verdict_line
from decide.treefile import load

PAINTERS = Path(__file__).parent / "data" / "painters.toml"
SKILL = Path(__file__).parent.parent / "skills" / "decide-together" / "SKILL.md"
LOOKUP_FACT = '\n[[fact]]\nunknown = "landlord"\nanswer = "yes"\nby = "q3"\n'  # q3 is the lease look-up


def painters(lines):
    return "".join(PAINTERS.read_text().splitlines(keepends=True)[:lines])


def outline(text):
    return draw_file(load(text), "outline", None)


def outcomes(text, only=None):
    return draw_file(load(text), "outcomes", only)


def lines(text):
    return text.splitlines()


HEADER = "Repaint the room: do it myself or hire a painter?\noptions: do it myself, hire a painter\n"

# ---- the outline: ADR 0015 decision 3's two examples, made-up painters ----


def test_the_outline_after_one_answer_is_adr_0015s_first_example():
    """The file cut after the weekend fact (q4), before the errand: the example of ADR 0015, plus the one line, at the
    place the ranking puts them, for the order questions of ADR 0020 (ADR 0023 decision 4)."""
    assert outline(painters(110)) == (
        HEADER
        + """
answered
  ■ is the weekend free to paint? → free  (you)

open, in the order they would be asked
  ● is the painter's quote within budget?  worth asking
      ├─ within → best: hire a painter
      └─ over → best: do it myself
  4 questions about the order of the outcomes
  ○ does the landlord allow a new colour?  not worth asking
      ├─ yes → not settled: do it myself, hire a painter
      └─ no → tied: do it myself, hire a painter"""
    )


def test_the_outline_at_the_stop_says_no_side_and_leaves_the_ruled_out_option_out_of_the_lines():
    assert outline(painters(127)) == (
        HEADER
        + """ruled out: do it myself (hire a painter is never worse and sometimes better)

answered
  ■ is the weekend free to paint? → free  (you)
  ■ is the painter's quote within budget? → within  (you)

stop: no answer left would change the pick

open, none worth asking
  ○ does the landlord allow a new colour?  not worth asking
      ├─ yes → best: hire a painter
      └─ no → best: hire a painter"""
    )


def test_the_outline_with_nothing_answered_has_the_mixed_marks_and_no_answered_section():
    text = outline(painters(98))
    assert "answered" not in text
    assert lines(text)[3:] == [
        "open, in the order they would be asked",
        "  ◐ is the painter's quote within budget?  the order does not say",
        "      ├─ within → best: hire a painter",
        "      └─ over → not settled: do it myself, hire a painter",
        "  ◐ is the weekend free to paint?  the order does not say",
        "      ├─ free → not settled: do it myself, hire a painter",
        "      └─ busy → best: hire a painter",
        "  4 questions about the order of the outcomes",
        "  ○ does the landlord allow a new colour?  not worth asking",
        "      ├─ yes → not settled: do it myself, hire a painter",
        "      └─ no → tied: do it myself, hire a painter",
    ]


def test_an_errand_that_is_out_is_said_on_its_line_and_the_order_questions_come_where_the_ranking_puts_them():
    """At 115 lines the quote is an errand out, so the question next is one of the order questions (ADR 0022
    Consequences): it must show in the drawing, above the unknown that is not worth asking."""
    drawn = lines(outline(painters(115)))
    assert "  ● is the painter's quote within budget?  worth asking  (errand out)" in drawn
    quote = drawn.index("  ● is the painter's quote within budget?  worth asking  (errand out)")
    order = drawn.index("  4 questions about the order of the outcomes")
    landlord = drawn.index("  ○ does the landlord allow a new colour?  not worth asking")
    assert quote < order < landlord


def test_a_run_of_order_questions_between_unknowns_is_one_line_where_the_run_falls():
    drawn = lines(outline(painters(98)))
    assert drawn.count("  4 questions about the order of the outcomes") == 1
    assert drawn.index("  ◐ is the weekend free to paint?  the order does not say") < drawn.index(
        "  4 questions about the order of the outcomes"
    )


def test_every_mark_is_followed_by_its_words():
    for snapshot in (98, 110, 115, 127):
        for line in lines(outline(painters(snapshot))):
            stripped = line.strip()
            if stripped.startswith(("●", "◐", "○")):
                assert any(words in line for words in ("worth asking", "the order does not say", "not worth asking"))


def test_options_keep_the_order_the_person_gave_even_when_the_second_is_better():
    text = outline(painters(110))
    assert lines(text)[1] == "options: do it myself, hire a painter"
    assert "not settled: do it myself, hire a painter" in text  # never re-sorted by who is best


def test_a_look_up_is_named_by_its_source_and_answers_come_in_the_order_they_were_said():
    text = outline(painters(127) + LOOKUP_FACT)
    assert lines(text)[4:7] == [
        "answered",
        "  ■ does the landlord allow a new colour? → yes  (lease.pdf, clause 7)",
        "  ■ is the weekend free to paint? → free  (you)",
    ]
    assert "open," not in text  # every unknown is answered, so nothing is left open
    assert "stop: no answer left would change the pick" in text


def test_an_answer_ruled_out_without_settling_the_unknown_is_drawn_as_a_not():
    unknown = {"u": {"answers": ("x", "y", "z")}}
    cells = [("a", {"u": "x"}, "o1"), ("a", {"u": "y"}, "o2"), ("a", {"u": "z"}, "o2")]
    cells += [("b", {"u": "x"}, "o2"), ("b", {"u": "y"}, "o1"), ("b", {"u": "z"}, "o2")]
    text = make("ab", unknown, ["o1", "o2"], cells, orders=[("better", ["o1", "o2"])])
    text += '\n[[fact]]\nunknown = "u"\nnot = "z"\nby = "q2"\n'
    drawn = outline(text)
    assert "  ■ is u? → not z  (you)" in drawn
    assert "      ├─ x → best: option a" in drawn and "      └─ y → best: option b" in drawn


def test_three_options_none_of_them_best_are_not_settled_together():
    cells = [("a", {"w": "y"}, "o1"), ("a", {"w": "n"}, "o4"), ("b", {"w": "y"}, "o4"), ("b", {"w": "n"}, "o1")]
    cells += [("c", {"w": "y"}, "o2"), ("c", {"w": "n"}, "o3")]
    text = make(
        "abc", {"u": {}, "w": {}}, ["o1", "o2", "o3", "o4"], cells, orders=[("better", ["o1", "o2", "o3", "o4"])]
    )
    drawn = outline(text)
    assert (
        "      ├─ y → not settled: option a, option b, option c" in drawn
    )  # under the answers of u, which change nothing
    assert "  ○ is u?  not worth asking" in drawn and "  ● is w?  worth asking" in drawn


def test_a_dropped_option_is_named_with_the_step_that_dropped_it_and_is_not_in_the_options():
    cells = [("a", {"u": "y"}, "o1"), ("a", {"u": "n"}, "o2"), ("b", {"u": "y"}, "o2"), ("b", {"u": "n"}, "o1")]
    text = make("abc", {"u": {}}, ["o1", "o2"], cells, orders=[("better", ["o1", "o2"])], dropped=("c",))
    assert lines(outline(text))[1:3] == ["options: option a, option b", "dropped: option c (q3)"]


def test_the_outcomes_header_names_a_dropped_option_too_and_draws_no_tree_for_it():
    cells = [("a", {"u": "y"}, "o1"), ("a", {"u": "n"}, "o2"), ("b", {"u": "y"}, "o2"), ("b", {"u": "n"}, "o1")]
    text = make("abc", {"u": {}}, ["o1", "o2"], cells, orders=[("better", ["o1", "o2"])], dropped=("c",))
    drawn = lines(outcomes(text))
    assert drawn[1:3] == ["options: option a, option b", "dropped: option c (q3)"]
    assert "option c" not in drawn[3:]


def test_an_unknown_the_facts_only_narrow_is_answered_and_still_open():
    cells = [("a", {"u": "x"}, "o1"), ("a", {"u": "y"}, "o2"), ("a", {"u": "z"}, "o2")]
    cells += [("b", {"u": "x"}, "o2"), ("b", {"u": "y"}, "o1"), ("b", {"u": "z"}, "o2")]
    text = make("ab", {"u": {"answers": ("x", "y", "z")}}, ["o1", "o2"], cells, orders=[("better", ["o1", "o2"])])
    drawn = lines(outline(text + '\n[[fact]]\nunknown = "u"\nnot = "z"\nby = "q2"\n'))
    assert "  ■ is u? → not z  (you)" in drawn  # answered: something was said about it
    assert "  ● is u?  worth asking" in drawn  # and open: two answers are left
    assert "      ├─ x → best: option a" in drawn  # the answer ruled out is not drawn under it
    assert not any(line.startswith("      └─ z") for line in drawn)


def test_a_gap_and_a_contradiction_are_each_a_check_line():
    cells = [("a", {"u": "y"}, "o1"), ("a", {"u": "n"}, "o2"), ("b", {"u": "y"}, "o1")]
    text = make("ab", {"u": {}}, ["o1", "o2"], cells, orders=[("better", ["o1", "o2"]), ("better", ["o2", "o1"])])
    drawn = lines(outline(text))
    assert "check: gaps: 1 (cases where an option has no outcome, so it cannot win there)" in drawn
    assert "check: statements disagree: 'o1', 'o2'" in drawn
    assert not any(line.startswith("check:") for line in lines(outline(painters(110))))


@pytest.mark.parametrize(
    ("orders", "outcomes_named", "check"),
    [
        ([("better", ["o1", "o2"]), ("better", ["o2", "o3"]), ("better", ["o3", "o1"])], "o1, o2, o3", "cycle"),
        ([("acceptable", ["o1"]), ("not_acceptable", ["o1"])], "o1", "placed both ways"),
    ],
)
def test_what_the_person_said_that_cannot_all_hold_is_a_check_line_in_their_words(orders, outcomes_named, check):
    cells = [("a", {}, "o1"), ("b", {}, "o2")]
    drawn = lines(outline(make("ab", {}, ["o1", "o2", "o3"], cells, orders=orders)))
    assert f"check: {check}: {', '.join(repr(name) for name in outcomes_named.split(', '))}" in drawn


def test_when_only_order_questions_are_open_they_are_one_line_under_open():
    cells = [("a", {}, "o1"), ("b", {}, "o2")]
    nothing_said = lines(outline(make("ab", {}, ["o1", "o2"], cells)))
    assert nothing_said[-2:] == [
        "open, in the order they would be asked",
        "  3 questions about the order of the outcomes",  # two placements, one pair
    ]
    said_both_ways = [("acceptable", ["o1", "o2"]), ("better", ["o1", "o2"]), ("better", ["o2", "o1"])]
    one_pair = lines(outline(make("ab", {}, ["o1", "o2"], cells, orders=said_both_ways)))
    assert one_pair[-4:] == [
        "open, in the order they would be asked",
        "  1 question about the order of the outcomes",
        "",
        "check: statements disagree: 'o1', 'o2'",
    ]


@pytest.mark.parametrize(
    ("standing", "best", "ruled_out", "said"),
    [
        (["a"], ["a"], set(), "best: option a"),
        (["a", "b"], ["a", "b"], set(), "tied: option a, option b"),
        (["a", "b"], [], set(), "not settled: option a, option b"),
        (["a", "b"], ["a", "b"], {"a"}, "best: option b"),  # a ruled out: left out of the line, so no tie is drawn
        (["a"], [], {"a"}, "no option stands"),
        ([], [], set(), "no option stands"),
    ],
)
def test_verdict_line_words(standing, best, ruled_out, said):
    names = {"a": "option a", "b": "option b"}
    assert verdict_line(names, ruled_out, standing, best) == said


def test_a_label_with_markup_is_drawn_as_written():
    text = painters(127).replace("is the weekend free to paint?", "is the weekend [e] free?")
    assert "[e] free?" in outline(text) and "[e] free?" in outcomes(text)


# ---- the outcomes view ----


def test_the_outcomes_at_the_start_have_the_options_at_the_root_and_the_outcome_in_words_at_each_leaf():
    assert outcomes(painters(98)) == (
        HEADER
        + """
the outcomes
do it myself
└─ does the landlord allow a new colour?
   ├─ yes  note: the lease asks for written consent (q3)
   │  └─ is the weekend free to paint?
   │     ├─ free → painted by me
   │     └─ busy → old colour stays
   └─ no → old colour stays
hire a painter
└─ does the landlord allow a new colour?
   ├─ yes  note: the lease asks for written consent (q3)
   │  └─ is the painter's quote within budget?
   │     ├─ within → painted by the painter within budget
   │     └─ over → painted by the painter over budget
   └─ no → old colour stays"""
    )


def test_an_answered_unknown_has_the_one_branch_given_marked_with_who_said_it():
    text = outcomes(painters(127) + LOOKUP_FACT)
    assert "   └─ yes  (lease.pdf, clause 7)  note: the lease asks for written consent (q3)" in lines(text)
    assert "         └─ free  (you) → painted by me" in lines(text)  # one answer left, so one branch
    assert "busy" not in text and "over" not in text  # the answers the facts ruled out are not drawn
    assert "verdict" not in text and not any(mark in text for mark in "●◐○")  # it shows no verdict


def test_an_unknown_that_does_not_change_an_option_is_not_split_under_it():
    cells = [("a", {"u": "y"}, "o1"), ("a", {"u": "n"}, "o1"), ("b", {"u": "y"}, "o2"), ("b", {"u": "n"}, "o3")]
    drawn = lines(outcomes(make("ab", {"u": {}}, ["o1", "o2", "o3"], cells)))
    assert "option a → o1" in drawn  # both answers lead to o1: no split
    assert "option b" in drawn and "   ├─ y → o2" in drawn


def test_a_state_no_cell_matches_is_a_gap_leaf_in_words():
    drawn = outcomes(make("ab", {"u": {}}, ["o1", "o2"], [("a", {"u": "y"}, "o1"), ("b", {}, "o2")]))
    assert "   └─ n → no outcome yet (a gap)" in lines(drawn)


def test_the_split_goes_on_the_unknown_most_cells_mention():
    cells = [("a", {"u": "y", "w": "y"}, "o1"), ("a", {"u": "y", "w": "n"}, "o2"), ("a", {"w": "n"}, "o2")]
    cells += [("a", {"u": "n", "w": "y"}, "o3"), ("b", {}, "o1")]
    drawn = lines(outcomes(make("ab", {"u": {}, "w": {}}, ["o1", "o2", "o3"], cells)))
    assert drawn[drawn.index("option a") + 1] == "└─ is w?"  # w is in four cells, u in three


def big(count=4):
    """One option whose outcome depends on `count` unknowns in every combination, so its tree has 2**count leaves."""
    unknowns = {f"u{n}": {} for n in range(count)}
    cells = [
        ("a", dict(zip(unknowns, combo, strict=True)), "o1" if combo.count("y") % 2 else "o2")
        for combo in product("yn", repeat=count)
    ]
    return make("ab", unknowns, ["o1", "o2", "o3"], [*cells, ("b", {}, "o3")])


def test_a_tree_past_the_limit_is_not_drawn_and_names_the_parts_to_draw_instead():
    drawn = lines(outcomes(big()))
    assert len(drawn) < LIMIT  # nothing of the tree itself
    assert any("too long to draw at once" in line for line in drawn)
    assert "  --only a: option a (46 lines)" in drawn and "  --only b: option b (1 line)" in drawn
    assert any(line.startswith("  --only u0: is u0? (") for line in drawn)


def test_a_part_of_a_long_tree_is_drawn_and_says_which():
    under_option = lines(outcomes(big(), "a"))
    assert "the outcomes, cut to the part under: option a" in under_option
    assert (
        under_option[4] == "option a" and "option b" not in under_option[3:]
    )  # the root, and nothing of the other option
    under_unknown = lines(outcomes(big(), "u0"))
    assert "the outcomes, cut to the part under: is u0?" in under_unknown
    assert under_unknown[4:7] == ["is u0?", "├─ y", "│  ├─ option a"]
    assert "   └─ option b → o3" in under_unknown  # under the last answer, each option's outcome


def test_a_short_tree_is_drawn_whole_without_asking_for_a_part():
    assert "too long" not in outcomes(painters(98)) and len(lines(outcomes(painters(98)))) <= LIMIT + 4


def test_only_names_an_option_or_an_unknown_and_nothing_else():
    with pytest.raises(Exception, match="--only 'nope' is no option or unknown: diy, hire, landlord, quote, weekend"):
        outcomes(painters(98), "nope")


# ---- what SKILL.md says about it (ADR 0007 decision 24) ----


def test_every_command_the_skill_names_parses():
    named = re.findall(r"`decide-graph\s([^`]*)`", SKILL.read_text())
    assert any("--only" in arguments for arguments in named)
    for arguments in named:
        parse_args(arguments.split())  # argparse exits on a flag it does not have, or --only without the outcomes view


def test_the_notice_the_skill_looks_for_is_the_one_a_long_tree_prints():
    assert 'says "too long to draw at once"' in " ".join(SKILL.read_text().split())
    assert "too long to draw at once" in outcomes(big())


# ---- the command ----


def test_run_draws_the_outline_by_default_and_exits_0(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(painters(110))
    assert run([str(path)]) == 0
    assert capsys.readouterr().out == outline(painters(110)) + "\n"


def test_run_draws_the_outcomes_with_view_and_a_part_with_only(tmp_path, capsys):
    path = tmp_path / "tree.toml"
    path.write_text(painters(98))
    assert run([str(path), "--view", "outcomes"]) == 0
    assert capsys.readouterr().out == outcomes(painters(98)) + "\n"
    assert run([str(path), "--view", "outcomes", "--only", "hire"]) == 0
    assert "cut to the part under: hire a painter" in capsys.readouterr().out


def test_run_reads_the_tree_from_stdin(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(painters(110)))
    assert run([]) == 0
    assert capsys.readouterr().out.startswith("Repaint the room")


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
    captured = capsys.readouterr()
    assert captured.err.startswith("decide-graph: ") and "[[unknown]] 'quote'" in captured.err and captured.out == ""


def test_run_refuses_a_missing_file_and_an_only_that_names_nothing(tmp_path, capsys):
    assert run([str(tmp_path / "none.toml")]) == EXIT_INPUT
    assert "cannot read" in capsys.readouterr().err
    path = tmp_path / "tree.toml"
    path.write_text(painters(98))
    assert run([str(path), "--view", "outcomes", "--only", "nope"]) == EXIT_INPUT
    assert "is no option or unknown" in capsys.readouterr().err


def test_only_goes_with_the_outcomes_view(tmp_path, capsys):
    with pytest.raises(SystemExit) as stopped:
        run([str(tmp_path / "tree.toml"), "--only", "hire"])
    assert stopped.value.code == 2 and "--only goes with --view outcomes" in capsys.readouterr().err


def test_run_refuses_a_table_too_big_to_enumerate_in_the_outline_but_not_in_the_outcomes(tmp_path, capsys):
    path = tmp_path / "big.toml"
    path.write_text(make("ab", {f"u{n}": {} for n in range(13)}, [], []))
    assert run([str(path)]) == EXIT_INPUT
    assert "states" in capsys.readouterr().err
    assert run([str(path), "--view", "outcomes"]) == 0  # it reads only the cells


def test_the_module_runs_as_a_command(tmp_path):
    path = tmp_path / "tree.toml"
    path.write_text(painters(115))
    done = subprocess.run([sys.executable, "-m", "decide.graph", str(path)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and done.stderr == ""
    assert "(errand out)" in done.stdout
    bad = subprocess.run(
        [sys.executable, "-m", "decide.graph", str(tmp_path / "x")], capture_output=True, text=True, timeout=60
    )
    assert bad.returncode == EXIT_INPUT and bad.stdout == ""
