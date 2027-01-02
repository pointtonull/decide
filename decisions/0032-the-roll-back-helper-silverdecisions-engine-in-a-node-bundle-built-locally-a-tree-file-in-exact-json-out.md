# 0032: the roll-back helper: SilverDecisions' engine in a Node bundle built locally, a tree file in, exact JSON out

Date: 2026-12-31. Status: implemented and tested (`rollback/`, `tests/test_rollback.py`); called from Python by ADR 0033
(stdout is enough, and the failures are told apart there), not yet by the skill. Follows
ADR 0030 decisions 1 to 4 and settles what its decision 5 left open for the helper (where it lives, the versions to
pin). TODO task: `tree: roll-back: Node helper that rolls a SilverDecisions JSON file back with sd-computations, bundle
built locally with esbuild, JSON out (ADR 0030)`.

## Context

ADR 0030 chose SilverDecisions' file and engine, run headless in Node, and left four things for the first iteration:
where the helper lives, how the Python side calls it, the versions to pin, and what the skill does when Node is
missing. This task is the helper. The last two of those, and the Python call, are other tasks; the first and the
third are decided here, with the helper's contract, which the ADR did not fix either: what comes out, and what a
refusal looks like.

## Decision

1. **The helper lives in `rollback/` at the repo root**, outside `src/decide/`: it is Node, with its own
   `package.json`. The committed files are the recipe ADR 0030 decision 3 asked for: `rollback.js` (the entry),
   `package.json`, `package-lock.json` and a short `README.md`. `node_modules/` and `dist/` are git-ignored, so the LGPL
   engine is never in the repo.
2. **Pinned versions**: `sd-computations` 0.6.1, `sd-model` 0.2.11 and `esbuild` 0.28.2, exact, in `package.json`. The
   packages those two pull in by range are pinned by the committed lockfile (`sd-expression-engine` 0.1.17, `sd-utils`
   0.1.15, `sd-random` 0.1.4, `mathjs` 9.5.0, `fraction.js` 4.3.7, `idb` 6.1.5). The install is `npm ci
   --ignore-scripts`: no install script of any package runs. esbuild still works, since its binary comes as a package of
   its own.
3. **The build is one esbuild command**, `npm run build`: `rollback.js --bundle --platform=node --format=cjs` into
   `dist/rollback.cjs` (2 MB). The entry imports from both packages' ES-module sources, so the two share one copy of the
   model (ADR 0030, Evidence, the gotcha). There is no top-level `await`: the CJS format forbids it.
4. **The command line is ADR 0003's contract, minus the screen.** `node dist/rollback.cjs [FILE | -] [--output PATH]`:
   a file or stdin (the default) in; the result on stdout, or in `--output` written whole through a temp file and a
   rename. Exit 0 rolled back; 2 the input is unusable; 3 the output cannot be written. There is no exit 1: nothing
   can be cancelled. A refusal writes **nothing** to stdout or to `--output`, and its reasons go to stderr, one per
   line, each with the node's **path in the file** (`trees[0].childEdges[1].childNode: probabilityDoNotSumUpTo1`),
   because the engine's ids are random guids and no use to a caller.
5. **What counts as unusable (exit 2)**: unreadable, empty or not JSON; no `data.trees` (a file before 0.7.0, with
   `trees` at the top level, is read as the app rewraps it); a node type the loader does not know; the engine's own
   validation (`incompletePath`, `invalidProbability`, `invalidPayoff`, `probabilityDoNotSumUpTo1`); `code` that does
   not evaluate; a `rule` the engine does not know; a `rule` that uses two criteria (`max-min`, `min-max`, `min-min`,
   `max-max`). A rule is **honoured or refused, never ignored**: the file's `rule` is used, else
   `expected-value-maximization`. Only the first criterion is rolled back.
