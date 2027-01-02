"""The Python call of the roll-back helper (`decide.rollback`, ADR 0033).

Two halves. The first runs a fake `node` (a shell script) and needs no Node, so it always runs: it is where "node is
missing", "node does not start", "the bundle is not built" and every exit code are told apart. The second runs the real
bundle and is skipped, with the reason, when `check()` says the helper cannot run here; the helper's own behaviour is
`test_rollback.py`'s."""

import json
import stat
from fractions import Fraction

import pytest

from decide import rollback
from decide.rollback import (
    BUILD,
    BundleNotBuilt,
    InvalidTree,
    NodeBroken,
    NodeMissing,
    RollbackFailed,
    Unavailable,
    check,
    roll_back,
)

GOOD_RESULT = json.dumps(
    {"rule": "expected-value-maximization", "trees": [{"type": "terminal", "name": "", "value": "0"}]}
)


def fake_node(tmp_path, body, name="node"):
    """An executable `node` whose behaviour is `body` (shell). `--version` is answered by `version_ok` in the body."""
    path = tmp_path / name
    path.write_text("#!/bin/sh\n" + body + "\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


@pytest.fixture
def bundle(tmp_path):
    """A stand-in for dist/rollback.cjs: the fake node never reads it."""
    path = tmp_path / "rollback.cjs"
    path.write_text("")
    return path


# A node that starts (answers --version) and then does what `helper` says.
def working_node(tmp_path, helper):
    return fake_node(tmp_path, f'if [ "$1" = "--version" ]; then echo v26.0.0; exit 0; fi\n{helper}')


# -- told apart before anything runs -------------------------------------------------------------------------------------


def test_node_missing(tmp_path, bundle):
    with pytest.raises(NodeMissing) as caught:
        roll_back({}, node=str(tmp_path / "no-such-node"), bundle=bundle)
    assert "not on PATH" in str(caught.value)
    assert BUILD in str(caught.value)  # what to run, once Node is installed


def test_bundle_not_built(tmp_path):
    node = working_node(tmp_path, "exit 9")
    with pytest.raises(BundleNotBuilt) as caught:
        roll_back({}, node=node, bundle=tmp_path / "dist" / "rollback.cjs")
    assert "not built" in str(caught.value)
    assert "npm ci --ignore-scripts && npm run build" in str(caught.value)
    assert str(rollback.ROLLBACK_DIR) in str(caught.value)  # an absolute path: it works from any folder


def test_node_is_looked_for_before_the_bundle(tmp_path):
    with pytest.raises(NodeMissing):
        roll_back({}, node=str(tmp_path / "no-such-node"), bundle=tmp_path / "no-such-bundle")


def test_the_unavailable_three_share_a_base_and_the_base_is_a_rollback_error():
    for error in (NodeMissing, NodeBroken, BundleNotBuilt):
        assert issubclass(error, Unavailable)
    assert issubclass(Unavailable, rollback.RollbackError) and issubclass(InvalidTree, rollback.RollbackError)
    assert issubclass(RollbackFailed, rollback.RollbackError) and not issubclass(RollbackFailed, Unavailable)


# -- told apart by how the helper ended ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("body", "how"),
    [
        ('echo "dyld: Library not loaded: libsimdjson.40.dylib" >&2; exit 134', "exit 134"),
        ('echo "dyld: Library not loaded: libsimdjson.40.dylib" >&2; kill -KILL $$', "signal 9"),
    ],
)
def test_node_that_does_not_start_is_told_apart_from_a_crash(tmp_path, bundle, body, how):
    with pytest.raises(NodeBroken) as caught:
        roll_back({}, node=fake_node(tmp_path, body), bundle=bundle)
    assert how in str(caught.value)
    assert "libsimdjson" in str(caught.value)  # node's own words reach the person
    assert "node --version" in str(caught.value)


def test_node_that_cannot_be_executed_is_a_node_that_does_not_start(tmp_path, bundle):
    path = tmp_path / "node"  # found on PATH (it is executable), but its interpreter is not there: exec fails
    path.write_text("#!/no/such/interpreter\n")
    path.chmod(0o755)
    with pytest.raises(NodeBroken, match="OSError|FileNotFoundError"):
        roll_back({}, node=str(path), bundle=bundle)


def test_a_crash_of_the_helper_with_a_working_node_is_a_failure_not_a_missing_piece(tmp_path, bundle):
    node = working_node(tmp_path, "echo \"Error: Cannot find module 'mathjs'\" >&2; exit 1")
    with pytest.raises(RollbackFailed) as caught:
        roll_back({}, node=node, bundle=bundle)
    assert not isinstance(caught.value, Unavailable)
    assert "exit 1" in str(caught.value) and "Cannot find module" in str(caught.value)


