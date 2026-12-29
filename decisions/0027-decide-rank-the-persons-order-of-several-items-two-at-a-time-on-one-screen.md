# 0027: decide-rank: the person's order of several items, two at a time, on one screen

Date: 2026-12-19. Status: proposed; built and tested headless and on a pty, not yet tried on a real decision. Follows ADR
0001 (decision 2 planned a "rank" screen from `f.sort_human`) and ADR 0003 (the contract). Amends ADR 0007 (decision
20). TODO task: `skill: decide-together: ui: rather than asking for a/b keystrokes use an ui like f.sort_human to sort
the order of preference`. **Cut 2026-12-29 (ADR 0028):** the part that had the skill ask the pairs of a tree file with
this screen, and the rows it wrote, is removed with the tree; the screen is kept.

## Context

The second trial (ADR 0025) ran nine "which is better?" questions, each as its own `decide-choose`: the two outcomes
lettered `a` and `b`, and "They are equally good to me" as `c`, nine panes in a row, each answered with a letter. The
task asks for the screen that `f.sort_human` is (the author's tool: two items side by side, `h` and `l` to say which is
better, `s` for a tie, `u` to undo) in place of those letters, so the person sorts by preference and does not answer a
quiz of lettered pairs.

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
4. *(Removed 2026-12-29, ADR 0028: the skill asked the pairs of a tree file with it, and wrote them as one step and rows.)*
5. **What stays as it was**: a pick of one of the options is `decide-choose`, and `decide-bisect`'s `a` and `b` halves
   stay, since they are not an order of preference. Without a pane the order is one chat question ("Best first, how
   would you rank these? Say which are the same."), never one turn per pair.
6. **ADR 0007 is amended** (decision 20 there): the skill names `decide-rank` among its screens.

### Not taken

- **`f.sort_human` as it is**, in text mode: the four reasons above. A pair-by-pair use of it (two lines in, the better out)
  would work but has the cache and the date rules, and makes the skill name the author's tool for outcomes.
- **Editing `f.sort_human`** to keep ties, skip its own rules and keep its cache per question: it is the author's tool,
  which the author's task list uses, and it has no history here to undo a change.
- **Extracting its engine into this repo**: a far larger piece (scores, a web mode, a cache) than the one thing needed,
  which is the order of a handful of items.
- **Every pair** (`n(n-1)/2` answers): more questions than binary insertion for no gain.
- **Keeping `decide-choose` for pairs, restyled**: still one pane per pair.
- **An early stop** (`s` ends with the items not yet placed listed apart): the smallest version has none, see Revisit when.

## Consequences

- **The gain is one pane where there were up to nine, and closure inside a run; it is not fewer questions.** Binary
  insertion over seven items can ask up to 14 (all pairs would be 21), and a run can ask pairs that a chain of earlier
  answers would settle (a chain a-b, b-c, c-d may ask a-d), since the screen cannot be told which are known.
- **A cancel loses every answer given in the run.** `decide-choose` kept each answer as it was given, since each was its own
  run. That is a loss for a long list, and the skill's text says to keep it to the few items one question compares.
- **The skill's one question per turn covers several pairs at once**: a run answers a group of pairs while it is open.
- **The screen does not notice a circle** (a over b, b over c, c over a): the pair that would close it is never asked. The
  `steps` hold what was said.
- **An item the person adds with `e`** is theirs, and one taken out is dropped (the text for both is in SKILL.md).

## Revisit when

- **A real decision uses it.** Read how many answers a run took, whether the person minded the pairs that moved nothing,
  and whether the keys needed explaining.
- **A run is cancelled with answers given.** Then an early stop (`s` ends with the placed items in tiers and an
  `unplaced` list) is worth building, since the loss is real.
- **A circle shows up in `steps`** on a real decision: check it and, if it matters, ask the closing pair.
- **A list of more than about seven items** is ranked: a bisect to a shortlist first, as for a pick.
- **The rebuilt tree (ADR 0028) needs an order of the person's** (a ranking of outcomes, say): the screen is there, and
  how a tree reads its result is that design's.

## Evidence

- **Code read**: `f.sort_human` (its text output, its date and `!` rules, its identity per line and its 30-day verdict
  cache); `common.py`, `choose.py` and `bisect.py` (the contract, the arm guard, the editor).
- **Tests run** (`uv run pytest`): `tests/test_rank.py`, 131 passed (22 s on 2026-12-29), which is the insertion against
  random tastes with ties (no pair asked twice, the left item always earlier, the questions-left count never under what is
  left), the keys, undo, the arm guard and double taps, the editor (answers kept, dropped, ending by itself), bad input,
  and the real command on a pty (a question file, a pipe, a cancel, a fake editor). The whole suite passed after ADR 0028
  (408 tests).
- **Run through the opener**: `decide-open --split "sh -c" -- decide-rank in.txt --output out.json` on a pty, three
  answers: exit 0 and `[["painted by me", "hired out"], ["old colour stays"]]` written. The layout was read from the
  pilot's widget regions at 80x24 and 50x20 (cards side by side, the keys line inside the screen).
- **Not tried**: a real decision, and the author's own split helper (the opener's generic path was run with `sh -c`, not
  a pane). Nobody has looked at the screen but the pilot.
