# 0003: the yes/no screen, and the contract every screen shares

Date: 2026-12-06. Status: implemented and tested (`decide-yesno`). Follows decisions 1 and 5 of ADR 0001. TODO tasks:
the yes/no screen; the `pyproject.toml` with a pilot test harness.

## Context

ADR 0001 said tools are plain CLIs, "options in (file or stdin), JSON out (`--output`)", and that the skill blocks on
each until it exits. It did not say what the files look like, what the exit codes mean, or how a screen that reads its
text from a pipe can still read the keyboard. The yes/no screen is the first one built, so whatever it does, choose and
bisect will copy. The pieces that made it a design question and not a screen with three keys:

- One key answers. A `y` or `n` typed ahead for the pane before (or into the editor just before this one) would answer
  for the person. The ranker has a guard for this (`ARM_SECONDS`); a screen where a single key is the whole answer needs
  it more.
- Textual reads keys from fd 0. With the question piped in, fd 0 is the pipe and the screen would never see a key.
- A skill that blocks on a pane has to tell "answered", "gave up" and "broke" apart, and must never read a half-written
  or stale file as an answer.
- A bare "depends" gives the skill nothing to act on.

## Decision

1. **Input** is text from a file argument or from stdin (`-`, the default). The first line is the question, shown in
   bold; the rest is context, shown dimmed under it. Empty or unreadable input is refused before any screen opens.
2. **Output** is a JSON file given with `--output` (required: the screen draws on stdout, so stdout cannot carry the
   result). For yes/no:
   `{"screen": "yesno", "question": "<first line>", "answer": "yes" | "no" | "depends", "note": "<text>" | null}`.
   `note` says what "depends" hangs on and is `null` for yes and no, or for a "depends" confirmed empty. The file is
   written whole, to a temp file in the same folder and renamed over the target.
3. **Exit codes**: 0 answered (the file is written); 1 cancelled with `q`, esc or ctrl+c (nothing is written); 2 the
   input is unusable; 3 the output or the terminal is unusable (nothing was asked). The output folder is checked before
   the question is shown, so an answer is never lost to a path that was wrong from the start. If the write still fails
   after an answer, the JSON goes to stderr.
4. **A cancelled screen leaves no file.** The skill uses a fresh path for each question; the tool does not delete what
   is already there.
5. **Keys**: `y`, `n`, `d` (also capitals). `d` opens a one-line "depends on what?"; enter confirms it, empty included,
   and esc closes it and returns to the question, so a mistaken `d` is undone. While the line is open every printable
   key is text. `q` and esc cancel. ctrl+c cancels too.
6. **The arm delay**: keys that answer are ignored for `DECIDE_ARM` seconds (default 0.6) after the screen mounts.
   Cancelling with ctrl+c is never delayed. Once an answer is given, a second one is ignored until the screen closes.
7. **The keyboard** is re-pointed at `/dev/tty` (`dup2` onto fd 0) by the entry point whenever stdin is not a terminal,
   and only there: the headless tests never touch the real terminal, and an editor started by a screen will inherit a
   working fd 0. If `/dev/tty` cannot be opened the command fails with exit 3 instead of showing a dead screen.
8. **Shared code** lives in `decide.common` (exit codes, the arm guard as `ArmedApp`, reading input, writing the
   result, the dark theme); each screen is one module with its own `main`, registered as `decide-<name>` in
   `pyproject.toml`.

## Consequences

- Choose and bisect get the contract for free: they return a dict from `ArmedApp.exit(...)`, name their `screen`, and
  `run_app` does the rest.
- "Depends" costs the person one extra line only when they choose it.
- The question has no place for options, so the `[e]` key (decision 3 of ADR 0001) has nothing but the question text to
  edit here. It is not built: it is its own task. (Built since: see ADR 0010.)
- A screen started with its stdin at the end of a pipe works only where a terminal exists (a pane, a window). That is
  where the skill runs it.

## Revisit when

- A "depends" note turns out to need more than one line, or the skill asks "on what?" anyway.
- A cancelled screen's missing file proves hard for the skill to tell from "still open": consider a result with
  `"answer": null`.
- `AskUserQuestion` gains a "depends" option with a note: the screen loses its reason to exist.
- Another screen needs a key the arm delay should not block: the guard would become per-action.

## Evidence

- `tests/test_yesno.py` (28 tests): each key; the note taking `y`, `n`, `d`, `q` as text; esc back and cancel; the arm
  delay (nothing answers or cancels before it, ctrl+c does); one answer only; atomic write; empty, missing and
  unwritable input and output; and the real command on a pty, with the question as a file and piped in, and a cancel.
- Checked by hand on 2026-12-06 that the tests fail when the mechanism is removed: arm guard (always armed), the
  `/dev/tty` re-point (the piped run never sees a key and times out), esc cancelling instead of going back, the
  one-answer guards, the atomic write leaving a temp file.
- Textual 8.2.8: `LinuxDriver` takes `sys.__stdin__.fileno()` when it is built, which is why the re-point must come
  before the app starts.
