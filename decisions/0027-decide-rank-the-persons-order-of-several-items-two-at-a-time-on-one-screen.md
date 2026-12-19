# 0027: decide-rank: the person's order of several items, two at a time, on one screen

Date: 2026-12-19. Status: proposed; built and tested headless and on a pty, not yet tried on a real decision. Follows ADR
0001 (decision 2 planned a "rank" screen from `f.sort_human`), ADR 0003 (the contract), ADR 0007 decision 16 (a pair is a
`decide-choose` of its own) and ADR 0020 (the pairs the tree asks), and answers ADR 0025 finding 5 (nine pairs, nine
panes). Amends ADR 0007 (decision 20). TODO task: `skill: decide-together: ui: rather than asking for a/b keystrokes use an
ui like f.sort_human to sort the order of preference`.

## Context

ADR 0007 decision 16 has each "which is better?" run as its own `decide-choose`: the two outcomes lettered `a` and `b`, and
"They are equally good to me" as `c`. The second trial (ADR 0025) ran nine of them, each its own pane, each answered with a
letter. The task asks for the screen that `f.sort_human` is (the author's tool: two items side by side, `h` and `l` to say
which is better, `s` for a tie, `u` to undo) in place of those letters, so the person sorts by preference and does not
answer a quiz of lettered pairs.

`f.sort_human` was read, not run, to see whether the skill could call it as it is. It cannot, for four reasons that come from
its code:

- **A tie is lost.** Its text output is the items one per line, best first; a tie (`s`) is not in it, so a tie would read as a
  strict `better`, which answers for the person (rule 4 of the skill).
- **It decides some pairs itself.** A date in a line or a `!` mark orders two lines before the person sees them, which
  suits a task list and is wrong for outcomes in the person's words.
- **It remembers.** It keeps each answer per line of text for 30 days, whatever the question was, so the same two outcomes
  asked under another criterion are not asked again (the same trap the skill's text already warns about for pictures).
- **It is the author's tool**, with no git history here. The skill may not name it beyond the pictures exception (ADR 0007
  decisions 9 and 13), and `CLAUDE.md` says its engine is extracted here only after an ADR.

## Decision

1. **`decide-rank` is a fourth screen, in this repo, on ADR 0003's contract**, with `f.sort_human`'s keys: `h` or left
   arrow (the left item is better), `l` or right arrow (the right one), `s` (the same), `u` (undo). Input is the text of
   `decide-choose` (first line the question, `- ` lines the items, the rest context) with no cap of 24, since no letter is
   needed. One item, a duplicate or an empty one is refused (exit 2). `e` edits the text as everywhere (ADR 0007
   decision 18), `q`, esc and ctrl+c cancel with nothing written, and keys are ignored for `DECIDE_ARM` seconds after
   the screen opens, after every answer and after the editor closes, so a double tap answers one pair.
2. **The engine is binary insertion with ties, replayed from the answers.** The items are placed in the order given; each
   is compared with the first item of the middle tier of those placed, and the answer cuts the places left in half
   (left: it goes below, right: above, same: it joins that tier). The left item of a pair is always the earlier one in the
   list, so the skill's rule 2 order holds. The app keeps only the list of answers and recomputes the placement from it, so
   undo is removing the last answer, and an edit keeps the answers about items that are still there. A pair that earlier
   answers settle is never asked. The status line says how many questions are left at most.
3. **The result** is `{"screen": "rank", "question": ..., "answer": [[tier], ...], "steps": [...]}`: `answer` the tiers,
   best first, the items called the same together; `steps` each pair asked and what was said (`left`, `right`, `same`),
   oldest first, without the undone ones.
4. **The skill asks a pair with it.** When `next` is a pair, the items are the outcomes of that pair candidate and of every
   other `pair` candidate that touches the list so far (repeated), in the order of the `[[outcome]]` rows. One run is the
   turn's one question. It is written as one step (`how = "sort"`, which ADR 0019 already lists) and these rows: `same`
   with the ids of each tier of more than one, and `better` once for every way to take one outcome from each tier. A
   `better` list is one statement and the tree does no closure across statements (ADR 0019 decision 6), so every pair
   in different tiers has to be in some row; `tests/test_skill_rank.py` reads the rows back for every pair of six tier
   shapes, and fails when a row is left out.
5. **What stays as it was**: a placement is `decide-yesno`, a pick of one of the options is `decide-choose`, and
   `decide-bisect`'s `a` and `b` halves stay, since they are not an order of preference. Without a pane the order is one
   chat question ("Best first, how would you rank these? Say which are the same."), never one turn per pair.
6. **ADR 0007 decision 16 is amended** (decision 20 there): its pair bullet and the parenthesis that said a screen to
   place several outcomes at once "is not built".

### Not taken

