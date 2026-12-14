# 0016: libraries for the tree, the value of information and the drawing: none added, the standard library for the engine, the tree and the printed outline

Date: 2026-12-14. Status: proposed; an evaluation, nothing added to `pyproject.toml`, no code, test or skill text
changed (the spikes are throwaway scripts outside the repo). Follows ADR 0013 (decision 9: the libraries are one of the
tree tasks left), ADR 0014 (decision 9: the engine is "comparisons of sets over a table of outcome by state, which a
library may or may not save") and ADR 0015, the graphs (proposed when this was written: a plain CLI prints a text
outline from the tree file, and "the library or program that computes and prints it" is left to this task). TODO task:
`tree: evaluate: libraries for the tree, the value of information and the drawing (graphviz, networkx, treelib, pgmpy)
before any code is written`.

## Context

The order of search is the standard library, then what the project already depends on, then a maintained third-party
package, and writing it oneself only when none exists or the need is a few lines; the project's own ground rule says
the same (use a library before writing a helper). The tree work has three jobs a library could take, from ADRs 0013,
0014 and 0015:

- **The engine.** The stop test, the verdict of each open unknown and the ranking (ADR 0014 decisions 2 to 4), over a
  table of the outcome of each option in each state, with only the person's order of the outcomes.
- **The tree.** Sparse, grown one expansion at a time, splits only (ADR 0013 decision 7), kept in a file the skill reads
  and writes. Two things may not fit a plain tree: a proxy unknown tied to the one it informs (ADR 0014 decision 6) and
  the person's order of the outcomes, which may be partial (decision 7).
- **The drawing** for the person. What to draw and in what format is ADR 0015's: a text outline in the chat reply,
  printed by a plain CLI from the tree file, with marks and words and no colour. A pane or a picture are what that ADR
  keeps for later (its Revisit when). So the question here is what prints the outline, and what a pane or a picture
  would cost.

Already in the project: Textual 8.2.8 and, with it, rich 15.0.0 (`uv.lock`; a clean venv with Textual holds 9
distributions, 11 MB). The task names four candidates: treelib, networkx, graphviz and pgmpy. pyAgrum is added because
its PyPI summary says it does influence diagrams, the one structure ADR 0013 weighed and set aside.

What was open: whether any of them does one of the three jobs better than the standard library plus what is installed,
and at what cost in weight, install steps and fit with the rules the skill already has (the person's order of options
is kept, rule 2; the person's text is shown as written, ADR 0006).

## Decision

1. **The engine is written in the standard library.** A throwaway engine took 53 lines (46 without its docstrings;
   blanks and comments not counted) for ADR 0014's decisions 2 to 4 on a total order (`itertools.product`, sets, a
   sort). Run on each of ADR 0013 decision 5's two cases, it gave what the ADRs work out by hand: in the landlord case
   the stop test passes at the root and hiring beats *do it myself*; in the quote case the quote question is positive,
   and the stop passes after either answer. On both unknowns together the landlord question is zero and the quote
   question positive. No candidate offers value of information for ordinal answers (Alternatives: pgmpy, pyAgrum), so
   there is nothing to use instead of those lines.
2. **No library holds the tree.** It is plain data in the file the next task designs (`tree: file: decide the tree
   file's contents`). treelib and networkx both held the painter tree (17 nodes), and neither does anything for it that
   a few lines of the file's reader and writer do not (Alternatives). The tie of ADR 0014 decision 6 is a field on a
   node, until a use shows tie edges in numbers (Revisit when).
3. **The person's comparisons are checked with the standard library.** A cycle in what the person said (A better than B
   better than A) is an answer to ask about again. `graphlib.TopologicalSorter` raises `CycleError` on one and gives
   the order when there is none; networkx found the same cycle in the spike (`is_directed_acyclic_graph` false). The one place a
   graph library does more than a few lines is the transitive closure of a *partial* order
   (`nx.transitive_closure`, with `nx.condensation` for ties). ADR 0014 did not check the verdicts under a partial
   order (decision 7), so the first engine takes the comparisons the person made as given and closes them by hand if
   it needs to. Not before then.
