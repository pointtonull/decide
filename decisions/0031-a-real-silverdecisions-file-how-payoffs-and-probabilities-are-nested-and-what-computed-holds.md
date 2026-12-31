# 0031: a real SilverDecisions file: how payoffs and probabilities are nested, and what `computed` holds

Date: 2026-12-31. Status: accepted as a reading; no code, test or skill text changed, and nothing here chooses between our
own roll-back engine and SilverDecisions' file (that is a separate task). Closes the first "Revisit when" of ADR 0028.
TODO task: `tree: silverdecisions: fetch a real example JSON file from the repo and note how payoffs and probabilities
are nested (ADR 0028)`.

## Context

ADR 0028 left one thing unknown: the wiki names the JSON keys but gives no complete file, so "the nesting of payoffs and
probabilities, whether they are strings or evaluated numbers, and what `computed` holds" decide whether writing the
format is cheap. The repo has no `examples/` folder (ADR 0028 guessed one). Its real files are `demo/data/` (two) and
`test/trees/` (ten, some of them made to fail on purpose). Seven were read, from `SilverDecisions/SilverDecisions` at
commit `2f7735166d427fca4411a76da2e5f07d0cc46d8d` (`package.json`: 1.2.1, the last release, 2022-08-31):

| File | Saved by |
|---|---|
| `demo/data/sample-tree.json` | 0.5.1 |
| `test/trees/variables_pass.json`, `fliptest_pass.json`, `badchance_fail.json` | 0.5.2 |
| `test/trees/differentrulesandflip_pass.json` | 0.6.0 |
| `demo/data/rockefellerWithParams.json` | 0.7.0 |
| `test/trees/payoffrules_pass.json` | 0.8.0 |

The loader was read too, not run: `src/data-model.js` and `src/domain/edge.js` of `SilverDecisions/sd-model` (the file
is byte-identical at master, `cdb9c29731b36e4b691510bc64190b9397238fd4`, and at tag `0.2.11`, the version the app pins)
and the app's load and save code in `src/app.js`. The project is LGPL-3.0, so no file is copied here; the sketch in
decision 1 is written from them.

## Decision

1. **The nesting is node, then edges, then the node under each edge, and every number is on an edge.**

   ```
   file = { "SilverDecisions": "<version>", ..., "data": { "trees": [ node, ... ], ... } }
   node = { "type": "decision" | "chance" | "terminal", "name": "", "childEdges": [ edge, ... ] }
   edge = { "name": "", "payoff": ..., "probability": ..., "childNode": node }
   ```

   The payoff and the probability sit on **the edge that leads into a node**, never on the node: a terminal node has no
   payoff of its own and `childEdges: []`. `probability` exists only on the edges out of a chance node (the key is absent
   on a decision node's edges). A subtree is written out where it is used, with no ids or references, so nothing joins.
   `trees` holds several roots (`fliptest_pass.json` has a tree and its flipped twin).
2. **Payoffs and probabilities are input expressions, not numbers.** In the files they are strings, and a payoff is
   sometimes a bare JSON number (`0` beside `"0"`). Forms seen: `"-1"`, `"2500"`, `0`; a fraction `"3/4"`; a decimal
   `"0.3"`; a variable `"p"`; an expression `"sens*pr/pplus"`, `"-exp(b)"`, `"1+2"`; `"#"` for a probability, the share
   the other edges leave; and a comment after `#` (`"up # reversed"`). From 0.8.0 (two criteria) a payoff is a **list**,
   one entry per criterion: `[0, 0]` on decision edges, `["1"]` on chance edges in that file. The loader accepts both: a
   scalar becomes `[x, 0]` and a list is kept as it is (`src/data-model.js`, `createNodeFromData`); an edge's default is
   `[0, 0]`.
3. **Variables come from `code`, and the file keeps one evaluated draw.** A line of `code` (`p = random(0,1)`, `a = 10`)
   at the file level, or on a node for that node's subtree (the test file's note: "variable closures"), defines the
   names; each node and the file carry an `expressionScope` with the values already evaluated (`"p": 0.2916...`). So a
   file holds the formulas and one random draw of them.
4. **`computed` is the saved result, for every rule at once, as exact fractions.** Every node and edge has a `computed`
   map; its entries are named by rule (`expected-value-maximization`, `maxi-min`, `maxi-max`, and in 0.8.0 more), so the
   file holds the roll-back under each rule, not only the chosen one. Values are strings of exact fractions, **mixed
   numbers included** (`"1 3704647/4042689"`, `"2 1/3"`), with a plain number now and then. A node has `childrenPayoff`,
   `payoff` and `optimal`; a terminal node adds `aggregatedPayoff` and `probabilityToEnter`; an edge has its evaluated
   `payoff` and, per rule, `probability` and `optimal`. The meaning, which the wiki did not state and ADR 0028 marked as
   an inference, **checked against the numbers**: `childrenPayoff` is the best of the children's `payoff` at a decision
   node and their probability-weighted sum at a chance node; a node's `payoff` is `childrenPayoff` plus the payoff of the
   edge into it; a terminal node's `aggregatedPayoff` is the sum of the edge payoffs on its path (`-1 + 10 = 9`);
   `probabilityToEnter` is the chance of arriving there when the optimal choices are followed.