def test_exit_3_is_a_failure(tmp_path, bundle):
    node = working_node(tmp_path, 'echo "rollback: cannot write x" >&2; exit 3')
    with pytest.raises(RollbackFailed, match="could not write its result.*cannot write x"):  # the helper's own code
        roll_back({}, node=node, bundle=bundle)


def test_exit_2_is_an_invalid_tree_with_the_helpers_lines_as_reasons(tmp_path, bundle):
    body = 'echo "rollback: trees[0]: incompletePath" >&2; echo "trees[0].childEdges[1].childNode: invalidProbability {}" >&2; exit 2'
    with pytest.raises(InvalidTree) as caught:
        roll_back({}, node=working_node(tmp_path, body), bundle=bundle)
    assert caught.value.reasons == [
        "trees[0]: incompletePath",
        "trees[0].childEdges[1].childNode: invalidProbability {}",
    ]
    assert "incompletePath" in str(caught.value)


def test_exit_2_with_no_words_still_says_so(tmp_path, bundle):
    with pytest.raises(InvalidTree) as caught:
        roll_back({}, node=working_node(tmp_path, "exit 2"), bundle=bundle)
    assert len(caught.value.reasons) == 1


@pytest.mark.parametrize(
    "out",
    [
        "",
        "not json",
        "[]",
        "{}",
        '{"rule": "r", "trees": [{"type": "terminal"}]}',
        '{"rule": "r", "trees": [{"type": "t", "name": "", "value": "1/0"}]}',
    ],
)
def test_a_result_of_the_wrong_shape_is_a_failure(tmp_path, bundle, out):
    node = working_node(tmp_path, f"printf '%s' '{out}'")
    with pytest.raises(RollbackFailed, match="not the shape"):
        roll_back({}, node=node, bundle=bundle)


def test_a_hang_is_a_failure_with_its_own_words(tmp_path, bundle):
    node = working_node(tmp_path, "exec sleep 30")
    with pytest.raises(RollbackFailed, match="did not finish in 0.3 s"):
        roll_back({}, node=node, bundle=bundle, timeout=0.3)


def test_the_tree_goes_on_stdin_and_a_path_goes_as_an_absolute_argument(tmp_path, bundle, monkeypatch):
    seen = tmp_path / "seen"
    node = working_node(tmp_path, f"echo \"$2\" > {seen}; cat >> {seen}; printf '%s' '{GOOD_RESULT}'")
    roll_back({"data": {"trees": []}}, node=node, bundle=bundle)
    assert seen.read_text().splitlines() == ["-", '{"data": {"trees": []}}']

    monkeypatch.chdir(tmp_path)  # a relative name that starts with "-" must not be read as an option
    roll_back("-tree.json", node=node, bundle=bundle)
    assert seen.read_text().splitlines()[0] == str((tmp_path / "-tree.json").resolve())


def test_a_good_result_is_read_into_fractions(tmp_path, bundle):
    out = {
        "rule": "expected-value-maximization",
        "trees": [
            {
                "type": "chance",
                "name": "coin",
                "value": "-8/3",
                "childEdges": [
                    {
                        "name": "heads",
                        "payoff": "2",
                        "probability": "1/3",
                        "value": "2",
                        "optimal": True,
                        "childNode": {
                            "type": "terminal",
                            "name": "",
                            "value": "0",
                            "aggregatedPayoff": "2",
                            "probabilityToEnter": "1/3",
                        },
                    },
                    {
                        "name": "tails",
                        "payoff": None,
                        "value": "-5",
                        "optimal": False,
                        "childNode": {"type": "terminal", "name": "", "value": "0"},
                    },
                ],
            }
        ],
    }
    node = working_node(tmp_path, f"printf '%s' '{json.dumps(out)}'")
    root = roll_back({}, node=node, bundle=bundle).trees[0]
    heads, tails = root.edges
    assert root.value == Fraction(-8, 3)
    assert (heads.probability, heads.payoff, heads.optimal) == (Fraction(1, 3), Fraction(2), True)
    assert (heads.node.aggregated_payoff, heads.node.probability_to_enter) == (Fraction(2), Fraction(1, 3))
    assert (tails.probability, tails.payoff, tails.optimal, tails.node.aggregated_payoff) == (None, None, False, None)


def test_check_starts_node_and_says_the_same_things(tmp_path, bundle):
    check(node=working_node(tmp_path, "exit 0"), bundle=bundle)
    with pytest.raises(NodeMissing):
        check(node=str(tmp_path / "no-such-node"), bundle=bundle)
    with pytest.raises(BundleNotBuilt):
        check(node=working_node(tmp_path, "exit 0"), bundle=tmp_path / "no-such-bundle")
    with pytest.raises(NodeBroken):
        check(node=fake_node(tmp_path, "exit 134", name="broken-node"), bundle=bundle)


# -- the real bundle -----------------------------------------------------------------------------------------------------