6. **The result mirrors the file**, so a caller can lay it over what it wrote: `{"rule", "trees": [node]}`, a node
   `{type, name, value, childEdges: [edge]}` (a terminal node adds `aggregatedPayoff` and `probabilityToEnter`, and has
   no `childEdges`), an edge `{name, payoff, probability (chance edges only), value, optimal, childNode}`.
   - `value` is the payoff from that point on. A node's is the engine's `childrenPayoff` (a terminal node's is `"0"`);
     an edge's is its own payoff plus the value of the node it leads to, which is what a decision node compares. The
     root's `value` is the answer.
   - `optimal` is on edges only: the edge lies on a path the rule follows; a tie marks every tied edge; the edges
     below a branch not taken are not optimal.
   - **Every number is an exact string**: `"68"`, `"2/5"`, `"-8/3"`: never a mixed number (ADR 0031 consequences),
     never only a float. `fractions.Fraction` parses them. The sign sits on the numerator.
7. **`code` is evaluated again on every run**, as the app does when it recomputes, so a file whose code says
   `random(0, 1)` gives a new draw each time. A tree the skill writes has no `random`: its numbers are the person's or
   looked-up (ADR 0028 decision 2).
8. **The tests are pytest, on trees written for the test**, never a SilverDecisions file (LGPL-3.0, ADR 0031). They run
   the real bundle, so they **skip, with the reason, when `node` is missing or does not start, or the bundle is not
   built**; the rest of the suite does not need Node. The reason shows with `pytest -rs`.

## Consequences

- **A roll-back is one Node process: about 0.4 s cold**, ADR 0030's figure. A value-of-information sweep over `n`
  values of a variable is `n` processes with this helper, or a loop inside it. Which one waits for the first sweep that
  is too slow; none is built.
- **Node is a runtime dependency that can break without any change of ours.** It did on the day the helper was built:
  the author's Homebrew `node` 26.15.1_2 would not start after `simdjson` was upgraded under it
  (`libsimdjson.40.dylib` not found, the library having moved to `.41`; `brew info node` lists 26.15.1_3 as available,
  which is probably built against it: not tried). Nothing in this repo caused it or can fix it. It is the first real
  case of ADR 0030's "Revisit when: Node is missing where the skill runs".
- **Only expected-value `max` and `min` are tested.** The other single-criterion rules (`maxi-min`, `maxi-max`,
  `mini-max`, `mini-min`) are accepted and run the engine's own code, with no test of ours.
- **The result drops what the app shows and the helper does not need**: the policy tables, the display values, the
  second criterion, the sensitivity jobs.
- **The Python call and the skill's behaviour with no Node are not here.** Neither is the value-of-information sweep.
  ADR 0030 decision 5 listed the first two as tasks of the first iteration.

## Revisit when

- **The Python side calls the helper** (answered by ADR 0033: stdout is enough; "node does not start" and "the bundle is
  not built" cannot come from the helper's exit codes, since neither runs it, so the caller looks for node and the bundle
  before running, asks `node --version` only after an exit code the helper never uses, and reads the codes for the
  rest): does a caller need `--output` at all, or is stdout enough? And does
  it need to tell "node does not start" from "the bundle is not built" from "the tree is invalid" by exit code, and not
  by reading stderr?
- **The first value-of-information sweep runs on a real tree**: if the 0.4 s per process is felt, move the loop inside
  the helper.
- **A rule other than expected-value `max` is asked for**: test it first; the engine accepts it, nothing of ours has
  looked.
- **A second criterion is needed**: the helper refuses it today.
- **A file written by the skill is opened in the SilverDecisions app** (ADR 0031 and ADR 0030, Revisit when): still
  untested.

## Evidence

**Verified, 2026-12-31** (Node 26.15.1, `sd-computations` 0.6.1, `sd-model` 0.2.11, esbuild 0.28.2):

- **`tests/test_rollback.py`: 33 passed** (about 16 to 24 s), and `uv run ruff check .` and `ruff format --check .` pass.
  The cases: ADR 0030's tree (a sure 50 against 200 at 0.4 and -20 at the rest: root `"68"`, gamble chosen, edge
  probabilities `"2/5"` and `"3/5"`, `probabilityToEnter` the same); the flip of the best choice between p = 0.3 (safe,
  50) and 0.4 (gamble, 68) and at 0.1 and 0.5; a branch not taken; a negative fraction (`"-8/3"`, read back by
  `Fraction`); a payoff as a scalar string, a bare number and an expression; `#` shared among two edges; a tie; several
  trees in one file; the file's `rule` (`expected-value-minimization`); trees at the top level; the four two-criteria
  rules, an unknown rule, probabilities that do not sum to 1, a probability of 1.5, a payoff that is not a number, a
  node with no edges, code that does not parse; seven kinds of input that is not a tree file; a missing file; stdin;
  `--output` (whole, no temp file left, none on a refusal, exit 3 on a folder that does not exist); `--help` and bad
  arguments.
- **The tests bite**: nine one-line breaks of `rollback.js` (the sign of a fraction, the file's rule, the two-criteria
  guard, the unknown-rule check, the validation, the pre-0.7.0 fallback, the atomic rename, `optimal`, the `#`
  probability) were each caught by the test that names it, and the source was restored and rebuilt after.
- **Real files**, fetched into a scratch folder and not kept (`SilverDecisions/sd-computations`
  `test/trees/rockefellerWithParamsNoRandom.json`, `payoffrules_pass.json` of ADR 0031, and `sample-tree.json`):
  - the rockefeller file rolled back to `"1075"`: the root's three edges are `sprzedaj` 750, `instaluj` 1000 and
    `testuj` 1075, and only `testuj` is optimal (the edges below the other two are not). The root value and the
    `optimal` flags match the ones the app saved in its own `computed`;
  - `payoffrules_pass.json` with its `rule` removed gave `"7/3"`, which is ADR 0031's saved `["2 1/3"]`; with its own
    rule (`max-max`, two criteria) it is refused, exit 2;
  - `sample-tree.json` (`p = random(0,1)`) rolled back to a different number each run, as decision 7 says.
- **The recipe, on a working Node**: `npm ci --ignore-scripts && npm run build` on a clean copy of the committed files
  (`package.json`, `package-lock.json`, `rollback.js`) installed 20 packages and built a `dist/rollback.cjs` of
  1,971,773 bytes **byte-identical** to the one built by hand with the same esbuild arguments. `git status -uall
  rollback/` lists only the four committed files; `dist/` and `node_modules/` (93 MB) are ignored.

**How Node was run on the day** (the Homebrew `node` could not start, see Consequences): for the tests and the hand
build, `DYLD_FALLBACK_LIBRARY_PATH` pointed at the old `simdjson` still in the Cellar, with `node` called directly:
`npm` and `esbuild` start with `#!/usr/bin/env node`, and macOS strips `DYLD_*` variables at `/usr/bin/env` and `/bin/sh`,
so `npm run build` could not run that way. For the recipe check above, a copy of Homebrew's `node` and `libnode` in
`/tmp` had the one `simdjson` path re-pointed with `install_name_tool` and was re-signed ad hoc; Homebrew's own files
were not touched. None of this is in the repo, the tests or the package scripts.

**Not verified:** `npm run build` with the machine's own `node` (broken that day); Node versions other than 26; the
rules `maxi-min`, `maxi-max`, `mini-max` and `mini-min`; a second criterion; the sensitivity and probabilistic jobs
headless; a file of ours in the SilverDecisions app.
