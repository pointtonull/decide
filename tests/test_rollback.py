"""The roll-back helper (`rollback/`, ADR 0030, ADR 0032): a SilverDecisions tree file in, the rolled-back tree as JSON.

It runs the real bundle in Node, so these tests need a `node` that starts and the bundle built (`cd rollback && npm ci
--ignore-scripts && npm run build`). Without them the file is skipped, and the reason (`pytest -rs`) says which is
missing: the rest of the suite does not need Node. Every tree here is written for the test: none is a SilverDecisions
file (that project is LGPL-3.0, this one MIT)."""

import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path

import pytest

NODE = shutil.which("node")
BUNDLE = Path(__file__).parent.parent / "rollback" / "dist" / "rollback.cjs"


def why_not():
    """Why the helper cannot run here, or None."""
    if NODE is None:
        return "node is not on PATH"
    started = subprocess.run([NODE, "--version"], capture_output=True, text=True)
    if started.returncode != 0:
        return f"node does not start (exit {started.returncode}): {started.stderr.strip()[:300]}"
    if not BUNDLE.exists():
        return "the bundle is not built: cd rollback && npm ci --ignore-scripts && npm run build"
    return None


NOT_RUNNABLE = why_not()
pytestmark = pytest.mark.skipif(NOT_RUNNABLE is not None, reason=NOT_RUNNABLE or "")


def terminal():
    return {"type": "terminal", "name": "", "childEdges": []}


def edge(name, payoff, child, probability=None):
    out = {"name": name, "payoff": payoff, "childNode": child}
    if probability is not None:
        out["probability"] = probability
    return out


def decision(name, *edges):
    return {"type": "decision", "name": name, "childEdges": list(edges)}


def chance(name, *edges):
    return {"type": "chance", "name": name, "childEdges": list(edges)}


def file_of(*trees, code="", **top):
    """A file as the app 0.7.0 and later writes it: the trees under `data`. Inputs only, as the skill will write it:
    no location, id, computed or expressionScope anywhere (ADR 0030, Evidence)."""
    return {"SilverDecisions": "1.2.1", **top, "data": {"code": code, "trees": list(trees)}}


def gamble(p="p", sure="50"):
    """A sure `sure`, or 200 at `p` and -20 at the rest."""
    return decision(
        "pick",
        edge("safe", [sure, "0"], terminal()),
        edge(
            "gamble",
            ["0", "0"],
            chance(
                "coin",
                edge("win", ["200", "0"], terminal(), p),
                edge("lose", ["-20", "0"], terminal(), "#"),
            ),
        ),
    )


def run(args=(), stdin=None):
    return subprocess.run([NODE or "node", str(BUNDLE), *args], input=stdin, capture_output=True, text=True, timeout=60)


def roll(tree_file, tmp_path, name="tree.json"):
    """Writes the file, rolls it back and returns the completed process."""
    path = tmp_path / name
    path.write_text(json.dumps(tree_file))
    return run([str(path)])


def result(tree_file, tmp_path):
    done = roll(tree_file, tmp_path)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def chosen(root):
    return [e["name"] for e in root["childEdges"] if e["optimal"]]


def test_a_gamble_at_0_4_beats_a_sure_50(tmp_path):
    # ADR 0030's check: 0.4 * 200 + 0.6 * -20 = 68
    out = result(file_of(gamble(), code="p = 0.4"), tmp_path)
    root = out["trees"][0]
    assert out["rule"] == "expected-value-maximization"
    assert root["value"] == "68"
    assert chosen(root) == ["gamble"]
    win, lose = root["childEdges"][1]["childNode"]["childEdges"]
    assert (win["probability"], lose["probability"]) == ("2/5", "3/5")  # "#" takes what is left
    assert (win["childNode"]["aggregatedPayoff"], win["childNode"]["probabilityToEnter"]) == ("200", "2/5")
    assert (lose["childNode"]["aggregatedPayoff"], lose["childNode"]["probabilityToEnter"]) == ("-20", "3/5")


