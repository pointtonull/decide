# 0012: the `[e]` key on choose and bisect, and plain text on yes/no

Date: 2026-12-13. Status: implemented and tested (`decide-choose`, `decide-bisect` in both modes, `decide-yesno`).
Follows ADR 0010, which put the editor in `decide.common` and left each screen to say what text it edits and how it
reloads. TODO tasks: the `[e]` key on choose, the `[e]` key on bisect, and the yes/no question read as markup.

## Context

Yes/no has the key (ADR 0010); choose and bisect had `e` unbound on purpose (ADR 0006, 0008, 0009). What was open:

- What does a screen with options edit? Only the options, or the question and context too?
- What does an edit mean for bisect, which has state: steps taken, undo, and in threshold mode the answers given?
- What if the person saves something that is no list (one option, a repeated one, nothing)?
- The yes/no screen showed its question and context as Textual markup, so `[b]` or `[e]` in them vanished (found while
  building choose, ADR 0006). An editor makes brackets likelier: the person types what they want and the screen
  must show it.

## Decision

1. **Choose and bisect edit the same text they were given**: the question, the context when there is one and the
   options as bullets, a blank line between the parts (`join_options`, the inverse of `parse_options`), in a file
   called `options.md`. It is read back with the input's own parser, so the rules are the input's: two options at
   least, none empty or repeated, and for choose at most 24 (its letters). `ArmedApp.edit_options` does what the screens
   share: write, run the editor (`edit_text`, ADR 0010), arm again, refuse what is no list, compare with what was.
2. **An edit that gives nothing leaves the screen as it was**: the editor failed (`:cq`) or could not start, the text is
   blank (its own check: `parse_options` raises `ValueError` on empty text, not `Unusable`), the text is no list (a
   toast with the reason), or it parses to what was there (white space only: no toast). The toast for an unusable list
   is plain text (`markup=False`), since the reason holds the person's own words and they may hold brackets.
3. **The keys are ignored again after the editor closes**, whatever it returned (ADR 0010, decision 5).
4. **Choose shows what came back and answers from it**, so the answer can be an option the caller never sent. The screen
   is rebuilt (`recompose()`), which does not run `on_mount` again: the new card is focused by hand (up and down scroll
   a list that does not fit) and the keys line is refreshed after the layout (`scroll` is shown only when it scrolls).
   A refresh queued before the screen closes can run when the card is there and the keys line is not, so `show_keys`
   checks both.
5. **Bisect, halving: the editor holds the options still standing**, not the original list. What the person has
   dropped is not there to be edited back in, and no step is repeated. When the list changes, the steps taken so far go
   to `past` (they stay in the result's `steps`, before the new ones) and the undo history is cleared: the lists it
   would go back to are not these ones, so undo goes back no further than the edit. A reworded question or context
   alone keeps both.
6. **Bisect, threshold: the editor holds the whole scale**, the points already settled included, since the points are
   ordered and the person may want to add one between two answered ones. The answers given are replayed onto the edited
   scale in order, by the text of the point, through the same step a key press makes. An answer is applied only when
   its point is still there and still in doubt: a point that is gone or reworded, or that the earlier answers have
   settled in a reordered scale, is dropped (and asked again if it is still in doubt). Undo works back through the
   replayed answers. When the replay settles every point, the screen ends as after the last answer.
7. **Yes/no shows its question and context as plain text** (`markup=False`), as choose already did (ADR 0006). The
   options of choose and bisect were never markup.

## Alternatives

- **Halving restarts on the original list with the edit applied.** Simpler to say, but it throws away every step the
  person took and brings back the options they ruled out. Rejected for the options-still-standing rule.
- **Keep the undo history across an edit** (halving). Each step would need the list it came from rewritten for the
  edit, and an undo into a list that no longer holds an option the edit removed has no good answer. Cleared instead.
- **Edit only the options.** The question and context are what the person misread or wants to sharpen, as in ADR 0010,
  and they are in the file already; the question reworded is the common edit.

## Consequences

- **The answer may be an option, or a question, the skill never sent.** The skill, which knows what it sent, has to
  compare; its SKILL.md does not say so yet (a task of its own). *(Said since 2026-12-14: ADR 0007 decision 18.)*
- The result of bisect does not say that an edit happened. In halving, the `steps` before it refer to the lists
  before it. In threshold, the `steps` are the answers that stand, in the order they now apply.
- A typo mended in a threshold point that was already answered drops that one answer: the point is asked again. The
  others stand.
- A refused edit loses the person's text: the screen is as it was, with a toast saying why. They open the editor again
  and start from the old text.
- Headless, `suspend` is not supported, so the pilot tests replace `edit_text`; the real suspend, the terminal the
  editor gets when the text came in on a pipe, and the file name are checked on a pty with a fake editor.

## Revisit when

- Undo across an edit is wanted in halving: keep each step with its list and rewrite them on an edit.
- A person loses a text to a refused edit more than once: open the editor again with the error at the top and their
  text.
- Mending a typo in an answered threshold point is common: replay by position when exactly one point changed.
- The skill needs to know the question was reworded, or to read the context: ADR 0010's first revisit line.
- A halving person wants a dropped option back: show the original list with the dropped ones marked.

## Evidence

- `tests/test_choose.py`: edit and pick from the edited list (the answer can be an option never sent); context gained
  and lost; brackets shown as written, in the screen and in the refusal toast; no list (one option, a repeated one,
  more than 24, blank, the editor failed, white space only) leaves the screen as it was; a 60-option list keeps
  scrolling and the keys line says `scroll`; `e` does nothing before arming or after a pick; keys ignored again after
  the editor; `join_options` round trip. On a pty, with the options piped in and a fake editor: the editor gets a
  terminal and `options.md`, and a key typed during it and right after it picks nothing.
- `tests/test_bisect.py`, halving: the editor is given the options still standing; the edited list is halved and the
  steps before the edit stay in the result; undo goes back no further than the edit, and a step after it can be
  undone; a reworded question keeps steps and undo; brackets as written; the no-list cases; a long list; not before
  arming or after the end; keys ignored again after the editor. Threshold: the answers given stand in the edited scale
  and the new point is asked; undo goes back through them; a point that is gone, reworded or put out of doubt by a
  reordered scale is dropped; an edit that settles every point ends the screen; the reworded question alone changes
  nothing else; brackets, the no-list cases, a long scale and the re-arm. One pty test per mode, with the same fake
  editor (a scale piped in, the yes before the edit kept, the new point asked).
- `tests/test_yesno.py`: `[b]`, `[e]` and `list[int]` in the question and the context, and in an edited question, shown
  as written.
- Checked on 2026-12-13 that the tests fail when the mechanism is removed, with 20 one-line mutations run each in a copy
  of the project (the copy's `src` first on `PYTHONPATH`, so the pty children ran it too): 19 killed. Choose and
  common: the re-arm, the empty-edit guard, the toast as markup, the 24 cap on an edit, `e` before arming, the card
  focus, the keys line refresh, the `show_keys` guard. Bisect: the steps kept before the edit, the history cleared, a
  reworded question clearing it, the result without the earlier steps, the focus, the keys line refresh, the guard,
  `e` before arming, the replay without the bounds check, the replay that does not end the screen, the answers not
  replayed. Yes/no: the question and the context as markup. One survives: returning an unchanged edit as a change
  rebuilds the same screen, so nothing observable differs; the comparison only saves the rebuild.
- The whole suite: 275 passed (188 before this work); the headless tests, 254, ran three times in a row with no
  failure; ruff check and format clean.