4. **The outline of ADR 0015 is printed by the CLI itself, with no drawing library.** It is lines of text, a loop and
   string formatting over what the engine computed: a verdict word and mark per open unknown, a line per answer.
   `rich.tree.Tree` draws a tree of labels and would buy only the `├─` and `└─` connectors, so it is not used for the
   outline (the spike drew the plain painter tree with it, not the outline). The two paths that ADR keeps for later,
   a pane and a picture, cost this much:
   - **A text tree in a pane** needs no new package: `rich.tree.Tree` kept the order given and fitted a 40-column
     pane (the longest line was 39).
   - **A picture** needs the Graphviz binary `dot`. Neither `uv` nor `pip` installs it (the `graphviz` package ships
     none: it raised `ExecutableNotFound` as soon as `dot` was off the `PATH`). It is on this machine (16.1.2) and a
     reader may not have it. So `dot` is never a dependency in `pyproject.toml`, and a picture always has the text
     outline for when it is missing, as the screens fall back to chat when there is no pane. DOT is plain text: a
     hand-written writer (the quoting, one line per node and edge, a call to `dot` with a clear message when it is
     missing) took 19 lines and drew the painter tree, including a label with quotes, brackets, angle brackets, a
     backslash, a newline and an accented letter. The `graphviz` package replaces the quoting and the call and adds a
     dependency for it, so it is not added for that; it is the first thing to add if the hand-written writer grows
     past a screenful (Revisit when).
5. **Two rules hold whenever rich or Textual draws a label.** It goes in as `rich.text.Text`, never as a `str`: rich's
   `Tree` and Textual's `Tree` widget both read a `str` as markup, so a label with `[e]` or `[b]` loses it (the spike
   showed `press [e] to edit, [b] for back` come out as `press  to edit,  for back`; ADR 0006 was the same bug). A
   plain `print` of the outline has no such problem. And the branches keep the order the person gave (rule 2), so a
   tool that sorts siblings must be told not to or not used.
6. **Nothing is added to `pyproject.toml`.** The engine and the CLI that runs it (the `tree: decide-tree` task: a plain
   CLI, ADR 0003) need only Python 3.13.

## Alternatives

- **pgmpy** (1.1.2). Rejected. A search of its installed source found no value of information, no EVPI, no influence
  diagram and no decision node: its only two hits for those words are a docstring and a bibliography line. It models
  probabilities (`TabularCPD` wants a numeric 2-D table), which ADRs 0001, 0013 and 0014 rule out as input. It brings 12
  runtime dependencies (numpy, scipy, pandas, scikit-learn, statsmodels, huggingface_hub among them): 35 distributions,
  263 MB, and `import pgmpy.models` took about 3 s against 0.26 s for networkx.
- **pyAgrum** (3.5.1). Rejected. It has what pgmpy lacks, an `InfluenceDiagram` with decision, chance and utility nodes,
  but its tables are numbers (the utility and chance tables start as zeros to fill) and it solves by maximum expected
  utility, the numbers the person does not give. Its Python source has no value-of-information term (the compiled core
  was not searched). 19 distributions, 211 MB, needs matplotlib, licence LGPL-3.0-or-later OR MIT.
- **treelib** (1.8.0, depends on `six`). Not added. It drew and serialised the painter tree, but `show()` and
  `to_dict()` sort siblings alphabetically unless told `sorting=False` / `sort=False` (the spike printed `no` before
  `yes` and `over` before `within`), which breaks the order rule if one call forgets. A node has one parent
  (`move_node` moves it; there is no second edge), so the tie of ADR 0014 decision 6 has no place. It has a `from_map`
  constructor (from a child-to-parent dict; not tried) and writes DOT (`to_graphviz`; not tried), which a dict, `json`
  and the hand-written DOT of decision 4 do without its sort default.
- **networkx** (3.7, no runtime dependencies, 8 MB). Not added now; the best of the four. It held the tree with node
  attributes, drew it as text with `write_network_text` (insertion order kept), round-tripped it as nested JSON
  (`tree_data`, `tree_graph`), said whether it is still a tree (`is_arborescence`) and, with a tie edge added, still a
  DAG. Each of those is a few lines of the file's code or something rich or `graphlib` already does. It draws no picture
  alone: pydot, pygraphviz and matplotlib, which its drawing functions need, did not come with it. It is the library to
  add if ties between nodes become common or a partial order is closed (Revisit when).
- **graphviz** (the package, 0.21, no dependencies). Not added now, see decision 4. It writes DOT without `dot` and
  draws with it (SVG 9.5 kB and PNG 50 kB for the painter tree), and quotes awkward labels correctly.