def test_the_best_choice_flips_between_0_3_and_0_4(tmp_path):
    # ADR 0030: the loop a value-of-information step runs, one file per value of p
    picks = {}
    for p in ("0.1", "0.3", "0.4", "0.5"):
        root = result(file_of(gamble(), code=f"p = {p}"), tmp_path)["trees"][0]
        picks[p] = (chosen(root), root["value"])
    assert picks == {
        "0.1": (["safe"], "50"),  # 0.1 * 200 + 0.9 * -20 = 2
        "0.3": (["safe"], "50"),  # 46
        "0.4": (["gamble"], "68"),
        "0.5": (["gamble"], "90"),
    }


def test_a_branch_not_taken_is_not_optimal_below_it(tmp_path):
    root = result(file_of(gamble(sure="1000"), code="p = 0.4"), tmp_path)["trees"][0]
    safe, gamble_edge = root["childEdges"]
    assert (safe["optimal"], gamble_edge["optimal"]) == (True, False)
    assert gamble_edge["value"] == "68"  # still worth what it is worth
    assert all(not e["optimal"] for e in gamble_edge["childNode"]["childEdges"])
    assert all(e["childNode"]["probabilityToEnter"] == "0" for e in gamble_edge["childNode"]["childEdges"])


def test_a_negative_fraction_reads_back_with_python_fractions(tmp_path):
    # 1/3 * 2 + 2/3 * -5 = -8/3: the sign sits on the numerator, never a mixed number
    tree = decision(
        "only",
        edge(
            "bet",
            ["0", "0"],
            chance("coin", edge("win", ["2", "0"], terminal(), "1/3"), edge("lose", ["-5", "0"], terminal(), "#")),
        ),
    )
    out = result(file_of(tree), tmp_path)["trees"][0]
    assert out["value"] == "-8/3"
    assert Fraction(out["value"]) == Fraction(-8, 3)
    assert Fraction(out["childEdges"][0]["childNode"]["childEdges"][1]["probability"]) == Fraction(2, 3)


def test_payoffs_may_be_a_scalar_string_a_bare_number_or_an_expression(tmp_path):
    tree = decision(
        "pick",
        edge("string", "10", terminal()),
        edge("number", 20, terminal()),
        edge("expression", "a*2+1", terminal()),
    )
    root = result(file_of(tree, code="a = 15"), tmp_path)["trees"][0]
    assert [e["payoff"] for e in root["childEdges"]] == ["10", "20", "31"]
    assert (root["value"], chosen(root)) == ("31", ["expression"])


def test_a_hash_probability_shares_what_the_others_leave(tmp_path):
    tree = decision(
        "only",
        edge(
            "bet",
            "0",
            chance(
                "die",
                edge("one", "1", terminal(), "1/2"),
                edge("two", "2", terminal(), "#"),
                edge("three", "3", terminal(), "#"),
            ),
        ),
    )
    chance_edges = result(file_of(tree), tmp_path)["trees"][0]["childEdges"][0]["childNode"]["childEdges"]
    assert [e["probability"] for e in chance_edges] == ["1/2", "1/4", "1/4"]


def test_a_tie_marks_every_tied_edge(tmp_path):
    tree = decision("pick", edge("a", "7", terminal()), edge("b", "7", terminal()), edge("c", "1", terminal()))
    root = result(file_of(tree), tmp_path)["trees"][0]
    assert chosen(root) == ["a", "b"]


def test_a_file_may_hold_several_trees(tmp_path):
    out = result(file_of(gamble(), decision("other", edge("x", "3", terminal())), code="p = 0.4"), tmp_path)
    assert [t["value"] for t in out["trees"]] == ["68", "3"]


def test_the_file_rule_is_honoured(tmp_path):
    out = result(file_of(gamble(), code="p = 0.4", rule="expected-value-minimization"), tmp_path)
    assert out["rule"] == "expected-value-minimization"
    assert (chosen(out["trees"][0]), out["trees"][0]["value"]) == (["safe"], "50")  # the smaller of 50 and 68


def test_trees_at_the_top_level_load_as_before_0_7_0(tmp_path):
    old = {"SilverDecisions": "0.6.0", "code": "p = 0.4", "trees": [gamble()]}
    assert result(old, tmp_path)["trees"][0]["value"] == "68"


@pytest.mark.parametrize("bad", ["max-min", "min-max", "min-min", "max-max"])
def test_a_two_criteria_rule_is_refused(tmp_path, bad):
    done = roll(file_of(gamble(), code="p = 0.4", rule=bad), tmp_path)
    assert (done.returncode, done.stdout) == (2, "")
    assert "two criteria" in done.stderr


