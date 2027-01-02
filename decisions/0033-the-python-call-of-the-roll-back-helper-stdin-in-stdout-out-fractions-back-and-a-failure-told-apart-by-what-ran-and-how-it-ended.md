# 0033: the Python call of the roll-back helper: stdin in, stdout out, fractions back, and a failure told apart by what ran and how it ended

Date: 2027-01-02. Status: implemented and tested (`src/decide/rollback.py`, `tests/test_rollback_call.py`); the skill does
not call it yet. Answers ADR 0032's first "Revisit when" and two of ADR 0030 decision 5's open items (how the Python side
calls the helper, what happens when Node is missing). TODO tasks: `tree: roll-back: Python call: run
rollback/dist/rollback.cjs from decide, return its result as Fractions, tell the failures apart by exit code (ADR 0032)`
and `tree: roll-back: Node missing, not starting or bundle not built: say so and what to run, and put the build step in
the install docs (ADR 0030)`.

## Context

ADR 0032 built a Node helper with ADR 0003's exit codes (0, 2, 3) and left the Python side open, with two questions: does
a caller need `--output` at all, and must it tell "node does not start" from "the bundle is not built" from "the tree is
invalid" by exit code and not by reading stderr? ADR 0030 decision 5 left "what the skill does when Node is missing".

The helper cannot report two of those three itself: a Node that does not start never runs it, and a bundle that is not
built is not there to run. Its own codes cover only the third. On the day the helper was built the author's Homebrew
`node` could not start at all (ADR 0032, Consequences), so the case is real.

## Decision

1. **One function, `decide.rollback.roll_back(tree)`**, in `src/decide/rollback.py`. `tree` is a tree file as a dict or
   the path of one. It returns `RollBack(rule, trees)`: frozen dataclasses `Node` and `Edge` that mirror ADR 0032 decision
   6, with **every number a `Fraction`** (`value`, `payoff`, `probability`, `aggregated_payoff`, `probability_to_enter`)
   and `optimal` a bool. A number the helper gives as `null` is `None`: an edge whose payoff the file leaves empty (`[]`)
   is valid and has no payoff. The module imports neither Textual nor `common.py`, so a roll-back does not pay for the
   screens' import.
