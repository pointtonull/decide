# 0028: a decision tree is SilverDecisions' (decision, chance and terminal nodes, probabilities, payoffs, a roll-back); the tree layer built on the opposite premise is removed

Date: 2026-12-29. Status: accepted by the author (the three answers in Evidence); the removal is done in the same change,
the new tree is not built. TODO task: `almost all is wrong: Check https://github.com/SilverDecisions/SilverDecisions/wiki
...`. Amends ADR 0001 decision 4 and removes what rested on it.

## Context

Every "tree" task since 2026-12-14 used the word for something the author did not mean. The author's correction, with
the model they meant, is SilverDecisions (https://github.com/SilverDecisions/SilverDecisions/wiki). What its wiki
describes (read 2026-12-29 through a fetch agent, see Evidence):

- **Three node types.** A *decision node* (square): the decision maker picks one outgoing edge. A *chance node*
  (circle): each outgoing edge is an event, drawn with a probability; the probabilities of one chance node sum to 1, and
  an edge left as `#` takes an equal share of what the others leave. A *terminal node* (triangle): the end of a path.
  The first node is a decision node. A tree only splits: no paths join.
- **Numbers on the edges.** An edge carries a label (the action or event), a payoff (a profit or a loss, so a cost is a
  negative payoff), and, from a chance node, a probability. Both may be arithmetic expressions, and from v0.6 they may
  use variables.
- **A roll-back by a rule.** A decision node takes the best child under the rule, a chance node the probability-weighted
  average of its children (for expected value). The rules are expected-value `max` (the default) and `min`, and the
  worst-case and best-case ones (`maxi-min`, `maxi-max`, `mini-max`, `mini-min`). The result is each node's value, the
  optimal path, and at each terminal node the aggregate payoff of its path and the probability of reaching it.
- **Policies and sensitivity analysis.** A *policy* is one combination of choices across all the decision nodes.
  Sensitivity analysis compares policies while the global variables change: N-way (a grid of values, a table of which
  policy wins where), probabilistic (draws from a distribution, giving each policy's expected value and the probability
  that it is optimal), a *tornado diagram* and a *spider plot* (one variable at a time, how much the best policy's payoff
  moves).
- **Two criteria** (since v0.8): effect against cost, with a trade-off weight, a league table, dominated strategies and
  ICERs. **Flipping** a probability-only subtree reverses its order of conditioning by Bayes' formula.
- **A file.** JSON with a `data.trees` list of root nodes; a node has a `type`, `childEdges`, a name and optional code and
  scope; an edge has a name, `payoff` and `probability`. The wiki's developer's guide names the keys but gives no
  complete file; the nesting of payoffs and probabilities was read from real files on 2026-12-31 (ADR 0031).

What was built instead, and why it was wrong:

- ADR 0001 decision 4 said the skill's rules are "decision theory applied qualitatively (no invented numbers)". ADR 0013
  took that to mean a tree with **no probabilities and no payoffs, "never as a solver"**: no expected value, no
  roll-back. ADR 0014 then ranked the next question from the person's order alone, ADR 0018 rejected SilverDecisions on
  its own test 1 ("no numbers as input"), and ADRs 0015 to 0026 built a tree file, `decide-tree`, `decide-graph` and the
  skill's use of them on that premise.
- It is therefore not a tree that is slightly off. It is the decision tree with its numbers, its roll-back and its
  analyses taken out, and a ranking of questions built to make up for them. The word "invented" in decision 4 was read as
  "not given as an exact number by the person", and the person can give or confirm a number.

## Decision

1. **"Decision tree" in this project means SilverDecisions' model**, as in Context: decision, chance and terminal
   nodes; probabilities and payoffs on the edges; a roll-back by a rule, expected value `max` by default; policies;
   sensitivity analysis. A classification tree (machine learning) is still not meant.
2. **The numbers come progressively, from the person and from look-ups, and are never made up** (this amends ADR 0001
   decision 4 and SKILL.md's "No numbers the person did not give"):
   - A first tree takes a **crude estimate** for each probability and payoff.
   - A number is then improved by a **reference-class estimate** (what happened in comparable cases), looked up with its
     source and sample size (SKILL.md rule 3) and shown as a looked-up estimate. It is a starting point the person
     confirms or changes; none is used until they do.
   - Only after that, and only where the **value of information** justifies it, is a number dug into further: the
     interval around it is worth shrinking when the best policy could change inside it. A more precise estimate can often
     be had **as a sub-tree** (the node's number becomes the roll-back of a tree of its own).
   - The value of information is now the ordinary numeric one: what the rolled-back tree says the decision gains from
     knowing a number exactly. Sensitivity analysis (tornado, spider) is how to find which numbers matter. This replaces
     ADR 0014's ordinal ranking.
3. **What is removed** (the tree layer and what only it used): `src/decide/treefile.py`, `tree.py` (`decide-tree`),
   `graph.py` (`decide-graph`); their tests (`test_treefile.py`, `test_tree.py`, `test_graph.py`) and the two skill tests
   that read the tree file's rows (`test_skill.py`, `test_skill_rank.py`); `tests/data/painters.toml`; the
   `decide-tree` and `decide-graph` entry points; SKILL.md's "The tree file" section and every clause that sends the
   model to a tree file, `decide-tree` or `decide-graph`; the README and `CLAUDE.md` paragraphs about them; and the
   ADRs that only described them: **0013 to 0023 and 0026** (git has them: commit `94616e1` is the last that holds
   them). Decisions 15, 16, 17, 21, 24, 25 and 27 of ADR 0007 are removed, decision 26 (where the record goes) is
   rewritten for a skill with no tree file, and the parts of ADRs 0007, 0024 and 0027 that describe the tree file,
   `decide-tree` or `decide-graph` are cut the same way. ADR 0025 is rewritten down to the two findings that do not
   depend on the tree. The numbers of removed decisions and findings are not reused: a gap in a list says it was
   removed here.
4. **What is kept**: the screens (`decide-yesno`, `decide-choose`, `decide-bisect` in both modes, `decide-rank`), the
   opener `decide-open`, `common.py` and their tests (ADRs 0002 to 0012 and 0027); the skill's rules: one question per
   turn, no recommendation until asked, facts looked up and judgments asked, never answering for the person, "give me
   options" as a look-up, the line that says a screen is opening, the written decision record. The question about where
   the record goes moves from the interview's first turn to the Ending, since with no tree file the record is the only
   file (ADR 0007 decision 26). The two no-tree habits the tree file used to carry stay as bullets of "Choosing the next
   question": a fact they do not know is looked up or named as theirs to fetch, and a look-up that stays silent leaves
   the point open and says who could answer. The skill goes on working without a tree, as it did before the tree file:
   the next question is the one whose answer could change the choice. Those parts of its text that spoke of the ordinal counting
   ("the fewest options standing in its worst answer", "no cheap filters first") stay until the rebuilt tree replaces
   them; they are not a tree.
5. **The new tree is a separate step and is not designed here.** What this ADR fixes is the meaning of the word and the
   rule for numbers. The next iteration is only two tasks: read a real SilverDecisions file, then decide whether our
   own small roll-back engine or SilverDecisions' file format is the better start (Consequences).

## Consequences

- **The skill has no tree** until the rebuild. It keeps no state file between turns, so a long decision relies on the
  conversation again, which is where ADR 0007 started. That cost is accepted: the file it replaced answered a question
  the author was not asking.
- **SKILL.md still says "No numbers the person did not give. No invented probabilities or scores."** That is decision 2's
  predecessor and it stays only because the skill has nowhere to put a number yet. The rebuild must rewrite that line
  to decision 2, in the same change that adds the first numeric tree.
- **A private decision's tree file kept outside this repo** (ADR 0025's trial) has no reader now. Its options and
  unknowns are not migrated; they are the person's to restate in the new tree. This repo records nothing about it.
- **Using SilverDecisions itself is a real option**, which ADR 0018 closed on a wrong test: it is LGPL-3.0, a browser
  app with an in-browser engine (not a library or a CLI), and the wiki says a tree can be loaded from a JSON URL
  (`?LOAD_SD_TREE_JSON=`). If the skill writes its JSON, the person opens the tree there and gets the roll-back, the
  policies, the tornado and the probabilistic analysis with no engine of ours (the lazy order of `~/CLAUDE.md`). Against
  it: no reading of the result back into a terminal, and the bounds of a browser tool in a repo whose screens are terminal
  ones. The choice is a task, to be made after a real file is read.
- **Fewer tests.** The suite goes from 635 tests to 408, the screens' own and the opener's (Evidence), and the pty tests
  of the removed layer go with it.
- **A look-ahead and a background screen go with the tree.** ADR 0026 (the next question made ready while a screen is
  open) answered the author's ask for a more responsive flow and is deleted with the tree it needed. The ask stands as a
  goal of the rebuilt tree: a roll-back is cheap enough to be recomputed while a screen is open.
- **The place of the record is asked at the Ending**, not at the first question, since the file that made it urgent is
  gone. The check on a remote is the same; a private decision's words now sit nowhere in the working folder until the
  person has said where the record goes.
- **The public history still shows the old tree.** It is a record of what was tried; nothing links to it from the docs.

## Revisit when

- **A real SilverDecisions JSON file is read** (the repo's `examples/`): the nesting of payoffs and probabilities, whether
  they are strings or evaluated numbers, and what `computed` holds decide whether writing the format is cheap. **Done
  2026-12-31, ADR 0031** (the repo has no `examples/`; the files are in `demo/data/` and `test/trees/`).
- **The first numeric tree is used on a real decision**: check that a crude estimate is not mistaken for a result by the
  person, and that "confirm the looked-up estimate" is one question and not a chore.
- **The value of information needs a number the tree has not got** (a probability of an answer, a cost of asking): then
  decision 2's rule for it is incomplete.
- **A person has no number to give for a probability or a payoff** and a look-up finds none: then a range, or an
  ordinal-only reading, is the question again. Not before one has met it.

## Evidence

- **The wiki**, https://github.com/SilverDecisions/SilverDecisions/wiki, read 2026-12-29 through a fetch agent
  (not first-hand): Home; 1 Decision tree model; 2 Create your first decision tree; 3 Actions; 4 Application settings; 5
  Usage tricks and known issues; 6 Working with variables; 7 Sensitivity analysis; 8 Multiple criteria decision
  analysis; Documentation; Developer's guide (the JSON keys); Gallery; Community; SilverDecisions in SPOD. Not read: the
  example JSON files and images the pages link to. The wiki does not write the roll-back as an equation: that a terminal
  node's payoff is the sum along its path is the agent's inference from "aggregate payoff of the whole path"
  (ADR 0031 confirms it from a real file's `computed`).
- **The author's three answers, 2026-12-29** (a form, after ADR 0001 to 0027 and the wiki were laid out): remove the
  tree layer only and keep the screens; numbers as "looked-up estimates as a starting point", with the note "progressive
  as the tree matures, and only when VOI justifies it; we start with a crude estimate; then a RCF estimate; then we dig
  deeper if the confidence interval is worth shrinking. e.g.: lots of times, a more precise estimate can be achieved
  with a sub-tree"; delete the old ADRs, with the note "keeping old documentation may confuse simple models".
- **ADR 0013 decisions 1 and 3** and **ADR 0018 decision 2's table** (deleted by this change; git has them, commit
  `94616e1`) for the premise and the rejection of SilverDecisions at its test 1.
- **Checks after the removal, 2026-12-29:** `uv tool install --editable .` installed 5 executables (`decide-bisect`,
  `decide-choose`, `decide-open`, `decide-rank`, `decide-yesno`), and `command -v decide-tree decide-graph` finds
  neither. `uv run pytest -q`: 408 passed in 2 min 22 s (635 collected before). `uv run ruff check .`: all checks
  passed; `uv run ruff format --check .`: 12 files already formatted. A search of README, `CLAUDE.md`, `pyproject.toml`,
  `src/`, `tests/` and `skills/` for `decide-tree`, `decide-graph`, `treefile`, `tree file`, `painters` and `.tree.toml`
  finds none; in `decisions/` only this ADR and the notes that say what was removed name them, and no remaining ADR
  points at a deleted one as a source. Not done: no model was run on the new SKILL.md, so the folded bullets and the
  place-asked-at-the-ending rule are text that no run has followed.