def runnable():
    try:
        check()
    except Unavailable as error:
        return " ".join(str(error).split())
    return None


NOT_RUNNABLE = runnable()
real = pytest.mark.skipif(NOT_RUNNABLE is not None, reason=NOT_RUNNABLE or "")


def terminal():
    return {"type": "terminal", "name": "", "childEdges": []}


def edge(name, payoff, child, probability=None):
    out = {"name": name, "payoff": payoff, "childNode": child}
    if probability is not None:
        out["probability"] = probability
    return out


def tree_file(tree, code="", **top):
    return {"SilverDecisions": "1.2.1", **top, "data": {"code": code, "trees": [tree]}}


def gamble(p="p", sure="50"):
    """A sure `sure`, or 200 at `p` and -20 at the rest (ADR 0030's tree)."""
    coin = {
        "type": "chance",
        "name": "coin",
        "childEdges": [edge("win", ["200", "0"], terminal(), p), edge("lose", ["-20", "0"], terminal(), "#")],
    }
    return {
        "type": "decision",
        "name": "pick",
        "childEdges": [edge("safe", [sure, "0"], terminal()), edge("gamble", ["0", "0"], coin)],
    }


@real
def test_adr_0030s_tree_comes_back_in_exact_fractions():
    result = roll_back(tree_file(gamble(), code="p = 0.4"))
    root = result.trees[0]
    assert result.rule == "expected-value-maximization"
    assert (root.type, root.value) == ("decision", Fraction(68))
    assert [(e.name, e.optimal) for e in root.edges] == [("safe", False), ("gamble", True)]
    win, lose = root.edges[1].node.edges
    assert (win.probability, lose.probability) == (Fraction(2, 5), Fraction(3, 5))
    assert (win.node.aggregated_payoff, win.node.probability_to_enter) == (Fraction(200), Fraction(2, 5))
    assert all(isinstance(x, Fraction) for x in (root.value, win.payoff, win.value, lose.node.aggregated_payoff))


@real
def test_a_path_gives_the_same_result_as_the_dict(tmp_path):
    file = tree_file(gamble(), code="p = 0.4")
    path = tmp_path / "tree.json"
    path.write_text(json.dumps(file))
    assert roll_back(path) == roll_back(file)
    assert roll_back(str(path)) == roll_back(file)


@real
def test_a_relative_path_that_starts_with_a_dash_is_a_path(tmp_path, monkeypatch):
    (tmp_path / "-tree.json").write_text(json.dumps(tree_file(gamble(), code="p = 0.4")))
    monkeypatch.chdir(tmp_path)
    assert roll_back("-tree.json").trees[0].value == Fraction(68)


@real
def test_the_best_choice_flips_with_the_number_as_the_file_says():
    picks = {}
    for p in ("0.3", "0.4"):
        root = roll_back(tree_file(gamble(), code=f"p = {p}")).trees[0]
        picks[p] = [e.name for e in root.edges if e.optimal]
    assert picks == {"0.3": ["safe"], "0.4": ["gamble"]}


@real
def test_names_in_any_script_survive():
    tree = {
        "type": "decision",
        "name": "¿Elegir?",
        "childEdges": [edge("café ☕", "1", terminal()), edge("選ぶ", "2", terminal())],
    }
    root = roll_back(tree_file(tree)).trees[0]
    assert (root.name, [e.name for e in root.edges]) == ("¿Elegir?", ["café ☕", "選ぶ"])


@real
def test_an_empty_payoff_is_none_not_an_error():
    tree = {"type": "decision", "name": "d", "childEdges": [edge("a", [], terminal())]}
    root = roll_back(tree_file(tree)).trees[0]
    assert (root.edges[0].payoff, root.value) == (None, Fraction(0))


@real
def test_an_invalid_tree_says_where():
    coin = {
        "type": "chance",
        "name": "coin",
        "childEdges": [edge("a", "1", terminal(), "0.5"), edge("b", "1", terminal(), "0.2")],
    }
    tree = {"type": "decision", "name": "pick", "childEdges": [edge("bet", "0", coin)]}
    with pytest.raises(InvalidTree) as caught:
        roll_back(tree_file(tree))
    assert caught.value.reasons == ["trees[0].childEdges[0].childNode: probabilityDoNotSumUpTo1"]  # no "rollback: "


@real
def test_a_tree_the_helper_refuses_for_its_rule_is_an_invalid_tree():
    with pytest.raises(InvalidTree, match="two criteria"):
        roll_back(tree_file(gamble(), code="p = 0.4", rule="max-min"))


@real
def test_a_missing_file_is_an_invalid_tree(tmp_path):
    with pytest.raises(InvalidTree, match="cannot read"):
        roll_back(tmp_path / "nope.json")


@real
def test_check_passes_here():
    assert check() is None
