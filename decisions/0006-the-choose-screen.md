# 0006: the choose screen: options as bullets, one letter each, q and e left out

Date: 2026-12-08. Status: implemented and tested (`decide-choose`). Follows ADR 0001 (decision 2, the four screens) and
ADR 0003 (the contract), and ADR 0005's amendment (the author chose to build it as planned). TODO task: `tui: choose
screen with keys a-z, JSON result file`.

## Context

ADR 0001 planned "choose (keys 1-9)"; the task was reworded to keys a-z on 2026-12-06. ADR 0003 fixed what every screen
shares: text in from a file or stdin, a JSON file out with `--output`, exit codes 0 to 3, the arm delay, the keyboard
re-pointed at `/dev/tty`. ADR 0005 noted that a sibling form tool takes `AskUserQuestion`-shaped JSON, and that one input
shape could feed both. What the choose screen had to settle:

- Where the options are in a text whose first line is the question and whose rest is context.
- Which letters answer, when `q` already cancels on the yes/no screen and every screen is to get an `[e]` key (ADR 0001
  decision 3).
- How 24 options fit a pane: question, context, the list and the keys line do not fit 24 rows.

## Decision

1. **Input is text**, as ADR 0003 decision 1 says: the first line is the question, every bullet line (`- `, `* `, `+ `)
   is an option in order, and every other line is context, wherever it stands. Not JSON: `[e]` will hand this text to an
   editor, where a bullet list is easy to change and JSON is not, and the skill writes either just as easily.
2. **Refused with exit 2**, before any screen: fewer than two options, an empty bullet, the same option twice (after
   whitespace is collapsed), more than 24, a first line that is a bullet.
3. **Keys**: each option gets a letter, `a` to `z` without `q` and `e`, in order; capitals work too. `q` and esc cancel,
   as on yes/no; `e` is kept free for the `[e]` key, so adding it later moves no option to another letter. That leaves
   24 letters. A letter with no option does nothing. The arm delay, ctrl+c and "one answer only" are the yes/no
   screen's.
4. **Output**: `{"screen": "choose", "question": "<first line>", "answer": "<the option's text>"}`. Options are unique,
   so the text names the one picked.
5. **A list that does not fit scrolls**: the card is at most 80% of the pane's height and scrolls with up, down, page up
   and down, home and end; the keys line then says `↑↓ scroll`. Each option shows its letter, so the gap at `e` (and `q`)
   is visible.
6. **Everything is shown as written**: the question and the context are plain text, not Textual markup, so `[b]` or
   `list[int]` in a question stays on screen (the options were never markup).
7. `hint` (the keys line) moved to `decide.common`, now that two screens use it.

## Consequences

- The skill gets a pick-one screen with no recommendation on it: the options are shown as given, in the order given.
- There is no "none of these" and no note: the only way out is a cancel, which says nothing about why.
- An option reached by scrolling costs a key or two more; 24 options at 80x24 is the case tested.
- The `[e]` key was its own task, as it was for yes/no: built in ADR 0012.

## Revisit when

- The skill finds a cancel too vague and needs "none of these, because ...": add a key that opens a note, like yes/no's
  "depends".
- A decision needs several options at once: pick-any is not built.
- The skill would rather send the same JSON to this screen and the sibling form tool (ADR 0005, finding 3).
- More than 24 options turn up: they belong to the bisect screen's halving mode, not to more letters.

## Evidence

- `tests/test_choose.py` (39 tests): each letter and a capital, `e` and letters past the list doing nothing, `f` being
  the fifth option, the cancel keys, one pick only, the arm delay and ctrl+c before it, what is shown (letters, context,
  brackets kept as written, the keys line with and without `scroll`), 24 options at 80x24 (the keys line stays on screen, `end` reaches the last,
  `z` picks it), parsing and every refusal, input and output errors, and the real command on a pty: a file, a pipe, 24
  options and a cancel.
- Checked by hand on 2026-12-08 that the tests fail when the mechanism is removed: the height cap (the two 24-option
  tests fail) and the one-pick guard. Focusing the card by hand turned out to be unneeded, since Textual focuses the only
  focusable widget, so that line was dropped.
- The brackets test failed before the fix: `Is [b] better than [e]?` showed as `Is  better than ?`. The yes/no screen
  shows its question the same way and has the same fault: a task of its own, done in ADR 0012.
- The whole suite, yes/no included after `hint` moved: 67 passed. The headless choose tests ran 20 times in a row with
  no failure (a teardown race like the ranker's `#bar` flake was the worry).
- Screenshots at 80x24 with 4 and 24 options, set beside the yes/no screen's: the same card, the letters bold, the
  scroll bar on the right of a long list.
