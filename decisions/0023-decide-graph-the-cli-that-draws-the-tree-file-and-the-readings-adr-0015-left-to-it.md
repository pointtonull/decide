# 0023: `decide-graph`, the plain CLI that draws the tree file: what it prints, and the readings ADR 0015 left to the code

Date: 2026-12-14. Status: implemented and tested (`decide-graph`); the design it implements is the proposed ADR 0015, and
the readings below are mine, open to change. Built in `src/decide/graph.py`, tested in `tests/test_graph.py` (42 tests,
the painters example of ADR 0019 as a fixture); no skill text changed (its task is added). Follows ADR 0015 (decisions 1
to 5, 7 and 8), ADR 0022 (the engine it reads: `evaluate`), ADR 0020 (the order questions ADR 0015 was written before)
and ADR 0021 (the errand out). TODO task: `tree: graph: draw the tree and each open unknown's verdict for the person, in
the format the graphs ADR picks`.

## Context

ADR 0015 picked the format: a text outline of where things stand, and an outcomes tree for checking. It was written
before ADRs 0019 to 0022, so it says nothing of the order questions (ADR 0020), of an errand that is out (ADR 0021), of
the contradictions and gaps the engine reports (ADR 0022 decision 9) or of what the CLI is called. Writing the code
needed each settled, and the code is the only place they would otherwise live. This ADR records them, so a later reader
can change one on purpose.

## Decision

1. **`decide-graph [TREE] [--view outline|outcomes] [--only ID]`** is a plain CLI (ADR 0003: the tree file as a path or
   `-` for stdin). It prints the drawing to stdout and has no `--output`: the text goes into the reply or the record as
   it is, and the skill writes nothing inside it (ADR 0015 decision 1). Exit 0 drawn, 2 the tree file is unusable or
   `--only` names nothing (the message names the row, or lists the ids). It opens no pane and stores nothing. A separate
   command, so the JSON contract of `decide-tree` (ADR 0022) is untouched. Standard library only, plain `print`, no rich:
   a label is never read as markup (ADR 0016).
