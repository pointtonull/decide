# 0022: `decide-tree`, the plain CLI that reads the tree file: what it prints, and the readings ADRs 0014 to 0021 left to the code

Date: 2026-12-14. Status: implemented and tested (`decide-tree`); the design it implements is the proposed ADRs 0014,
0019, 0020 and 0021, and the readings below are mine, open to change. Built in `src/decide/treefile.py` and
`src/decide/tree.py`, tested in `tests/test_treefile.py` and `tests/test_tree.py` (127 tests, the painters example of
ADR 0019 as a fixture); no skill text changed and no screen (the skill now uses it: ADR 0007 decisions 15 to 17,
2026-12-14). Follows ADR 0003 (the tool contract), ADR 0014 (decisions 2 to 4), ADR 0019 (decisions 4, 6, 7
and 8), ADR 0020 (decisions 1 to 4, and its assumption about the stop test) and ADR 0021 (decisions 1, 3 and 5). TODO
tasks: `tree: decide-tree: add a plain CLI ...`, `tree: decide-tree: list the order questions ...` and `tree: file: add an
optional cost on [[unknown]] ...`.

## Context

ADRs 0014, 0019, 0020 and 0021 say what the rules are and leave a few readings to "the CLI task". Writing the code
needed each of them settled, and the code is the only place they would otherwise live. This ADR records them, so a later
reader can change one on purpose.

## Decision

1. **`decide-tree [TREE] [--output FILE]`** is a plain CLI (ADR 0003: the tree file as a path or `-` for stdin, the JSON to
   stdout or to `--output`, replaced whole; exit 0 read, 2 the tree file is unusable, 3 the output is unusable). It opens no
   pane and stores nothing: every verdict is derived from the file each time (ADR 0015 decision 1). Standard library only.
   The reader (`treefile.py`) refuses what ADR 0019 decision 8 lists, with a message that names the row; the engine
   (`tree.py`) reports the rest (gaps, a cycle, statements that disagree) and does not refuse.
2. **The result** has `stop`, `best`, `standing`, `classes`, `ruled_out` (an option and the first option that dominates it),
   `settled` (the unknowns the facts have fixed), `gaps`, `contradictions`, `candidates` and `next`, plus `waiting`
   (below). Each candidate, an unknown or an order question, carries its verdict, its rank (null when its verdict is
   zero), its key (`worst`, `mean`), its cost (null for an unknown whose file sets none), whether it is an errand and
   whether that errand is out, and who stands, who is best and how many classes under each answer.
