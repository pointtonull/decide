"""Rolls a SilverDecisions tree file back from Python: runs the Node helper (`rollback/`, ADR 0032) and returns its
result with every number a `Fraction` (ADR 0033).

    from decide.rollback import roll_back
    result = roll_back(tree_file)        # a dict as the skill writes it, or the path of a tree file
    result.trees[0].value                # Fraction(68)

Failures are told apart without reading the helper's words, by what ran and how it ended:

  NodeMissing      `node` is not on PATH                        (checked before running)
  BundleNotBuilt   `rollback/dist/rollback.cjs` does not exist  (checked before running)
  NodeBroken       `node` does not start                        (the helper died with an unexpected code, and
                                                                  `node --version` dies too)
  InvalidTree      exit 2: the tree file is unusable; `.reasons` holds the helper's lines, each with the node's path
  RollbackFailed   anything else: exit 3, a crash with a node that starts, a timeout, a result of the wrong shape

The first three are `Unavailable`: the message says what to run. The bundle is found beside this package, so the tree
needs the editable install of the README (`uv tool install --editable .` from a checkout).
"""

import json
import shutil
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROLLBACK_DIR = Path(__file__).resolve().parents[2] / "rollback"
BUNDLE = ROLLBACK_DIR / "dist" / "rollback.cjs"
BUILD = f"cd {ROLLBACK_DIR} && npm ci --ignore-scripts && npm run build"

# The helper's own exit codes (ADR 0032 decision 4). There is no 1: an uncaught error in Node is a 1 all the same.
EXIT_INPUT = 2
EXIT_OUTPUT = 3

TIMEOUT = 60  # seconds; a roll-back takes 0.4 s cold (ADR 0030)
PROBE_TIMEOUT = 10  # `node --version`
PREFIX = "rollback: "  # the helper starts its first stderr line with this


class RollbackError(Exception):
    """Base of every failure of `roll_back`."""


class Unavailable(RollbackError):
    """The helper cannot run on this machine; the message says what to run."""


class NodeMissing(Unavailable):
    pass


class NodeBroken(Unavailable):
    pass


class BundleNotBuilt(Unavailable):
    pass


class InvalidTree(RollbackError):
    """The helper refused the tree (exit 2). `reasons` are its lines: most say where in the file, e.g.
    `trees[0].childEdges[1].childNode: probabilityDoNotSumUpTo1`."""

    def __init__(self, reasons):
        self.reasons = reasons
        super().__init__("the tree cannot be rolled back:\n" + "\n".join(reasons))


class RollbackFailed(RollbackError):
    """The helper failed in a way that is not the tree's fault and not a missing piece."""


@dataclass(frozen=True)
class Edge:
    name: str
    payoff: Fraction | None  # None when the file leaves the payoff empty
    value: Fraction  # the edge's payoff plus the value of the node it leads to: what a decision node compares
    optimal: bool  # on a path the rule follows; a tie marks every tied edge
    node: "Node"
    probability: Fraction | None = None  # chance edges only


@dataclass(frozen=True)
class Node:
    type: str  # "decision", "chance" or "terminal"
    name: str
    value: Fraction  # the payoff from this node on; a terminal node's is 0
    edges: tuple[Edge, ...] = ()
    aggregated_payoff: Fraction | None = None  # terminal nodes: the payoffs along the path from the root
    probability_to_enter: Fraction | None = None  # terminal nodes: the chance of getting there on the optimal path


@dataclass(frozen=True)
class RollBack:
    rule: str
    trees: tuple[Node, ...]  # one per tree in the file; the root's `value` is the answer


def _one_line(text, limit=300):
    return " ".join(text.split())[:limit]


def _how(returncode):
    return f"killed by signal {-returncode}" if returncode < 0 else f"exit {returncode}"


def locate(node=None, bundle=None):
    """The `node` to run and the bundle to run it on, by two lookups and no process. Raises NodeMissing or
    BundleNotBuilt."""
    bundle = Path(bundle or BUNDLE)
    found = shutil.which(node or "node")
    if found is None:
        raise NodeMissing(
            f"node is not on PATH. The roll-back of a decision tree runs in Node: install Node.js (npm comes with it), "
            f"then build the bundle:\n  {BUILD}"
        )
    if not bundle.exists():
        raise BundleNotBuilt(
            f"the roll-back bundle is not built ({bundle} is missing). It needs node and npm, and is built on each "
            f"machine because SilverDecisions' engine is LGPL-3.0 and is never committed:\n  {BUILD}"
        )
    return found, bundle


