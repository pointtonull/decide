# 0008: the bisect screen, halving mode: two halves, one key each, a shortlist at the end

Date: 2026-12-10. Status: implemented and tested (`decide-bisect`). Follows ADR 0001 (decision 2: bisect, in two modes),
ADR 0003 (the contract) and ADR 0006 (more than 24 options "belong to the bisect screen's halving mode"). TODO task:
`tui: bisect screen, halving mode over the options`. The threshold mode is ADR 0009.

## Context

ADR 0001 described halving in one line: "successive elimination, 'keep this half?'". What the line left open:

- One command for both modes, or one each.
- The input: choose already reads a question and bullets, but stops at 24 options, the number of letters. A list to be
  halved is the long one.
- What "keep this half?" looks like: one half at a time with yes and no, or both halves side by side.
- What comes out: one option, or the ones still standing. The README promised "a threshold, or a shortlist", and ADR
  0001 says to eliminate with cheap questions before ranking: a shortlist is what the ranker wants next.
- A mistaken key drops half the list. The yes/no and choose screens are one key and done; here the keys come in a row.
- How a long list fits a pane when two halves are shown.

## Decision

1. **One command, `decide-bisect`.** This is its halving mode and its only one for now. There is no `--mode` flag until
   the threshold mode needs one (halving would stay the default); the result already says `"mode": "halving"`. (ADR 0009
   added the flag.)
2. **Input is choose's text**: first line the question, bullets the options in order, any other line context. The
   parser moved to `decide.common.parse_options` (as `hint` did when a second screen used it); `decide.choose` keeps
   `parse_options` as a wrapper that adds its cap of 24. Here there is no cap. The refusals are the same, exit 2:
   fewer than two options, an empty or repeated one, a bullet where the question should be.
3. **Both halves are shown**, `a` the first and `b` the second, the options still standing in the order given; with an
   odd count the first half has the extra one. A key keeps that half and drops the other, and the screen splits what is
   left. Showing both, not one half with y and n, lets the person see what they would lose. The screen says how many
   options are left and how many steps at most (ceil(log2 n)).
4. **It ends by itself at one option**, or earlier when the person presses `s`: what is left is the shortlist.
5. **Keys**: `a`, `b`, `u` undoes the last step (and again, back to the whole list), `s` stops, `q`, esc and ctrl+c
   cancel. Capitals work. `u undo` is on the keys line only when there is a step to undo. `e` was left unbound for the
   `[e]` key every screen is to get, so adding it moved nothing: it edits the options now (ADR 0012).
6. **The guards**: keys are ignored for `DECIDE_ARM` seconds after the screen opens (ADR 0003), and again after every
   step and every undo, so a double tap, or a key typed while the new halves are being read, cannot drop two halves.
   Once the answer is given nothing else counts before the screen closes, and it exits once.
7. **Output**: `{"screen": "bisect", "mode": "halving", "question": ..., "answer": [the options left, in the order
   given], "steps": [{"kept": "first" | "second", "dropped": [...]}, ...]}`. `answer` is a list, always: one option when
   it ran to the end. `steps` is oldest first and leaves out a step that was undone. The dropped options say what was
   ruled out and when, which a bare answer does not.
8. **Layout**: choose's card, but up to 90% of the pane's height (choose's is 80%), since 8 options with a line of
   context did not fit 80x24 at 80% (the card needed 21 rows and had 19). A longer list scrolls (up, down, page up and
   down, home, end), the keys line then says `↑↓ scroll`, and each step shows its halves from the top.
9. **Everything is shown as written**: question, context and options are plain text, not Textual markup.

## Consequences

- The step that leaves one option exits at once, so it cannot be undone, as a pick on choose cannot. Undo covers every
  step before it.
- Halving finds one option or a shortlist. When both halves hold something the person would take, they keep one half
  and lose the other's: that is a job for the ranker, or for `s` before the split that hurts.
- The only structure the halves have is the order the options come in. Grouping similar options together is the
  caller's business; the screen does not sort.
- Keys typed in the lull after a step are dropped without a sign. The lull is as long as the first arm delay (0.6 s by
  default), about the time it takes to read new halves.
- The two modes share a command but not a screen class: `HalvingApp` is this mode's, and the threshold mode adds its own.

## Revisit when

- A decision needs "both halves hold a keeper": a key that keeps both and splits them differently, or a hand-off to the
  ranker.
- The lull after a step feels like a dead key: make it shorter than the first arm delay.
- The threshold mode is built: add `--mode`, and decide whether the two share a module or an input.
- The `[e]` key was built for this screen in its own task: ADR 0012.
- A list whose options are long enough that two halves of 8 do not fit a pane: show fewer lines per half.

## Evidence

- `tests/test_bisect.py` (58 tests): the split (the extra option goes first), `steps_to_go` equal to the worst case
  of always keeping the larger half for 2 to 129 options, each key and capitals, a run from 8 options to 1, 100 options
  in 7 steps, `s` at once and after a step, `u` and `u` again, `e` doing nothing, the cancel keys, the arm delay (and
  ctrl+c before it), the delay again after a step and after an undo, one ending only (counted by wrapping `exit`), what
  is shown at each step, brackets kept as written, 40 options at 80x24 (scrolls, keys on screen, back to the top after
  a step), parsing beyond 24 options, every refusal, input and output errors, and the real command on a pty: halving
  to one with each key waiting out the delay, a double tap dropping one half only, a piped question, 60 options with a
  stop, and a cancel.
- Checked by hand on 2026-12-10 that the tests fail when the mechanism is removed: 11 changes, each caught (no re-arm
  after a step, none after an undo, the one-ending guard in `keep` and in `stop`, the arm guard, undo restoring
  nothing, no scroll back to the top, the odd half going second, the step count off by one, `u undo` always shown, `e`
  bound). The first run missed three: a test pressed `b`, `u` and `s` together, which undid each other, and the
  ending was compared only through a result that was copied before the second call. Both tests were rewritten.
- The headless bisect tests ran 20 times in a row with no failure (a teardown race like the ranker's `#bar` flake was
  the worry; `show_keys` returns when its widgets are gone).
- The parser move changed nothing for choose: its 39 tests and the yes/no ones passed before and after (67). The whole
  suite after bisect: 125 passed.
- The installed command on a pty at 80x24, driven with a terminal emulator: 8 options, `b` to 4 left, `a` to 2 left,
  `u` back to 4, `s` stopped with exit 0 and the JSON above.
- Layout measured with Textual's regions at 80x24: at 80% the card was 19 rows with 2 to scroll; at 90% it is 21 rows,
  nothing scrolls and the keys line ends at row 23.