5. **The file around the trees changed at 0.7.0.** From 0.7.0: `SilverDecisions`, `buildTimestamp`, `savetime`, `lng`,
   `viewMode`, `rule`, `title`, `description`, `format`, `treeDesigner`, `sensitivityAnalysis` and `data`, which holds
   `code`, `expressionScope`, `trees`, `texts` and, from 0.8.0, `payoffNames`, `defaultCriterion1Weight`,
   `weightLowerBound`, `weightUpperBound`. Before 0.7.0 (0.5.x, 0.6.0) `trees`, `texts`, `code` and `expressionScope` are
   at the top level, and the app rewraps them (`src/app.js` compares the file's version with `0.7.0`). The wiki's
   `data.trees` is right from 0.7.0. `format` has `payoff` and `probability` number formats (`payoff1` and `payoff2` from
   0.8.0); `sensitivityAnalysis` holds the saved parameters of the analyses (`{}` in the 0.8.0 file).
6. **What the loader asks for** (read, not run): `SilverDecisions` must be present and a valid version string, and a
   file newer than the app raises an alert, so a written file names a version no newer than the app's (1.2.1 in the
   repo). Each node needs a `type` the loader knows and `childEdges` (`[]` for a terminal node, which is iterated), each
   edge a `childNode`; `name`, `payoff` and `probability` are copied as they are, and the files always write them.
   `location`, `computed`, `expressionScope`, `code`, `id`, `texts`,
   `treeDesigner`, `format`, `lng`, `viewMode`, `rule` and `sensitivityAnalysis` are each read only `if` present
   (a missing `location` becomes `(0, 0)`).

## Consequences

- **The question ADR 0028 left open is answered**: the nesting is fixed and small, and the inputs are the edge strings
  of decisions 1 and 2. ADR 0028's wording "not yet known" is changed to point here.
- **Writing the inputs is the easy half; reading the result back is the other.** The numbers in `computed` are
  mixed-number fraction strings: Python's `fractions.Fraction` does not parse `"1 3704647/4042689"`, so reading them
  takes a few lines of our own.
- **A saved file is also a test case for any engine**: its inputs and its `computed` come from one run of the app.
  Rolling the inputs back with a short throwaway script (exact fractions, expected-value `max`, edge payoffs added into
  the child, `#` as the remainder, variables from `expressionScope`) gave the saved values on two files (Evidence).
- **A float variable cannot match exactly**: the app turns `p = 0.2916...` into a rational (`2358005/8085378`), not the
  exact binary fraction Python's `Fraction(float)` gives, so a comparison needs a tolerance (3.5e-14 in the file read).
- **Only expected-value `max` was checked.** The other rules, the second criterion (`combinedPayoff`, weights) and the
  policies and sensitivity analyses were not read.

## Revisit when

- **A file with inputs only is opened in the real app** (the file dialog, or `?LOAD_SD_TREE_JSON=` on a URL). The code
  makes `computed`, `expressionScope` and `location` optional, but it was not run: does the app recompute the missing
  values, and does it lay the nodes out when they all sit at `(0, 0)`? If either fails, a written file has to carry more
  than the inputs, and the file is not as cheap as decision 6 reads. The saved files' `treeDesigner.layout.type` is
  `"tree"`; whether that is an automatic layout is not known.
- **A rule other than expected-value `max`, or two criteria, is needed**: then the checks of the Evidence are not enough.
- **The version of the hosted app is not 1.2.1** (the repo's last release): the version string to write, and the 0.8.0
  list payoffs, need re-reading.

## Evidence

- **Files**: the table in Context, at `2f7735166d427fca4411a76da2e5f07d0cc46d8d`, fetched with `gh api` into a folder of
  their own (untrusted data, read with `python3 -I`). Not read in full: `payoffrules_pass.json` (256 KB; its shapes and
  its first nodes, not every node); the other five `test/trees` files (four `*_fail_hard`, and
  `probabilityinchancenode_fail.json`); `src/i18n`.
- **Check on `sample-tree.json` (0.5.1)**: one decision node (`play` with payoff `-1`, `leave` with `0`) over one chance
  node (`win`: probability `"p"`, payoff `"a"`; `lose`: `"#"`, `0`), `p = random(0,1)`, `a = 10`. Rolled back from the
  inputs only, the root value is 1.9163818933 and the file's saved `childrenPayoff` (`"1 3704647/4042689"`) is the same
  to 3.5e-14. `aggregatedPayoff` of the `win` terminal is `9` and of `lose` `-1`, as in decision 4.
- **Check on `payoffrules_pass.json` (0.8.0)**: the `data` wrapper, list payoffs (1 entry on its 36 chance edges, 2 on
  its 12 decision edges), 49 nodes, chance edges `"#"` (30) or `"0.5"` (6).
  Rolled back from the inputs, the root is `7/3` and the saved `childrenPayoff` is `["2 1/3"]`: **an exact match in
  fractions**.
- **Not a check**: `fliptest_pass.json` has every payoff `0`, so both sides are `0` whatever the nesting.
- **Code**: `SilverDecisions/sd-model` `src/data-model.js` (`load`, `createNodeFromData`) and `src/domain/edge.js`;
  `SilverDecisions/SilverDecisions` `src/app.js` (load around its `diagramData.data` line, `serialize`). The checks and
  the reading used throwaway scripts in the scratchpad; none is kept in this repo.
- **Not done**: no file was opened in the SilverDecisions app, and no file of ours was written.