def _node_starts(found):
    """None when `node --version` works, else how it failed."""
    try:
        done = subprocess.run(
            [found, "--version"], capture_output=True, encoding="utf-8", errors="replace", timeout=PROBE_TIMEOUT
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"{type(error).__name__}: {error}"
    if done.returncode != 0:
        return f"{_how(done.returncode)}: {_one_line(done.stderr)}"
    return None


def _node_broken(how):
    return NodeBroken(
        f"node does not start ({how}). Repair or reinstall Node.js (with Homebrew: `brew upgrade node`, else `brew "
        f"reinstall node`), check that `node --version` prints a version, then run the roll-back again."
    )


def check(node=None, bundle=None):
    """Raises an `Unavailable` (the three above) when the helper cannot run here, else returns None. The only check that
    starts a process, so it is for a test or a start-up check, not for every roll-back."""
    found, _ = locate(node, bundle)
    broken = _node_starts(found)
    if broken is not None:
        raise _node_broken(broken)


def _maybe(text):
    return None if text is None else Fraction(text)


def _node(data):
    return Node(
        type=data["type"],
        name=data["name"],
        value=Fraction(data["value"]),
        edges=tuple(_edge(edge) for edge in data.get("childEdges", ())),
        aggregated_payoff=_maybe(data.get("aggregatedPayoff")),
        probability_to_enter=_maybe(data.get("probabilityToEnter")),
    )


def _edge(data):
    return Edge(
        name=data["name"],
        payoff=_maybe(data["payoff"]),
        value=Fraction(data["value"]),
        optimal=data["optimal"] is True,
        node=_node(data["childNode"]),
        probability=_maybe(data.get("probability")),
    )


def _parse(stdout):
    try:
        data = json.loads(stdout)
        return RollBack(rule=data["rule"], trees=tuple(_node(tree) for tree in data["trees"]))
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as error:  # JSONDecodeError is a ValueError
        raise RollbackFailed(f"the helper's result is not the shape ADR 0032 describes ({error!r})") from error


def _reasons(stderr):
    lines = [line for line in stderr.splitlines() if line.strip()]
    if lines and lines[0].startswith(PREFIX):
        lines[0] = lines[0][len(PREFIX) :]
    return lines or ["(the helper gave no reason)"]


def roll_back(tree, *, node=None, bundle=None, timeout: float = TIMEOUT):
    """Rolls the tree back and returns a `RollBack`.

    `tree` is a tree file as a dict (sent on stdin, nothing is written to disk) or the path of one. The helper's rule is
    the file's `rule`, else expected-value maximization. `node` and `bundle` replace the `node` on PATH and the built
    bundle (for a test). Raises a `RollbackError`, see the module docstring."""
    found, bundle = locate(node, bundle)
    if isinstance(tree, dict):
        source, stdin = "-", json.dumps(tree)
    else:
        source, stdin = str(Path(tree).resolve()), None  # absolute, so a name that starts with "-" is no option
    try:
        done = subprocess.run(
            [found, str(bundle), source],
            input=stdin,
            capture_output=True,
            encoding="utf-8",  # not the locale's: node names are the person's words, in any script
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as error:
        raise RollbackFailed(f"the helper did not finish in {timeout} s") from error
    except OSError as error:  # `node` is there but cannot be executed
        raise _node_broken(f"{type(error).__name__}: {error}") from error

    if done.returncode == 0:
        return _parse(done.stdout)
    if done.returncode == EXIT_INPUT:
        raise InvalidTree(_reasons(done.stderr))
    if done.returncode == EXIT_OUTPUT:
        raise RollbackFailed(f"the helper could not write its result (exit 3): {_one_line(done.stderr)}")
    # An exit code the helper never uses: an uncaught error (1) or a death by signal. Only now ask whether node starts.
    broken = _node_starts(found)
    if broken is not None:
        raise _node_broken(broken)
    raise RollbackFailed(f"the helper failed ({_how(done.returncode)}): {_one_line(done.stderr)}")