3. **The stop test runs over the options that stand** (ADR 0020's assumption), so a dominated option is out of it.
4. **A `better` list ranks every outcome above every later one in it** (all pairs), and no closure is taken across
   statements (ADR 0019 decision 6). Two outcomes are in one *class* when each is at least as good as the other in every
   state; two options with the same outcome in every state are one class.
5. **The verdict, over any number of answers (ADR 0020 decision 4).** Zero: the stop test passes; or the question changes
   nothing in any state and no `tied_to` links it to another unknown; or one option is best under every answer; or all
   answers but one settle the choice and every option standing in the last is also best in the others. Positive: no
   option stands under every answer. Undetermined: neither. An order question that changes nothing is undetermined, not
   zero, and ranks last by the key (ADR 0020 decision 3).
6. **Candidates are scenarios.** Each answer of a candidate is a set of states (an unknown's answer) or a hypothetical
   statement dated after every step in the file (a placement, a pair), judged by one function. A placement is a
   candidate for an unplaced outcome a standing option reaches; a pair for two outcomes two standing options reach in one
   state, when the pair is uncompared or tied by tier (ADR 0020 decision 2), **or when the person's own statements
   contradict each other on it** (below, decision 9). A cycle can rule every option out, so the options that lead to an
   outcome on a cycle count as reached too.
7. **The sort key** is the fewest classes in the worst answer, then the lowest mean (ADR 0014 decision 4), then the cheaper
   rung, then an unknown before an order question, then the order of the file (ADR 0021 decision 1). The rungs are the
   cost order of ADR 0021 decision 2. **Absent means no tie-break (ADR 0021 decision 5), read as: the rung breaks a tie
   only when every question tied on the key has a cost**; one unknown with none keeps that whole tie in file order, with
   an unknown first. A placement is a yes/no (ADR 0020's Consequences) and a pair a choice (my reading), so they always
   have one. `next` names the costed questions ranked below it that sit on a cheaper rung (`passed_over`), which the
   skill says it passed over; none when `next` has no cost.
8. **An errand that is out does not block** (ADR 0021 decision 3): an unknown named by a step with no reply, and by no later
   step with one, is skipped as `next` and listed in `waiting`. `waiting` is empty when the stop test passes, because the
   errand is not needed. `next` is null with a non-empty `waiting` when nothing else is live.
9. **What the person said that cannot all hold is reported, never refused** (ADR 0019 decision 6), and **the newest
   statement wins**: the file is a log (ADR 0019 decision 7), so a placement or a pair said again at a later step
   replaces the earlier one, and only statements at the same step disagree. That is what lets a question asked again
   settle a contradiction: its answer is dated after every step. Reported: `placed both ways` (at one step: that outcome
   has no placement, so it is asked again), `statements disagree` (at one step: the pair is incomparable, so it is
   asked again) and `cycle` (every outcome on one: each pair on it is asked again). A gap in the table is counted, the
   first ten are listed, and it compares with nothing.
10. **A table of more than 5000 states is refused** with exit 2 and the count, naming a way out: settle an unknown or drop
    one. The table grows as the product of the answers (ADR 0014 Consequences); the cap is a guard, not a measured limit.
11. **The `cost` on `[[unknown]]`** (ADR 0021 decision 5, amending ADR 0019 decision 10) is one of `lookup`, `yesno`, `choice`,
    `threshold`, `ranking` or `errand`; the reader refuses another word. A wrong cost only changes ties, never a verdict
    (tested).

## Alternatives

- **Compute the key over the whole table for every candidate in one pass.** Faster, and the same answer; the scenario form
  was chosen because an unknown and an order question then go through one function (ADR 0020 decision 3, "the same key").
- **Close the person's order transitively.** Refused by ADR 0019 decision 6, and ADR 0020's Evidence shows what it changes;
  not offered as an option.
- **The first statement wins, or any disagreement is permanent.** A question asked again could then never settle a
  contradiction, and ADR 0019 decision 6 says the engine asks again.
- **A missing `cost` counts as a yes/no.** It made an unset unknown tie a real yes/no and sort ahead of a dearer one on
  a guess the person never gave; ADR 0021 decision 5 says absent means no tie-break.
- **Refuse a cycle or a conflict in the order.** ADR 0019 decision 6 says to load it and ask again; refusing would stop
  the interview at the person's own change of mind.
- **Print only `next`.** The skill needs the stop test and the verdicts to say why (ADR 0014); the ranking is small.

## Consequences

- **After an errand is sent, `next` may be an order question that the key ranks last.** At 115 lines of the painters
  file the quote is out and the next question is "is 'painted by the painter within budget' acceptable?", which does not
  change who stands. ADR 0020 and ADR 0021 together say so; whether the person minds is for use to show.
- The skill can run `decide-tree` after each answer and read `next`, `passed_over`, `waiting` and `contradictions`; the
  skill text still says the older rule (cost first, "eliminate before comparing") and its tasks own that edit.
- The reader stays the single place the file's rules live. Adding a field is a line in `SCHEMA` and a refusal in its row's
  method.

## Revisit when

- A look-ahead of one step replaces the key (ADR 0020's Revisit when): each candidate already carries who stands under each answer.
- A real tree runs into the cap of 5000 states, or is slow: take the unknowns that cannot matter out of the product first.
- The skill finds `passed_over` too long to say (it lists every cheaper question below, order questions included).
- A person says an order question asked while an errand was out was noise (the first consequence).

## Evidence

- **The painters example of ADR 0019, verbatim, at three points of its story** (`tests/data/painters.toml`, cut at 98, 115
  and 127 lines): at 98 `quote` and `weekend` are undetermined at 2 / 1.5 and `landlord` is zero, `quote` first by file
  order; at 115 (weekend free, quote errand out) `quote` is positive at 1 / 1.0, `waiting` is `["quote"]` and `next` is
  another question; at 127 (quote within) the stop test passes with `hire` best and `diy` ruled out. The first two
  agree with a hand count made before the code.
- **ADR 0017's start row**, with a table of my own reconstruction (its abstract labels, three options, three unknowns, the
  two same-tier comparisons): X and Y undetermined at 2 / 2.0, Z at 3 / 3.0, and with ADR 0021's costs (X a look-up, Y an
  errand, Z a choice) the order X, Y, Z, as ADR 0021 gives. Not reproduced: the rows after Q5 and Q6, which need the
  throwaway script's own labels and tiers, kept outside the repo.
- **ADR 0020's tie rule**: with equal key and rung an unknown goes before an order question, and a yes/no placement goes
  before a dearer unknown on the same key (tests on the same table).
- **The pitfalls the ADRs name**: an unknown whose answers are each settled by a different option is positive, not zero;
  two statements are not closed over each other; a `better` said before a placement does not break its tier.
- **A question asked again settles a contradiction** (decisions 6 and 9): a placement said both ways at one step, a pair
  said both ways and a cycle of three each come back as candidates, and a statement at a later step ends the report
  (tests on each). A cycle of every outcome rules every option out; its pairs are still asked.
- **A tie with an unset cost is not broken by cost** (decision 7): one unset unknown keeps the three-way tie in file
  order, and the same tie fully costed goes by rung (tests on the same table).
- The whole suite (404 tests) passes and `ruff check` is clean. `uv run decide-tree tests/data/painters.toml` prints the
  result above, and the same command on a file piped in prints the 115-line one.
- **Not done, and what limits the result.** No skill text changed and no real decision was run through it, so the
  verdicts are checked against the ADRs and by hand, not against a person. The reconstruction of ADR 0017's table is mine.
  The cap of 5000 states and the pair-cost rung (a choice) are guesses.
