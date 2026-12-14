# 0009: the bisect screen, threshold mode: ask at the middle of an ordered scale, find where yes turns to no

Date: 2026-12-13. Status: implemented and tested (`decide-bisect --mode threshold`). Follows ADR 0001 (decision 2: bisect,
"narrow an ordered scale, 'acceptable at X?', to find the point where the answer flips"), ADR 0003 (the contract) and
ADR 0008 (the halving mode, which left the `--mode` flag for this one). TODO task:
`tui: bisect screen, threshold mode on an ordered scale`.

Corrected 2026-12-14: the first Consequences bullet and the last-but-one "Revisit when" line said an answer could
contradict an earlier one (a yes below a no). It cannot: the screen never asks a point the answers have settled. Both
now say what the search really cannot see (ADR 0007, evidence, found the flaw).

## Context

ADR 0001 described the threshold mode in one line. What the line left open:

- One command for both modes, or one each, and whether they share an input.
- Which end of the scale is the yes end. A search for "where yes turns to no" has to know where yes is, or it cannot
  tell which side of a point to look on after an answer.
- What the person is asked at a point, and what they can answer.
- The scale that never turns: yes at every point, or no at every point.
- What comes out, and how many questions it takes.
- Whether an answer can contradict an earlier one (it cannot: see Consequences).

## Decision

1. **`--mode threshold` on `decide-bisect`**, with `halving` the default. The flag ADR 0008 held back is added now:
   without it halving behaves and writes exactly as before. The result says `"mode": "threshold"`.
2. **Input is choose's text**, as for halving (`decide.common.parse_options`, no cap): the first line is the question,
   the bullets are the points of the scale in order, any other line is context. **The first point is the yes end and the
   last is the no end**: the caller orders the list so. There is no flag to reverse it. The screen says so on a line of
   its own, "yes at the top of the list, no at the bottom", so the person sees how the list is read.
3. **The screen asks the question at one point**: "At 2 weeks: yes or no?" under the question and context. The point is
   the middle of the ones still undecided (the earlier of two middles). `y` says yes there, which settles it and every
   point before it as yes; `n` says no, which settles it and every point after it as no. The scale is shown with each
   point as `yes`, `no` or `?` in words (color only helps) and an arrow at the point being asked.
4. **The count is not halving's.** The answer can turn at n+1 places: before the first point, between two, after the
   last. So at most ceil(log2(n+1)) questions, which is `n.bit_length()`, where halving needs ceil(log2(n)). The screen
   says "8 points undecided, 4 questions at most" and the count follows the points still undecided.
5. **A scale that never turns is a result, with a bound that is null.** Yes all the way: `first_no` is null. No all the
   way: `last_yes` is null. The ends are asked only when the search reaches them; it does not probe both ends first.
6. **Keys**: `y`, `n`, `u` undoes the last answer (and again, back to the first question), `s` stops, `q`, esc and ctrl+c
   cancel. Capitals work. `u undo` is on the keys line only when there is an answer to undo. `e` was unbound, for the
   `[e]` key every screen is to get: it edits the scale now (ADR 0012). `a` and `b` do nothing here, as `y` and `n` do nothing in halving. There is no
   "depends" key.
7. **The guards are halving's** (ADR 0003 and 0008): keys are ignored for `DECIDE_ARM` seconds after the screen opens
   and again after every answer and every undo, so a double tap cannot settle two points; once the answer is given
   nothing else counts, and the screen exits once. ctrl+c is never delayed.
8. **Output**: `{"screen": "bisect", "mode": "threshold", "question": ..., "answer": {"last_yes": ..., "first_no": ...,
   "undecided": [...]}, "steps": [{"point": ..., "answer": "yes" | "no"}, ...]}`. The answer turns after `last_yes` and
   before `first_no`. `undecided` holds the points between them that were not settled: empty when the search ran to the
   end, the rest of the scale when the person stopped early. `steps` is oldest first and leaves out an answer that was
   undone.
9. **Layout**: choose's card at up to 90% of the pane's height, as halving's. 8 points with a line of context fit 80x24
   with nothing to scroll. A longer scale scrolls (the keys line then says `↑↓ scroll`) and each answer shows the card
   from the top, where the question and "At <point>" are, so the point asked is in view even when its arrow is not.
10. **Everything is shown as written**: question, context and points are plain text, not Textual markup.
11. **One base class, two screens.** `BisectApp` holds what the modes share (the card, the keys line, the guards, the one
    ending, undo and stop); `HalvingApp` and `ThresholdApp` keep their own state and drawing. ADR 0008 said the modes
    share a command and not a screen class: they share a base class now, and each screen is still its own class. Both
    live in `decide.bisect`.

## Consequences

- No answer can contradict an earlier one. The point asked is always between the last yes and the first no, so a point
  the answers have settled is never asked: after a no at 1 week, 1 month is a no already, and a yes below it is not
  asked. In `steps`, every yes is above every no on the scale (after an `[e]` edit too: only the answers still in doubt
  are replayed), and `last_yes` and `first_no` are points that were asked.