- **`f.sort_human` as it is**, in text mode: the four reasons above. A pair-by-pair use of it (two lines in, the better out)
  would work but has the cache and the date rules, and makes the skill name the author's tool for outcomes.
- **Editing `f.sort_human`** to keep ties, skip its own rules and keep its cache per question: it is the author's tool,
  which the author's task list uses, and it has no history here to undo a change.
- **Extracting its engine into this repo**: a far larger piece (scores, a web mode, a cache) than the one thing needed,
  which is the order of a handful of items.
- **Every pair** (`n(n-1)/2` answers): more questions than binary insertion for no gain.
- **Ranking everything first**: ADR 0020's reason stands, most comparisons move nothing.
- **Keeping `decide-choose` for pairs, restyled**: still one pane per pair.
- **An early stop** (`s` ends with the items not yet placed listed apart): the smallest version has none, see Revisit when.

## Consequences

- **The gain is one pane where there were up to nine, and closure inside a run; it is not fewer questions.** Binary
  insertion over seven items can ask up to 14 (all pairs would be 21), and a run can ask pairs the tree would not (a chain
  a-b, b-c, c-d may ask a-d) and pairs the file already answers, since the screen cannot be told which are known. The
  person's newest statement wins in the file, so a repeat is harmless, but it is a question. ADR 0020 decision 2 asked only
  the pairs two standing options reach in one state; a run asks more of that list than that.
- **A cancel loses every answer given in the run.** `decide-choose` kept each answer as it was given, since each was its own
  run. That is a loss for a long list, and the skill's text says to keep it to the few items one question compares.
- **The skill's one question per turn now covers several pairs at once.** The tree ranked those pairs separately and put
  the first one next; a run answers the others in the same group while it is open.
- **The screen does not notice a circle** (a over b, b over c, c over a): the pair that would close it is never asked. The
  `steps` hold what was said. A contradiction the tree can see (ADR 0020) is still read from the rows.
- **An item the person adds with `e` has no cell**, so the skill writes an `[[outcome]]` no cell reaches and says so in a
  note; one taken out gets no row (the text for both is in SKILL.md).
- **The reading one answer ahead (ADR 0026) prepares nothing for a pair**, and says so itself: a run has as many answers
  as pairs, so no next question is prepared while one is open, and the skill waits for the run as a full turn.
- **The `how = "sort"` step is shared** with the picture comparison (`f.sort_human --format image`). Both are "an order the
  person gave by comparing", which is what ADR 0019 meant it for.

## Revisit when

- **A real decision uses it.** Read how many answers a run took against the pairs the tree would have asked, whether the
  person minded the pairs that moved nothing, and whether the keys needed explaining.
- **A run is cancelled with answers given.** Then an early stop (`s` ends with the placed items in tiers and an
  `unplaced` list the skill writes no row for) is worth building, since the loss is real.
- **The skill can say which pairs the file already answers.** Then the screen takes them as given and skips them, and the
  repeat above goes away.
- **A circle shows up in `steps`** on a real decision: check it and, if it matters, ask the closing pair.
- **A run is waited for with nothing prepared** (ADR 0026) and the wait is felt: then a look-ahead for a run is worth
  its cost, which is the work of reading every tier a run could end in.
- **A list of more than about seven items** is ranked: a bisect to a shortlist first, as for a pick.

## Evidence

- **Code read**: `f.sort_human` (its text output, its date and `!` rules, its identity per line and its 30-day verdict
  cache); `common.py`, `choose.py` and `bisect.py` (the contract, the arm guard, the editor); `tree.py` class `Order`
  (a `better` list is one statement, no closure across statements, the newest statement wins); `treefile.py` (`sort` is a
  `how`).
- **Tests run** (`uv run pytest`): 624 passed in 2 min 25 s, the tests for ADR 0026 that were in the tree at that moment
  among them. `tests/test_rank.py` (131): the insertion against random tastes with ties
  (no pair asked twice, the left item always earlier, the questions-left count never under what is left), the keys, undo,
  the arm guard and double taps, the editor (answers kept, dropped, ending by itself), bad input, and the real command on
  a pty (a question file, a pipe, a cancel, a fake editor). `tests/test_skill_rank.py` (15): the rows read back as the
  tiers say for every pair, and a run with a row left out fails.
- **Run through the opener**: `decide-open --split "sh -c" -- decide-rank in.txt --output out.json` on a pty, three
  answers: exit 0 and `[["painted by me", "hired out"], ["old colour stays"]]` written. The layout was read from the
  pilot's widget regions at 80x24 and 50x20 (cards side by side, the keys line inside the screen).
- **Not tried**: a real decision, and the author's own split helper (the opener's generic path was run with `sh -c`, not
  a pane). Nobody has looked at the screen but the pilot.
