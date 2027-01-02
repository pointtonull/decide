# 0030: the new tree's starting point: SilverDecisions' file and engine, or our own roll-back

Date: 2026-12-31. Status: accepted by the author (a form, 2026-12-31: option A marked, no notes); the helper is built
(ADR 0032) and called from Python (ADR 0033, which also says what is reported when Node is missing); the skill does not
call it yet. TODO task: `tree: decide whether our own roll-back engine or SilverDecisions' JSON
file is the starting point (ADR 0028)`. Follows ADR 0028 decision 5 and ADR 0031 (a real SilverDecisions file).

## Context

ADR 0028 left "our own small roll-back engine or SilverDecisions' file format" as one choice. The reading of real files
(ADR 0031) and a run of SilverDecisions' own engine, below, show that it is **two choices**, and a third piece nobody had
listed:

- **The file format**: SilverDecisions' JSON (`data.trees`, nodes, edges with `payoff` and `probability` strings, ADR 0031
  decisions 1 and 2), or a format of our own.
- **The roll-back engine**: SilverDecisions' own, run headless in Node (new: it is an npm library, not only the
  browser app), our own in Python, or none (the browser app computes, nothing reads it back).

What the new tree needs from an engine (ADR 0028 decisions 2 and 5): a roll-back by expected value `max` now; the value
of information of a number, which is the same roll-back run again with the number changed; later the other rules,
policies and sensitivity analysis.

## Options

| | Format | Engine | In short |
|---|---|---|---|
| A | SilverDecisions' JSON | SilverDecisions', headless in Node | The skill writes the file, a Node helper rolls it back, the person can open the same file in the app. |
| B | SilverDecisions' JSON | ours, in Python | The same file, rolled back by a few lines of Python; SilverDecisions' engine is only a test oracle. |
| C | our own | ours, in Python | What ADRs 0013 to 0026 did; nothing to open in the app and no saved files as test cases. |
| D | SilverDecisions' JSON | none | The skill writes the file, the person opens it in the browser. Nothing reads the result, so no value of information. |

- **A** costs a Node and npm runtime in a Python `uv tool` package (82 MB of `node_modules` for a 2 MB bundle); a build
  step, because the shipped bundles do not run headless (Evidence, recipe); packages last released in 2022-06 (the GitHub
  repos were pushed in 2026-11, so the release lags); and LGPL-3.0, clean as an npm dependency but not as a bundle
  committed to this MIT repo, so the bundle would be built on the user's machine and never committed. It gives, with no
  code of ours: variables and expressions (mathjs), all the objective rules, policies, flipping, and the sensitivity jobs
  (the last two not run headless: Evidence).
- **B** costs code of ours that grows: the roll-back is a few lines, but variables and expressions, the other rules,
  policies, sensitivity analysis and flipping would each be ours to write (a Python expression library for the first, in
  the lazy order of `~/CLAUDE.md`), and reading `computed` needs a parser for mixed-number fractions
  (ADR 0031 consequences). It gives: Python only, a value-of-information loop in the language of the rest of the repo,
  no LGPL question, and a file that stays swappable: B can move to A later by changing the engine and nothing else.
- **C** gives up the one thing the author asked for in ADR 0028's trigger (this is SilverDecisions' model), the app as a
  viewer, and every saved file of the SilverDecisions repo as a test case.
- **D** is a viewing path, not an engine: it can sit beside A or B at no cost (the app opens the file the skill wrote),
  but alone it cannot give ADR 0028 decision 2 its value of information.

## Recommendation (not taken: the author chose A, see Decision)

**B, with A as the way up.** The file is the lasting part and A, B and D all share it, so choosing SilverDecisions' format
costs nothing in either direction. The engine is then the part that can be swapped. For the first iteration (expected
value `max`, the numbers the skill writes as plain numbers) the roll-back is a few lines of Python, and it has already
matched the saved values of two real files in exact fractions (ADR 0031 Evidence). Node plus a build step for those few
lines would be the heavier thing. SilverDecisions' engine stays in the repo's tests as an oracle, and becomes the engine
when a need appears that the Python one would take real work to meet (Revisit when).

## Decision

1. **Option A: the tree's file is SilverDecisions' JSON (ADR 0031) and the roll-back is SilverDecisions' own engine**
   (`sd-computations` with `sd-model`, from npm), run headless in Node. We write no roll-back of our own.
2. **The author's form** ranked the options as offered (B, A, D, C) and marked A. If A fails in use, **B is the fallback**:
   the file does not change, only the engine does.
3. **The engine is a dependency, never vendored.** It is LGPL-3.0 and this repo is MIT, so the esbuild bundle of the
   Evidence recipe is built on the machine that runs it and is not committed. What the repo holds is the recipe (the
   entry file, the build command, the pinned versions), not the bundle.
4. **The helper follows the project's tool contract** (CLAUDE.md "Tools are plain CLIs"): a SilverDecisions JSON file in,
   the rolled-back result as JSON out. Opening it in the app stays available to the person at no cost and is not the
   skill's business.