2. **Stdin in, stdout out; `--output` is not used.** A dict is sent on stdin (`input=json.dumps(tree)`), so nothing is
   written to disk and a private decision's tree leaves no file behind. A path is passed **resolved to an absolute path**,
   so a name that starts with `-` is not read as an option. The result is read from stdout, in UTF-8 whatever the locale
   (node names are the person's words). `--output` stays in the helper (ADR 0032) for the command line; exit 3, which only
   it can give, cannot happen here.
3. **Failures are told apart by what ran and how it ended, never by reading the helper's words.** Two lookups first, with
   no process: `node` not on PATH is `NodeMissing`; `rollback/dist/rollback.cjs` not existing is `BundleNotBuilt` (node is
   looked for first). Then the helper runs, and its exit code says the rest:

   | What happened | Raised |
   |---|---|
   | exit 0 | `RollBack`, or `RollbackFailed` if the output is not the shape ADR 0032 describes |
   | exit 2 | `InvalidTree`, `.reasons` = the helper's stderr lines (its `rollback: ` prefix stripped from the first), each with the node's path in the file |
   | exit 3 | `RollbackFailed` (only `--output` gives it) |
   | any other code, or a signal | ask `node --version`: it fails too, `NodeBroken`; it works, `RollbackFailed` with the code and the stderr |
   | cannot execute `node` (`OSError`) | `NodeBroken` |
   | no end within 60 s | `RollbackFailed` |

   The probe runs **only after an unexpected code**, never before a roll-back: a value-of-information sweep is `n` roll-backs
   (ADR 0032, Consequences) and the probe would double each. The helper's 2 and 3 are its own, so they are never taken for
   a broken node. `NodeMissing`, `NodeBroken` and `BundleNotBuilt` share a base, `Unavailable`; all errors share
   `RollbackError`.
4. **Each `Unavailable` says so and what to run**, with an absolute path so it works from any folder: Node missing, install
   Node.js (npm comes with it) and then `cd <repo>/rollback && npm ci --ignore-scripts && npm run build`; the bundle not
   built, that same command; Node not starting, node's own words (trimmed to one line) and "repair or reinstall Node.js
   (with Homebrew: `brew upgrade node`, else `brew reinstall node`: the author's breakage ended with `node` 26.15.1_3),
   check that `node --version` prints a version". `check()` runs both lookups and
   the probe and raises the same errors: for a test or a start-up check, not for every roll-back.
5. **The bundle is found beside the package** (`Path(__file__).resolve().parents[2] / "rollback" / "dist"`), so the tree
   needs the editable install of the README (ADR 0007 decision 19). A wheel install has no `rollback/` folder and would
   say "bundle not built": not handled, because the package is not published to PyPI.
6. **The install docs carry the build step**: a third step in the README's Install (Node.js with npm, `npm ci
   --ignore-scripts`, `npm run build`, why the bundle is never committed), `rollback/README.md`, and CLAUDE.md's layout.
7. **Tests**: `tests/test_rollback_call.py` runs in two halves. The first uses a **fake `node`** (a shell script in
   `tmp_path`, passed as `node=`, with a stand-in bundle) for every failure, so it **never skips**, even on a machine with
   no Node, which is the case it checks. The second runs the real bundle and skips, with `check()`'s message as the
   reason, when the helper cannot run. `test_rollback.py` takes its skip reason from the same `check()`, so what a skip
   says and what a person is told cannot drift.

## Consequences

- **Nothing in the skill changes.** SKILL.md's "No numbers the person did not give" line stays until the first numeric tree
  (ADR 0030 Consequences). What the skill does when it meets an `Unavailable` (say so and ask, or take ADR 0030's fallback
  B, a Python roll-back) is not decided here: the error carries the message, the policy is the caller's.
- **`NodeBroken` is guessed from a failed probe**, not known: a helper that dies by a signal on a machine where `node
  --version` works is `RollbackFailed`, with its stderr. If a Node that starts but dies on the bundle turns out to be
  common, it needs a message of its own.
- **Only the helper's tested paths are covered**: expected-value `max` and `min` (ADR 0032 Consequences). The Python side
  converts any rule's numbers the same way.
- **A dict with a non-JSON value** (a `Fraction` in a payoff) raises `TypeError` from `json.dumps`, before anything runs.
  The skill writes strings, as ADR 0031 has it.
- **One process per roll-back**, 0.4 s cold, unchanged (ADR 0032 Consequences).

## Revisit when

- **The skill calls it**: what it says and does on each `Unavailable`, and whether `check()` should run once at the start
  of a tree.
- **A value-of-information sweep runs**: the loop moves inside the helper if the 0.4 s per roll-back is felt (ADR 0032).
- **The package is installed other than editable**, or published: the bundle's place has to come from the install, not from
  the source folder.
- **A Node that starts but dies on the bundle** is seen: split it from `RollbackFailed`.
- **`node --version` is not the right test** of "starts": e.g. a Node that prints a version and cannot load a module.

## Evidence

**Verified, 2027-01-02** (Node 26.15.1, which started again; Python 3.13; the bundle of ADR 0032):

- **`uv run pytest`: 474 passed, none skipped** (171 s); `ruff check .` and `ruff format --check .` pass. 31 of them are
  `tests/test_rollback_call.py`: a missing node, a missing bundle (the build command and the absolute folder in the
  message), node checked before the bundle, a node that dies with exit 134 and one killed by signal 9 (both `NodeBroken`,
  node's words in the message), a node that cannot be executed, a crash with a working node (`RollbackFailed`, not
  `Unavailable`), exit 3, exit 2 with two reasons and with none, six results of the wrong shape (empty, not JSON, `[]`,
  `{}`, a missing field, `1/0`), a hang (0.3 s timeout), the argument and stdin the helper receives (`-` for a dict, an
  absolute path for a path, even `-tree.json`), a result read into fractions (`-8/3`, a `null` payoff), `check()` in four
  states; and against the real bundle: ADR 0030's tree (root `Fraction(68)`, edges `2/5` and `3/5`, terminal `200` at `2/5`),
  a path equal to a dict, the flip between p = 0.3 and 0.4, names in three scripts, an empty payoff, probabilities that do not
  sum to 1 (`["trees[0].childEdges[0].childNode: probabilityDoNotSumUpTo1"]`), a two-criteria rule, a missing file.
- **The tests bite**: twelve one-line breaks of `rollback.py` (the lazy probe, the exit-2 and exit-3 mappings, the stripped
  prefix, the resolved path, the `OSError` branch, each lookup, `optimal`, the `null` payoff, the timeout, the
  zero-division catch) were each caught by a test. The exit-3 one first survived, because its test matched only "exit 3",
  which the generic message also holds; the test now matches the helper-specific words.
- **Through the install the skill uses** (`uv tool install --editable .`): the tool's own Python
  (`~/.local/share/uv/tools/decide/bin/python`) gives `rollback.BUNDLE` as the checkout's `rollback/dist/rollback.cjs`,
  which exists, and `rollback.check()` passes, so decision 5 holds there and not only under `uv run`.
- **With `node` off PATH** (`PATH=/usr/bin:/bin`): 21 passed and 43 skipped in `test_rollback.py` and
  `test_rollback_call.py`; the fake-node half still ran, and each skip carried the message a person would see.

**Not verified:** a Node that is broken the way the author's was (`libsimdjson` moved): the test stands in for it with a
script that exits 134 or kills itself; the real failure mode is a dyld abort, which the probe would meet the same way
(a signal or a non-zero code from `node --version`); a non-macOS machine; an install other than editable.