2. **The outline (the default) has ADR 0015's sections**: the header, `answered`, the stop line, then `open, in the order
   they would be asked` (`open, none worth asking` at the stop). Answers come in the order the facts were said (the step
   of the first fact about each unknown), each with who said it: `you`, or a look-up's source. An unknown the facts only
   narrow (a `not` fact that leaves two answers) is both answered, as `→ not z`, and open, with the answer ruled out left
   off its lines.
3. **The line under each answer**: `best: X`, `tied: X, Y` (every option left is best), `not settled: X, Y`, or `no
   option stands`. An option ruled out is left out of these lines, as ADR 0015 decision 3 says, and the code filters it
   because the engine judges each answer over every option. The options keep the order the person gave them: nothing
   is re-sorted by who is best.
4. **The order questions are one line, where the ranking puts them.** ADR 0020 ranks placements and pairs in the same
   list as the unknowns, and ADR 0015 draws unknowns only. A run of consecutive order questions in that list is drawn as
   one line with no mark (marks are on unknowns only, ADR 0015 decision 4): `4 questions about the order of the
   outcomes`. Where it falls matters: the order questions are undetermined, so they rank above an unknown that is not
   worth asking, and at 115 lines of the painters file the question that is next is one of them (ADR 0022
   Consequences). A line at the end, which the first draft had, claimed they come after `landlord` and hid the next
   question. They are not drawn as questions: a placement or a pair has no answers worth a line each, and the skill asks
   them from `decide-tree`.
5. **An errand that is out reads `(errand out)` after its words** (ADR 0021 decision 3). It keeps its place in the list:
   the engine skips it as `next`, the picture says what it is.
6. **The header** is the decision, `options:` (the ones in play), `dropped: X (q3)` for an option the person dropped
   and the step that dropped it, and `ruled out: X (Y is never worse and sometimes better)`. ADR 0015's second example
   says "better in one case", a count the engine does not give; the wording says what the engine knows.
7. **`check:` lines**: `gaps: N (cases where an option has no outcome, so it cannot win there)`, and one line for each
   thing the person said that cannot all hold (`statements disagree: 'a', 'b'`; `placed both ways`; `cycle`), with the
   outcomes in their words (ADR 0022 decision 9). After everything, so the outline reads as before when the file is
   consistent.
8. **The outcomes view** (`--view outcomes`) has the options at the root, the unknowns under each and the outcome in the
   person's words at each leaf; an answered unknown has the one branch given, marked with who said it. Each option's cells
   split on the unknown the most undecided live cells mention (the first in the file on a tie); a split whose branches
   all lead to the same outcome is no split; a state no cell covers is a leaf, `no outcome yet (a gap)`. A branch's note
   in words (ADR 0013 decision 3) follows everything else on its line as `note: ...`. It reads only the cells, so it
   draws a table past the 5000 states `decide-tree` refuses (ADR 0022 decision 10). It draws every option in play,
   ruled-out ones included, and no verdict: what a ruled-out option leads to is what shows why it is ruled out. Not
   drawn: the links between unknowns, the person's order, the worst cases.
9. **The cut draws nothing and names the parts.** Past 35 lines (ADR 0015 decision 3), without `--only`, the output is
   `the outcomes: N lines, too long to draw at once. Draw one part`, then one `--only ID: name (N lines)` for each option
   and each unknown. `--only ID` draws the part under that option, or the unknown at the root with each option under each
   of its answers, and says `cut to the part under: ...`. ADR 0015 leaves "how" to the implementation, and the tool does
   not pick the part: a part picked for the person would lean toward an option or an unknown. A part is drawn whole when
   asked for, so it can itself pass 35 lines.

## Alternatives

- **Add the drawing to `decide-tree`'s JSON.** The skill would then have to render it, and a block the model has written
  is the model's picture, not the tree's (ADR 0015 decision 1).
- **Draw the order questions as questions, with a verdict line under each answer.** Four placements and a pair would
  bury the unknowns, and ADR 0020's own text treats them as a different kind of question.
- **One "also open" line at the end.** Built first and rejected on review: it put the order questions after `landlord`.
- **Cut the outcomes view by itself, to the first option or the first unknown.** Choosing the part leans; listing the
  parts does not.
- **A `--output` file.** The text is read in the reply and pasted into the record; a file is another copy to go stale.

## Consequences

- **The skill text does not name the command yet** (ADR 0015 decision 9); a task is added. When the output is the "too
  long" notice, the skill must run again with `--only`, or it pastes a list of ids to the person. *(2026-12-20: the skill
  names it and does so, ADR 0007 decision 24.)*
- **ADR 0015 decision 7's line counts (16, 22 and 28 at 4, 6 and 8 unknowns) gain one line for each run of order
  questions.**
- **The outline can say an unknown is both answered and open** (decision 2); a person may read that as a contradiction.
- The drawing is derived each time from `evaluate`, so an edit to the tree file shows in the next one, and a change to
  the engine's verdicts changes the picture with no edit here.

## Revisit when

- A person says the order-question line hides which one is next: draw that one as a question.
- The outcomes view is cut so often that asking part by part is slow: draw a part deeper, or the part the person was
  just asking about.
- A terminal draws the box characters wide and breaks a branch (ADR 0015 decision 5): an ASCII fallback.
- ADR 0015's other readings change (the marks, the 35 lines).

## Evidence

- **The painters example of ADR 0019, cut at 98, 110, 115 and 127 lines** (`tests/data/painters.toml`; one golden
  string each). At 110 it is ADR 0015's first example, the quote worth asking and the landlord not, with the one order
  line between them; at 127 it is the second example, with the ruled-out wording of decision 6. At 98 the two unknowns
  are `◐` and the order line sits between them and the landlord; at 115 the quote reads `(errand out)` and the order
  line, where the next question is, sits before the landlord.
- **Each reading has a test**: a look-up source and the order the answers come in; a `not` fact; three options none best;
  a dropped option, in both views; a gap and a contradiction; a label with `[e]` drawn as written; a gap leaf, the
  redundant split, the notes, the split on the most mentioned unknown; the cut, `--only` by option and by unknown, and
  an unknown `--only`; the command on a path, on stdin, with a terminal for stdin, on a bad file and as `python -m`.
- **The review caught the order line at the end** (decision 4) and `(1 lines)`; both are fixed and tested.
- The whole suite and `ruff check` pass, and `ruff format --check` is clean. `uv run decide-graph
  tests/data/painters.toml` prints the stop example, and the same command on a cut file piped in prints the others.
- **Not done, and what limits the result.** No skill text changed and no real decision was drawn, so the picture is
  checked against ADR 0015's examples and by hand, not against a person. The 35-line limit and the split rule of the
  outcomes view (the most mentioned unknown) are guesses.