- What the search cannot see is a point it settles without asking. A yes at 2 weeks makes 1 week a yes unasked; a person
  who would say no at 1 week (the scale does not run from yes to no for them), or a key pressed by mistake, gets a turn
  that agrees with every answer given and is still wrong, and nothing in the result says so. `steps` lists the points
  asked, not the ones settled by inference. Undo is the way back from a mistaken key.
- A person who cannot say at a point has two choices: guess, or stop with `s` and leave a range. That is the gap a
  "depends" key would fill, and none is built.
- The answer that settles the last point exits at once, so it cannot be undone; undo covers every answer before it.
- The first question is at the middle of the scale, wherever the turn is likely to be. The screen has no way to be told.
- Which end is yes is the caller's to get right. A list ordered the other way is read with the meaning inverted, and
  the line "yes at the top" is the person's only chance to notice it.
- Halving did not change: its 58 tests passed before and after the move to a base class, with no edit.
- `SKILL.md` did not name either mode when this was written; it names both since 2026-12-13 (ADR 0007, decisions 10
  and 11).

## Revisit when

- A scale comes with its yes end last: a `--reverse` flag, or an order the text itself declares.
- A person needs "can't say at this point": a key that asks a neighbouring point or records the doubt.
- A long scale hides the arrow often enough to matter: scroll the point asked into view.
- The caller knows where the turn is likely to be: let it name the first point to ask.
- A wrong turn costs a decision (a scale that does not run from yes to no for the person, or a mistaken key): ask a point
  that was settled without a question, the one before `last_yes` or after `first_no`, before the answer is final, or ask
  a point of `steps` again.
- The `[e]` key was built for this screen, both modes, in its own task: ADR 0012.

## Evidence

- `tests/test_bisect.py` has 51 new tests (109 in the file). The search: the point asked for 1 to 8 points, and
  `asks_to_go` equal to the most questions needed, worked out by brute force against a person whose answer turns at each
  of the n+1 places, for 1 to 130 points, and the turn found each time. The real screen driven the same way for 2, 3, 5
  and 8 points at every place including both ends (so the all-yes and all-no results, in each direction), never taking
  more questions than it said. Then each key and capitals, undo and undo again, `s` at once and after an answer, `e`,
  `a` and `b` doing nothing, the cancel keys, the arm delay (and ctrl+c before it), the delay again after an answer and
  after an undo, one ending only (counted by wrapping `exit`), what is shown at each step, brackets kept as written, 8
  points and a context line fitting 80x24, 40 points scrolling with the keys on screen and back to the top after an
  answer, `--mode` parsing and its refusal, each mode running its own screen, the shared refusals, and the real command
  on a pty: asking down to a turn, a double tap settling one point, a piped scale, and a cancel.
- Checked by hand on 2026-12-13 that the new tests fail when the mechanism is removed: 24 changes in a copy of the
  project, each caught by the new tests alone (no re-arm after an answer, none after an undo, the one-ending guard in
  an answer and in `stop`, the arm guard in both, undo restoring nothing and not dropping the step, the later of two
  middles, the count off by one, the count taken from halving, `e` bound, no scroll back to the top, yes and no swapped,
  `last_yes`, `first_no` and `undecided` wrong, the last answer not ending it, the order line gone, the question read
  as markup, `--mode` ignored, no arrow, the scale and the point asked not redrawn). All 24 were caught on the first
  run, which ran only the 51 new tests. Run again after the examples were reworded, once the work was committed, the
  script found no new tests and ran the whole suite (176 then): again none of the 24 survived, but that run does not
  show the new tests alone. A pty test that waited for "At 2 weeks" first failed, because the point is bold and the
  terminal splits the text with escape codes: it now waits for the status line, and the points asked are checked in
  the JSON.
- The headless bisect tests (everything but the pty runs) ran 10 times in a row on the final code: 100 passed each time.
- The installed command on a pty at 80x24, driven with a terminal emulator (pyte): 8 points and a line of context, `y`
  to 4 undecided, `n` to 1, `y` to exit 0 and a file with `last_yes` "1 month", `first_no` "3 months", no undecided
  point and the three points asked. The keys line ends at row 23 of 24 and nothing scrolls.
- The whole suite: 176 passed after this work (125 before it); 188 on 2026-12-13 once the yes/no `[e]` tests of another
  task were in the tree. Lint and format clean (`ruff`).
- The correction of 2026-12-14 (Consequences and Revisit when) rests on `ThresholdApp.action_answer` asking
  `probe(low, high)`, which lies in `[low, high)`, and on `reload` replaying an answer only where `low <= index < high`.
  `test_a_point_the_answers_have_settled_is_never_asked` (2 tests) holds it: random `y`, `n` and `u` keys on the real
  8-point screen, 8 runs of up to 14 keys each, the second test with `[e]` bringing the scale back in another order on
  the third key. After every key the point asked is in `[low, high)`, every yes in `steps` is above every no on the
  scale, and `last_yes` and `first_no` are points in `steps`. Both tests fail when `action_answer` asks
  `probe(0, len(options))` (every point, whatever is settled), checked by hand and then undone. Whole suite after it:
  277 passed; `ruff check` and `ruff format --check` clean.
