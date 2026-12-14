# 0010: the `[e]` key on the yes/no screen, and the editor in the shared contract

Date: 2026-12-13. Status: implemented and tested (`decide-yesno`). Follows decision 3 of ADR 0001 and the first "Revisit
when" of ADR 0002. TODO task: the `[e]` key on yes/no.

## Context

The ranker was the only screen with `[e]` (ADR 0002). It needed a protocol (`/options`, `/edit`, a paused `--limit`
clock) because the engine owns the list and the terminal client only polls it. ADR 0002 said that a second screen with
`[e]` might move that protocol into the shared tool contract. The yes/no screen is the second. What was open:

- Does the screen need any of that protocol? It owns its own text and has no clock, so no.
- What does it edit? It has no options: the question and its context are all there is (ADR 0003).
- What does the skill read afterwards: the question it sent, or the one the person wrote?
- Choose and bisect are to get the same key, so the editor code must not live in one screen.

## Decision

1. **The editor is in `decide.common`**: `editor_command()` ($VISUAL, else $EDITOR, else `nvim`, split like a shell
   would, the same order as the ranker) and `ArmedApp.edit_text(text, name)`. It writes `text` to a file called `name`
   in a temporary folder, suspends the app (`App.suspend()`) so the editor owns the pane, and returns the file after.
   Choose and bisect call it with their own text; the protocol of ADR 0002 stays the ranker's.
2. **What is edited**: the question, a blank line, the context (just the question when there is no context). It is read
   back with the same `split_question` as the input, so a context without the blank line works too. The file is called
   `question.md`.
3. **The answer is to the edited question**: the screen shows the new text, and the result's `question` is its first
   line. No new field: the context is not in the result today and still is not, and the skill, which knows what it
   sent, can compare.
4. **An edit that gives nothing leaves the screen as it was**: the editor cannot start, it exits non-zero (`:cq`), the
   text is blank, or it only differs in white space. The first three say so in a toast (`App.notify`); an unchanged
   text says nothing.
5. **The keys are ignored again after the editor closes** (`arm()`, whatever came back), as ADR 0002 decided for the
   ranker. Keys typed in the editor's last moments wait in the terminal and reach the screen when it resumes.
6. **`e` is a letter while the "depends on what?" line is open**, and does nothing before the screen is armed or after
   an answer, like the other keys.
7. **A failure to start the editor is caught inside `with self.suspend()`, not around it.** Textual's `suspend` has no
   `finally`: an exception leaving it skips the resume and the screen is left dead, the terminal back in normal mode
   with nothing reading keys. Found by the first run of the pty test for a missing editor.

## Consequences

- Choose and bisect get the key by calling `edit_text` with their options as text and reloading what comes back. Which
  text and which reload is theirs to decide, as it was here: ADR 0012.
- The question and the context were shown as Textual markup, so a `[b]` in them vanished, in an edited question as in
  the original. Fixed afterwards (ADR 0012): they are plain text now.
- `f.sort_human_tui` (in `~/bin`) had the same fault in both of its places that run a program (the editor and the
  media player): the `try` was around `with self.suspend()`. Fixed on 2026-12-14: one method, `run_in_pane`, catches
  inside the block and both places call it. A pty test for each (a missing editor, a missing player) failed on the dead
  pane before the fix and passes after it.
- The toast is the only feedback. It times out by itself, so a person who looked away misses it; nothing depends on it.

## Revisit when

- The skill needs to know the person rewrote the question, or the edited context: add an `edited` field or the context
  to the result.
- Choose or bisect need something from the editor that `edit_text` does not give (a cursor on the changed line, a
  different file name per call): grow it then.
- Textual's `suspend` gets a `finally`: decision 7's workaround is no longer needed.

## Evidence

- `tests/test_yesno.py`: the new text and context shown and the JSON `question` the edited one; a context gained and
  lost; a failed, blank and unchanged edit; `e` as text in the "depends" line; no `e` before arming or after an answer;
  keys ignored again after the editor (closed and failed); the editor order. On a pty, with the question piped in and
  a fake editor: the editor gets a terminal and the file `question.md` with the question, `y` typed during it and right
  after it answers nothing, a later `n` does; and an editor that cannot start leaves the question as it was and the
  screen working.
- Checked by hand on 2026-12-13 that the tests fail when the mechanism is removed: the re-arm (a pilot test and the pty
  test), the reload (four tests), the catch inside `suspend` (the pty test for a missing editor timed out on the dead
  screen, before the fix).