5. **Not decided here**: where the helper lives in the repo, how the Python side calls it, the versions to pin, and
   what the skill does when Node is missing. Each is a task of the first iteration. (Where it lives and the versions:
   ADR 0032, decisions 1 and 2. How the Python side calls it, and the message for a missing Node, a Node that does not
   start and a bundle not built: ADR 0033. What the skill does with that message is still open.)

## Consequences

- **Node and npm become a runtime dependency of the tree** in a repo that is Python and Textual only so far; `uv tool
  install --editable .` no longer installs everything the tree needs. The cost is accepted for variables and
  expressions, all the objective rules, policies and flipping with no code of ours, and for the sensitivity jobs if they
  run headless (not verified).
- **The value-of-information step is a loop over `recompute`** with a variable rewritten in `code` (Evidence: 11 ms a
  roll after a 0.38 s cold start), so it needs no more than the roll-back gives.
- **The engine is pinned to 2022 npm releases** (`sd-computations` 0.6.1, `sd-model` 0.2.11, the latter the version the
  app pins, ADR 0031) while the GitHub repos moved in 2026-11. A feature of a later version is not available until the
  pinned versions are changed and the recipe is rerun.
- **ADR 0031's finding that a Python roll-back matched two saved files stays as the fallback's evidence**, not a task.
- **ADR 0028's remaining condition stands**: SKILL.md's "No numbers the person did not give" line is rewritten to ADR 0028
  decision 2 in the change that adds the first numeric tree.

## Revisit when

- **The build recipe breaks, or Node is missing where the skill runs** (under A): take the author's next choice, B (a
  Python roll-back over the same file). Its first iteration is expected value `max` with plain numbers, which ADR 0031
  checked on two files.
- **A file of ours is opened in the SilverDecisions app** (ADR 0031 Revisit when): does it recompute the missing values and
  lay the nodes out? If not, the file has to carry more than inputs, under A, B and D alike.
- **The sensitivity jobs of `sd-computations` are run headless**: if they work, A gives the tornado and the probabilistic
  analysis of ADR 0028 for free, and the case for A is stronger than the table says.

## Evidence

**Verified, 2026-12-31** (throwaway scripts in the scratchpad, not kept; Node 26, `sd-computations` 0.6.1 and `sd-model`
0.2.11 from npm, installed with `--ignore-scripts` in a folder of its own):

- `sd-computations` is a library with a programmatic API (`ComputationsManager`, `recompute`, `computedValue`), and its
  tests build a tree in code. A tree of ours built in code (a decision between a sure 50 and a chance of 200 at 0.4 or
  -20 at 0.6) rolled back to **68**, the expected value, and chose the gamble.
- A real file, `test/trees/rockefellerWithParamsNoRandom.json` (saved by 0.8.2, rule
  `expected-value-maximization`), loaded with `DataModel.load(file.data)` and rolled back to **1075**, the value its own
  `computed` holds.
- **A file written by hand with inputs only**, as a Python tool would emit it (no `location`, `computed`, `id` or
  `expressionScope`; `code: "p = 0.4"`; payoffs as `["50","0"]`; a probability `"p"` and a `"#"`) loads, validates and
  rolls back to 68. Sweeping `p` by rewriting `code` and recomputing gave 50 (safe) at 0.1, 0.2, 0.3 and 68 and 90
  (gamble) at 0.4 and 0.5: the best choice flips between 0.3 and 0.4, which is the loop a value-of-information step runs.
  Timing: 0.38 s for the whole process cold, 11 ms for five more rolls.
- Writing the format is cheap for the engine's loader, which is the test ADR 0028 set. It says nothing yet about the app
  (Revisit when).

**Recipe and gotchas** (so the next run does not have to find them again):

- The shipped bundles do not work headless as they are. `dist/sd-computations.js` leaves its dependencies external;
  `dist/standalone/*` runs in Node but each of `sd-model` and `sd-computations` carries **its own copy of the model**, so a
  model built with one fails the other's class checks and every tree reports `incompletePath`.
- What worked: one esbuild bundle of both ES-module sources, `export {ComputationsManager} from 'sd-computations'; export
  {DataModel, domain} from 'sd-model'`, built with `NODE_PATH` set to the installed `node_modules`, `--bundle
  --platform=node --format=cjs` (2 MB).
- `DataModel.load` takes `file.data`, not the whole file; use `jobRepositoryType: 'simple'` (no IndexedDB, no worker).
  `recompute(false, true)` evaluates the numeric expressions; the validity is `isValid()` and the reasons are in
  `dm.validationResults[].objectIdToError`.

**Not verified:** the other rules (`min`, `maxi-min` and the rest) and two criteria; the sensitivity and probabilistic jobs
headless (the value of information could still be a loop of `recompute` over variable values, as above); a file of ours in
the app (`?LOAD_SD_TREE_JSON=` needs a URL the app can fetch, which a private decision should not have); the 82 MB figure
is `node_modules` with the shipped bundles and maps, not a minimal install.