def test_an_unknown_rule_is_refused_not_ignored(tmp_path):
    done = roll(file_of(gamble(), code="p = 0.4", rule="best-vibes"), tmp_path)
    assert (done.returncode, done.stdout) == (2, "")
    assert "unknown rule" in done.stderr and "best-vibes" in done.stderr


def test_probabilities_that_do_not_sum_to_1_say_where(tmp_path):
    tree = decision(
        "pick",
        edge("bet", "0", chance("coin", edge("a", "1", terminal(), "0.5"), edge("b", "1", terminal(), "0.2"))),
    )
    done = roll(file_of(tree), tmp_path)
    assert (done.returncode, done.stdout) == (2, "")
    assert "trees[0].childEdges[0].childNode: probabilityDoNotSumUpTo1" in done.stderr


def test_a_chance_node_with_a_bad_probability_says_which_edge(tmp_path):
    tree = decision(
        "pick",
        edge("bet", "0", chance("coin", edge("a", "1", terminal(), "1.5"), edge("b", "1", terminal(), "#"))),
    )
    done = roll(file_of(tree), tmp_path)
    assert done.returncode == 2
    assert "trees[0].childEdges[0].childNode: invalidProbability" in done.stderr


def test_a_payoff_that_is_not_a_number_is_refused(tmp_path):
    done = roll(file_of(decision("pick", edge("a", "lots", terminal()), edge("b", "1", terminal()))), tmp_path)
    assert (done.returncode, done.stdout) == (2, "")
    assert "trees[0]: invalidPayoff" in done.stderr


def test_a_decision_node_with_no_edges_is_an_incomplete_path(tmp_path):
    done = roll(file_of(decision("empty")), tmp_path)
    assert done.returncode == 2
    assert "trees[0]: incompletePath" in done.stderr


def test_code_that_does_not_parse_is_refused(tmp_path):
    done = roll(file_of(gamble(), code="p = "), tmp_path)
    assert (done.returncode, done.stdout) == (2, "")
    assert "code:" in done.stderr


@pytest.mark.parametrize(
    "text",
    ["", "not json", "[]", "null", "{}", '{"data": {"trees": []}}', '{"data": {"trees": [{"type": "magic"}]}}'],
)
def test_input_that_is_not_a_tree_file_is_refused(text):
    done = run(["-"], stdin=text)
    assert (done.returncode, done.stdout) == (2, "")
    assert done.stderr.startswith("rollback: ")


def test_a_missing_file_is_refused(tmp_path):
    done = run([str(tmp_path / "nope.json")])
    assert (done.returncode, done.stdout) == (2, "")
    assert "cannot read" in done.stderr


def test_stdin_is_the_default():
    done = run(stdin=json.dumps(file_of(gamble(), code="p = 0.4")))
    assert done.returncode == 0
    assert json.loads(done.stdout)["trees"][0]["value"] == "68"


def test_output_writes_the_file_whole_and_prints_nothing(tmp_path):
    target = tmp_path / "out.json"
    done = run(["-", "--output", str(target)], stdin=json.dumps(file_of(gamble(), code="p = 0.4")))
    assert (done.returncode, done.stdout) == (0, "")
    assert json.loads(target.read_text())["trees"][0]["value"] == "68"
    assert [p.name for p in tmp_path.iterdir()] == ["out.json"]  # no temp file left


def test_an_invalid_tree_leaves_no_output_file(tmp_path):
    target = tmp_path / "out.json"
    done = run(["-", "--output", str(target)], stdin=json.dumps(file_of(decision("empty"))))
    assert done.returncode == 2
    assert not target.exists()


def test_an_unwritable_output_is_exit_3(tmp_path):
    done = run(
        ["-", "--output", str(tmp_path / "no" / "such" / "out.json")], stdin=json.dumps(file_of(gamble(), code="p = 1"))
    )
    assert (done.returncode, done.stdout) == (3, "")
    assert "cannot write" in done.stderr


def test_help_and_bad_arguments():
    assert run(["--help"]).returncode == 0
    assert "usage:" in run(["--help"]).stdout
    bad = run(["--nope"])
    assert (bad.returncode, bad.stdout) == (2, "")
    assert run(["a.json", "b.json"]).returncode == 2