- **rich and Textual's `Tree`.** The first choice for text. The widget also expands and collapses, so a screen that
  shows the tree could use it; whether there is such a screen is for the graphs task. Same markup rule (decision 5).
- **Hand-written DOT** (decision 4): taken as the way to a picture, if the graphs ADR wants one.
- **dot's terminal formats.** The `dot` here lists `kitty`, `vt` and `vt-24bit`. `-Tvt` on a three-node graph wrote
  237,432 bytes of coloured half-block characters (41,886 escape sequences). It is a bitmap, not text, and how it looks
  in a pane was not examined: a fact for the graphs task, not a pick.
- **anytree and pydot.** The same jobs as treelib and graphviz; installed or read from PyPI only, not spiked, and not
  needed, so not weighed further.
- **Nothing and no tree at all** is ADR 0013's alternative, not this one's.

## Consequences

- The engine and its tests are the project's to keep: about 50 lines, and a closure of the person's partial order if it
  comes to that. No dependency to track, no licence to read, and a public install stays `uv sync`.
- **A tree and the engine's table are two shapes of one thing, and the file task chooses between them.** The tree
  repeats an unknown shared by two options (the painter's landlord question appears under both) and leaves out the
  ones that cannot matter on a branch (the quote under "the landlord says no"). The table has each unknown once and
  repeats an outcome across answers that change nothing (two "old colour stays" cells for hiring). Whether the file
  holds the table and the tree is drawn from it, or holds the tree and the table is derived, is not decided here; the
  libraries do not settle it either, since none has the table.
- A drawing needs `dot` only if the graphs ADR picks a picture, and then it has to fall back to text. The open task
  `skill: install` is where the reader's `dot` would be said.
- `rich.text.Text` is the one way a label reaches a Tree (decision 5): a test should carry a label with `[e]` in it, as
  ADR 0006's did.
- This ADR adds no task: its follow-ups are `tree: file`, `tree: decide-tree` and `tree: graph`, and the graphs
  evaluation, which are already in `TODO.md`.

## Revisit when

- Use shows many tie edges (proxies, sources) or joins, or the code that walks a tree outgrows a screenful: add
  networkx, which already held the tree, drew it as text and found the DAG.
- The engine closes the person's partial order (ADR 0014 decision 7): `nx.transitive_closure` and `nx.condensation`
  against the closure written by hand. The weight of networkx is 8 MB and no dependencies.
- The graphs ADR picks a picture and the hand-written DOT writer grows past a screenful, or its quoting fails on a
  label: add the `graphviz` package (it is small and needs no dependency of its own), and keep the text fallback.
- A person gives probabilities and payoffs of their own and an EVPI is to be shown beside the ordinal verdicts (ADRs
  0013 and 0014, Revisit when): the arithmetic on a small table is a few lines in the standard library too, so pgmpy or
  pyAgrum would have to earn their 200-odd MB by something beyond it.

## Evidence

- PyPI JSON API (`pypi.org/pypi/<name>/json`), fetched 2026-12-14 by a throwaway script:

  | package | version | released | licence | runtime dependencies |
  | --- | --- | --- | --- | --- |
  | treelib | 1.8.0 | 2025-06-29 | Apache-2.0 | 1 (`six`) |
  | networkx | 3.7 | 2026-09-21 | BSD-3-Clause | 0 |
  | graphviz | 0.21 | 2025-06-15 | MIT | 0 |
  | pgmpy | 1.1.2 | 2026-04-30 | MIT | 12 |
  | pyAgrum | 3.5.1 | 2026-12-11 | LGPL-3.0-or-later OR MIT | 4 (numpy, matplotlib, pydot, scikit-learn) |
  | rich | 15.0.0 | 2026-04-12 | MIT | 2 |
  | textual | 8.2.8 | 2026-06-30 | MIT | 6 |

  All accept Python 3.13 (their `requires_python` ranges include it); the spikes ran on 3.13.5. Release dates are the
  only maintenance evidence looked at; issue trackers were not.
- Install weight: one clean venv per package in `/tmp` (`uv venv --python 3.13`, `uv pip install`, uv 0.13.15), counted
  as `*.dist-info` folders and `du` of `site-packages`: treelib 2 distributions, under 1 MB; networkx 1, 8 MB; graphviz
  1, under 1 MB; pgmpy 35, 263 MB; pyAgrum 19, 211 MB; textual with rich 9, 11 MB. Import time, three runs each:
  `import networkx` 0.25 to 0.27 s, `import pgmpy.models` 2.9, 3.0 and 4.6 s, an empty interpreter 0.03 s.
- Source searches in the installed packages, case-insensitive, line by line: pgmpy 1.1.2, 458 Python files outside
  tests, for `EVPI`, "value of information", "influence diagram", `InfluenceDiagram`, `DecisionNode` and "utility":
  0, 0, 1, 0, 0 and 1 hits, the two being a bibliography line of an example model and a docstring ("A utility function
  to return samples"). With its 138 test files the last count is 2: a test fixture of the XMLBIF file format (a
  variable type `nature|decision|utility`), so the format names the types and no class for them turned up. pyAgrum
  3.5.1, over its Python files, for `evpi`, "value of information" and "expected value of perfect": 0 hits each
  (`MEU`: 7). pyAgrum's `InfluenceDiagram` exists and its tables were numeric (zeros) when made.
- Spikes, throwaway scripts in `/tmp/decide-libs-eval` (not in this repo, not kept), one shared made-up example, ADR
  0013's painter (options *hire* and *do it myself*; unknowns "the landlord allows a new colour" and "the quote is
  within budget", which only hiring has; the person's order *painted by the painter within budget, painted by me,
  painted by the painter over budget, old colour stays*), as a table and as a 17-node tree:
  - Engine, standard library: 48 lines (without blanks, comments and the demo). Landlord verdict *zero*, quote verdict
    *positive*, ranking: the quote only; the stop test false at the start, true after "within budget" and true after
    "the landlord says no". These match ADR 0013 decision 5's two cases.
  - treelib: tree built, `show` and `to_dict` printed it; default order alphabetical, `sorting=False` and `sort=False`
    keep insertion order; `from_map` ("takes a dict with child:parent") and `to_graphviz` exist, not called; a second
    parent is impossible (`move_node` moves).
  - networkx: `is_arborescence` true; `write_network_text(g, with_labels="label")` printed the tree in insertion order;
    `tree_data` and `tree_graph` round-tripped the attributes; with one tie edge added `is_arborescence` was false and
    the graph still a DAG; `transitive_closure` of the person's 4-outcome chain had 6 of 6 edges; a reversed edge made
    `is_directed_acyclic_graph` false. The same cycle and the same order came from `graphlib` (`CycleError`). None of
    pydot, pygraphviz or matplotlib was in the venv.
  - graphviz package, with `dot` 16.1.2 on the `PATH`: DOT of 36 lines, SVG 9,528 bytes and PNG 50,327 bytes; a label
    of `press [e] to "edit"`, a newline, `<b>go</b> {now} | here` was quoted and accepted by `dot`; with the `PATH`
    emptied, `ExecutableNotFound`, while `.source` still held the text.
  - Hand-written DOT, standard library: 19 lines for the quoting, the writer and the call to `dot` with a message when
    it is missing; SVG 9,490 bytes; a label with quotes, brackets, angle brackets, a backslash, a newline and `é` was
    accepted.
  - rich 15.0.0 and Textual 8.2.8: `rich.tree.Tree` printed the tree in insertion order, longest line 39 at width 40; a
    `str` label with `[e]` and `[b]` lost them, a `Text` label kept them; Textual's `Tree.process_label` did the same
    for `str` and `Text`; `add`, `add_leaf` and `expand_all` exist on its nodes.
  - `dot -T` lists, besides svg, png, pdf, webp and json, the formats `kitty`, `vt`, `vt-24bit` and `vt-4up`; `-Tvt`
    wrote 237,432 bytes for `a->b; a->c`.
- This repo, read for the claims above: ADR 0001 decision 4; ADR 0003; ADR 0006; ADR 0013 (decisions 3, 5, 7 and 9);
  ADR 0014 (decisions 2 to 4, 6, 7 and 9); `uv.lock` for the rich and Textual versions; `SKILL.md` rule 2.
- Not done: no real decision was used, and the skill's trial decision was not (its replay is its own task, and the repo
  is public). The engine spike takes a total order and independent unknowns; the partial order and the proxy tie were
  not run. No drawing was looked at by eye, only produced and measured, and Textual's `Tree` was checked for label
  handling only, not mounted in a screen. anytree and pydot were not spiked; pyAgrum's compiled core and pgmpy's
  documentation were not searched, only their Python source. Import times are from three runs on one laptop, a
  direction and not a benchmark.
