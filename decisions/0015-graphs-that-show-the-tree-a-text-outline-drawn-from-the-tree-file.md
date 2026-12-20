# 0015: the graphs that show the tree: a text outline in the chat reply, drawn from the tree file, with marks that carry words and no number

Date: 2026-12-14. Status: proposed; an evaluation that was written with nothing built. Built later the same day as
`decide-graph` (ADR 0023 records the readings the code settled: the order questions, the errand out, the ruled-out
wording and the cut); the skill text was not changed then, and names the command since 2026-12-20 (ADR 0007 decision
24). Follows ADR 0013
(decisions 4, 6, 7, 8 and 9: what the tree is, that the person can see and correct it, and that its picture is another
task's), ADR 0014 (decisions 1, 3, 4 and 8: the three verdicts, the ranking, and that the skill says why) and ADR 0011
(no pane unless the person's setup gives one). TODO task: `tree: evaluate: graphs that help the person read the tree
(answers so far, value of information per open node), pick the format in an ADR`.

## Context

ADR 0013 made the tree a record and a check, ADR 0014 gave each open unknown a verdict. Neither says what the person
sees. The two things the task names: the answers so far, and the value of information of each open unknown, which ADR
0014 fixed as one of three words (zero, positive, undetermined) and an order of asking, never a number.

What already fixes the format:

- **No number to draw** (ADR 0014 decision 1, ADR 0001 decision 4). A bar, a length, a thickness or a heat would invent
  a magnitude. The tornado diagram, the usual picture of how much each unknown matters, "needs estimates for what the
  low, base, and high outcomes would be" for each one (Wikipedia, Tornado diagram), which the person does not give. The
  dataviz skill's first question, "is it even a chart", is answered the same way: the data is a verdict and an order.
- **Nothing leans** (SKILL.md rule 2, ADR 0013 decision 4). Options go in the order the person gave, and nothing
  (colour, weight, position) says one is better. Whatever is shown about an option is a statement about the person's
  own order of outcomes.
- **The turn has a shape** (SKILL.md rule 1 and "Choosing the next question"): the question is the last thing in the
  reply and between questions there is at most one line. So a graph cannot ride along on every turn.
- **No pane by default** (ADR 0011 consequences). The screens need `DECIDE_SPLIT`, which is the person's terminal setup
  and ships nowhere here. A new user is in the chat, and the repo is public, so nothing may depend on one terminal's
  image protocol, one font or one colour scheme.
- **The tree is the skill's belief** (ADR 0013 decision 6). The person has to be able to see what a verdict rests on, so
  that they can correct the tree: the outcomes in their own words, not only the conclusions.

What was open: the medium, what is drawn, when it is shown and who draws it. The format of the tree file and the
libraries are other tasks' (ADR 0013 decision 9, and a sibling task on libraries), so this ADR says what must be
drawn, not how a program gets there.

## Decision

1. **A graph is a rendering of the tree file and has no state of its own.** A plain CLI reads the file and prints text
   (ADR 0001 decision 1: file in, result out, nothing opens). The verdicts and who is best under each answer are derived
   each time, never stored, so there is no second copy to go stale, and the person's edit of the tree (ADR 0013
   decision 6) shows in the next drawing. The skill puts the printed text in its reply as it is, in a fenced block, and
   writes nothing inside the block: a block the model has changed is the model's picture, not the tree's.
2. **The medium is monospace text with box-drawing connectors, in the chat reply.** It works in the no-pane case, needs
   no program on the person's side, and no colour: meaning is in the words and marks (decision 4). The same text goes
   into the written record (decision 6), where it reads raw in any editor and on any forge. One format, two places, one
   renderer.
3. **Two views, from the same table. The first is the default.**

   *Where we stand*: the answers so far, then each open unknown with its verdict and, under each of its answers, who is
   best. Made-up example, the painters of ADR 0013 with a third unknown, after one answer:

   ```
   Repaint the room: do it myself or hire a painter?
   options: do it myself, hire a painter

   answered
     ■ is the weekend free to paint? → free  (you)

   open, in the order they would be asked
     ● is the painter's quote within budget?  worth asking
         ├─ within → best: hire a painter
         └─ over → best: do it myself
     ○ does the landlord allow a new colour?  not worth asking
         ├─ yes → not settled: do it myself, hire a painter
         └─ no → tied: do it myself, hire a painter
   ```

   - Header: the decision, the options in rule 2's order, and any option ruled out by dominance with its reason, so the
     person can veto it (ADR 0013 decision 4). An option ruled out is left out of the lines and verdicts below, as the
     skill has dropped it, so no line names it.
   - Answered: the question, the answer in the person's word, and who said it: `(you)`, or the source for a fact looked
     up (ADR 0013 decision 6).
   - Open: in the order they would be asked (ADR 0014 decisions 4 and 5, ties in the order named), the ones worth
     nothing last. Under each answer one line: `best: X`, `tied: X, Y` (the same outcome in every case left) or `not
     settled: X, Y` (neither is ruled out). This is ADR 0014 decision 8's "if X, hiring is best; if not, doing it
     yourself is" written out for every answer. The `●` can be read off the lines: no option is named under every
     answer. The other two marks come from the zero test of ADR 0014 decision 3, which the lines show only in part, so
     the verdict words are what the person reads them by.
   - Stopped: one line, `stop: no answer left would change the pick`, which says no side, as SKILL.md's Stopping says.
     The unknowns still open are listed under `open, none worth asking`. Example after the last answer:

   ```
   options: do it myself, hire a painter
   ruled out: do it myself (hire a painter is never worse, and better in one case)

   answered
     ■ is the weekend free to paint? → free  (you)
     ■ is the painter's quote within budget? → within  (you)

   stop: no answer left would change the pick

   open, none worth asking
     ○ does the landlord allow a new colour?  not worth asking
         ├─ yes → best: hire a painter
         └─ no → best: hire a painter
   ```

   *The outcomes*: the tree in the textbook order, the options at the root, the unknowns under each, and the outcome in
   the person's own words at each leaf. An answered unknown has the one branch given, marked `(you)`. It shows no
   verdict. It is what the verdicts rest on, so it is for checking and correcting the tree: shown when the person
   asks, or says a branch is wrong. It grows as a product (decision 7's numbers), so past about 35 lines (four open
   unknowns in the check) it is cut to the sub-tree under one unknown or option and says which; how is for the
   implementation.
4. **Marks: `●` worth asking, `◐` the order does not say, `○` not worth asking, `■` answered.** The three verdict
   marks fill in steps, so the order reads without colour, and every mark has its words next to it: a mark alone is
   never the statement. They are on unknowns only. Nothing marks an option: no mark, bold, colour, size or position
   says one is better, and the only wording about an option is its name, `ruled out` with its reason, and the line
   under an answer. Colour is not used; where a pane shows the text later, colour may repeat a mark and never replace
   it.
5. **The outline never aligns columns with padding.** The marks and box-drawing characters are "ambiguous width" in
   Unicode, so a terminal set to draw them wide would break a column. The outline indents with spaces and puts two
   spaces between a question and its words, which survive either. The outcomes view lines its connectors up on
   box-drawing prefixes (`│  │  ├─` under `│  ├─`), as every tree printer does, so it assumes they draw narrow. The
   screens already depend on it (`common.py` draws the card with `border: round`). An ASCII fallback is not decided:
   the words carry the verdict, so a fallback loses nothing.
6. **When it is shown.** When the person asks to see where things stand, or why a question is next or was skipped; the
   reply still ends with the one question. Not every turn (rule 1), and not offered by default at the stop, since it
   names the side the stop line does not. In the written record: the outline at the stop goes into the Evidence, after
   the decision is made, so it cannot steer it. The skill says once, when it first names an open unknown, that the
   person can ask to see it; the wording is for the skill text.
7. **The outline grows by the answers, the outcomes by their product.** Three lines per open unknown and four more
   (16, 22 and 28 lines at 4, 6 and 8 unknowns in the check), against 35, 71 and 143 for the outcomes tree. So the first
   view is the default and stays a screen, and the second is cut as decision 3 says.
8. **What the tree file must be able to say, for the graph to say it.** Each unknown: its question, its answers, and
   for an answered one the word given and who gave it; options and the person's order of the outcomes in their words;
   which option each unknown touches; a note on a branch in words (ADR 0013 decision 3); the link to another unknown
   when one is tied to it (ADR 0014 decision 6). What the graph shows beyond that (verdicts, per-answer lines, the
   order, ruled out) is derived. A fact the file cannot hold is not drawn, and the graph does not guess it.
9. **Left to the other tree tasks**: the tree file's format and the first implementation, the library or program that
   computes and prints it (the sibling task on libraries), the replay, and the skill text that names the command, says
   once that the graph can be shown, and pastes it.

## Alternatives

- **A picture from Graphviz, shown in a pane.** Rendered (Evidence): legible, the verdict marks draw, but 2,072 px wide
  at 110 dpi for three unknowns, and it is the outcomes tree in a skin: each shared unknown is repeated under every
  option and every answer above it (the landlord twice, the quote twice, each with its verdict), and it does not say who
  is best under an answer, which is what the verdict needs. It needs the program installed, a pane, and a terminal
  that shows images, all the person's own setup (ADR 0011 decision 9), and it cannot go in the chat. If a tree outgrows
  text, this is where to go (Revisit when).
- **Mermaid in a Markdown fence.** GitHub renders it (GitHub docs, Evidence); a terminal shows the source, which is 26
  to 34 lines of node ids for 13 to 23 lines of text. The chat is where the person reads. As the record's picture it
  would be good on a forge and noise anywhere else, and the person's log may be anywhere. Not rendered here: no
  renderer is installed.
- **A table of option by state** (the person's outcome for each option in each combination of answers, and `best here`).
  It reads as the stop test, but it has a row for every combination (16, 64 and 256 rows at 4, 6 and 8 unknowns), and
  the verdicts have to be read out of it by the person. As drawn, with the open questions in one header cell, it was
  185 columns wide with three unknowns open (154 with two, 115 with one): shorter names would narrow it, the rows
  would not shrink. The per-answer lines of the outline carry its conclusion.
- **The outcomes tree as the only view, with marks on it.** It shows the outcomes, but the person has to work out who is
  best under each answer from the leaves, the reading the outline does for them, and it repeats the shared unknowns. It
  is kept as the second view.
- **A Textual `Tree` widget in a pane** (a `decide-tree` screen). Scrolls and expands, and the dependency is already
  here. It would be the first screen that asks nothing: it blocks a turn to be read, needs `DECIDE_SPLIT`, has no chat
  fallback, returns nothing, and ADR 0013 decision 8 says the tree is not a screen. Not tried.
- **Charts of value: bars, a tornado, a heat map.** Rejected above: there is no number to plot, and a length would
  invent one.
- **An influence diagram.** ADR 0013 gave it to this task. It shows which unknowns depend on which without growing by a
  product, but it shows neither the answers nor the outcomes, which are what the person reads here. A tie between
  unknowns (ADR 0014 decision 6) can be drawn in the outline by nesting. Not drawn; reasoned.
- **The graph on every turn.** Breaks rule 1 and the one line between questions, and it would show the side before the
  stop (decision 6).
- **A new symbol set or colour scale for the verdicts.** Colour fails in the chat and for some eyes, and a scale reads
  as a magnitude. The three fills with words say the order the verdicts have and no more.

## Consequences

- The person can see why a question is next and why another was skipped, what the answers so far settled, and, on
  request, what the verdicts rest on. That is what ADR 0013's consequences and ADR 0014 decision 8 wanted written down.
- The graph says what ADR 0014 measured: the order alone settles about half the cases, so `◐` will be common. It is
  honest, not a defect, and a screen of `◐` reads as "the order does not say, here is the ranking".
- **The pasted block is only as faithful as the copy.** Nothing enforces that the model pastes it unchanged. In a pane
  the tool would show it with no model in between. It is the one place a model could tilt the picture.
- **At the stop the graph names the side.** The per-answer lines and the `ruled out` line say which option is best,
  where SKILL.md's stop line does not. ADR 0013 decision 4's pruning line already does the same before the stop, so the
  graph adds no more than the rules did; but the two sit uneasily in SKILL.md and the skill text will have to decide
  how. Hence decision 6: shown at the stop only on request, and in the record after the decision.
- The ranking is visible and so can be contested, which ADR 0014's consequences wanted. The order within a tie (cost,
  then the order named) is not drawn; two tied unknowns look ordered.
- The first iteration draws no link between unknowns, no subtree under a "depends", no threshold run (n+1 branches, ADR
  0013 decision 2) and no outcome the person has not ordered (ADR 0014 decision 7). Each is a line or a nesting in this
  format, not tried.
- A person who gives probabilities or payoffs of their own is not served by it: see Revisit when.
- ADR 0013 decision 4's worst case is not in the outline. The outcomes view shows every outcome, so each option's worst
  is visible there. A line for it goes in only if use asks for one, as the worst and the best together, so that it does
  not push maximin.
- This ADR changes nothing the person sees, and no task was added for it: `tree: implement` says "a graph for the
  person, as the ADRs decide".

## Revisit when

- The pasted block differs from the tool's output, or a person is seen to be steered by it: have the tool show it in a
  pane (`decide-open -- ...`) and keep the paste for no-pane use.
- The outcomes view often passes 35 lines, or the person wants the whole tree at once: a picture in a pane (what the
  libraries task finds), or an influence diagram.
- The person's decision log is read on GitHub or GitLab, and the person wants a diagram there: Mermaid in the record
  beside the text, never instead of it.
- A person misreads a mark (`○` as "settled", `●` as "important"): change the words, not the marks.
- Use shows `◐` on nearly every screen, so the outline adds little over dominance: keep the stop line and the verdict
  words, drop the per-answer lines.
- A terminal breaks the lines (wide ambiguous characters, no box-drawing): an ASCII fallback.
- A person gives numbers of their own: show them as theirs, and an EVPI beside the marks (ADR 0014), never by default.
- A tree with ties between unknowns, or subtrees under a "depends", is drawn for real and does not read: try the nesting
  again, or the influence diagram.

## Evidence

- A throwaway script of about 350 lines (standard library only, in `/tmp`, not in this repo) built one made-up table
  and drew it five ways: the outline, the table, the outcomes tree, Graphviz (source and PNG) and Mermaid (source).
  The table: options *do it myself* and *hire a painter*; unknowns *does the landlord allow a new colour?* (both
  options), *is the painter's quote within budget?* (hire only) and *is the weekend free to paint?* (do it myself
  only); the person's order of outcomes, best first: painted by the painter within budget, painted by me, painted by
  the painter over budget, old colour stays. The verdicts and the order were computed with ADR 0014's rules
  (options that stand, classes, the zero and positive tests, the ranking by the worst answer's classes and then their
  mean) and agree with a hand check:

  | snapshot | open, in the order they would be asked |
  | --- | --- |
  | nothing answered | quote `◐`, weekend `◐`, landlord `○` |
  | weekend answered `free` | quote `●`, landlord `○` |
  | weekend `free`, quote `within` | landlord `○` (stop; *do it myself* is ruled out) |

  In the first snapshot the quote and the weekend tie on both counts of the ranking (two classes in the worst answer,
  1.5 on average), so the order shown is the order named.
- The drawings of each snapshot (lines, widest line in columns; the PNG is in the next item):

  | drawing | nothing answered | weekend answered | at the stop |
  | --- | --- | --- | --- |
  | outline (view 1) | 13, 65 | 13, 59 | 14, 79 |
  | outcomes tree (view 2) | 23, 53 | 19, 53 | 15, 59 |
  | table | 11, 185 | 7, 154 | 5, 115 |
  | Graphviz source / Mermaid source | 36 and 34 lines | 32 and 30 | 28 and 26 |

  The outline stays under 80 columns once the ruled-out wording was shortened (89 before). Line counts with every
  unknown open, two options each seeing about half the unknowns and two answers each (the counts depend on the shape,
  not on the outcomes), at 4, 6 and 8 unknowns: outline 16, 22, 28 lines; outcomes tree 35, 71, 143; table 19, 67, 259
  (16, 64 and 256 of them rows of the table, one per combination of answers).
  The checks at 2 and 3 unknowns drew a dominant option, so they carry a stop line and are left out.
- Graphviz 16.1.2 rendered the first and second snapshots to PNG, 2,085 by 645 and 2,072 by 515 px at 110 dpi, and the
  second was looked at as a file: legible, the three verdict glyphs draw, shared unknowns repeated. It was monochrome,
  with the verdict in the label, so it survives without colour. It was not shown through `imgcat` or any terminal.
- Unicode East Asian Width of the characters: `● ○ ◐ ■`, the box-drawing set and `→` are Ambiguous; `✓` and `✗` are
  Neutral and are not used.
- GitHub's "Creating diagrams", fetched 2026-12-14: "You can create diagrams in Markdown using four different
  syntaxes: mermaid, geoJSON, topoJSON, and ASCII STL. Diagram rendering is available in GitHub Issues, GitHub
  Discussions, pull requests, wikis, and Markdown files." Wikipedia "Tornado diagram", fetched the same day through the
  MediaWiki API as plain text: the quoted sentence, from its Purpose section. "Influence diagram" was read for ADR 0013
  and not read again; what is said of it here is that ADR's.
- The dataviz skill (the session's, not this repo's) was read for its first question and its rule that a status never
  rests on colour alone. Its palette validator was not run: it checks the colours of an HTML chart and none is used.
- This repo, read for the claims above: ADR 0001 decisions 1 and 4; ADR 0011 (decisions 2 and 9, consequences); ADR 0013
  (decisions 2 to 4 and 6 to 9, consequences); ADR 0014 (decisions 1 to 5, 7 and 8, consequences); SKILL.md (rules 1 and
  2, "Choosing the next question", Stopping, Ending).
- Not done: nothing was built in `src/`, and no person has seen a graph. The marks were not tried on a reader, and no
  one has seen the glyphs drawn in a terminal's own font: what was looked at is the text of this session's tool
  output. The Textual `Tree`, `imgcat` and a Mermaid renderer were not run. One made-up table of two options and three
  unknowns of two answers each was drawn, and the larger ones were counted, not drawn: no case of three or more
  options (the wording `not settled: A, B, C`), a tie between unknowns, a "depends" subtree, a threshold run, a
  looked-up fact, a partial order of outcomes or an unknown that only exists under one answer was drawn. The fit to
  the tree file's format is a list (decision 8), not a test.
