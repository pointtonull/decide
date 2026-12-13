# 0005: what a sibling form tool teaches Decide: the split is solved there, the screens stay here

Date: 2026-12-07. Status: findings recorded, the opener proposed (built since: ADR 0011). Amended 2026-12-08: the author
chose to build the choose screen as planned (ADR 0006). Amended 2026-12-13: the opener is built as `decide-open`, with
no built-in opener for tmux or iTerm2 (ADR 0011). TODO task: `tui: TodoNauta made some progress on answer form, is it relevant here?`.

## Context

TodoNauta, another project of the author's (not public yet), built `tn ask`: Claude's questions, in the JSON shape of
Claude Code's `AskUserQuestion` (questions, header, options with label and description, `multiSelect`), become a markdown
form opened in an editor in a split next to the session. `( )` is pick one, `[ ]` pick any, the order of the lines is a
preference, `Notes:` is free text, a `★` marks the sender's recommendation, and saving sends the answers back as JSON. A
`PreToolUse` hook denies `AskUserQuestion` and points Claude at the form. It has been used live.

Two things in it touch Decide:

- ADR 0001 decision 1 gives the skill the job of opening each screen in a split and blocking until it exits. `tn ask`
  had to do the same and met problems Decide has not met yet.
- Its form does what the planned choose screen does (one or several of a list), plus ranking by order, notes, and
  options edited in place.

## Findings

1. **The split and the wait carry over; the code does not yet.** What `tn ask` learned, each mapped to Decide:
   - **The exit status goes through a side file.** The pane runs `sh -c '<command>; echo $? > <rc file>'`. A split
     helper keeps a pane whose command failed open, and a Decide screen exits 1, 2 or 3 on a cancel or an error, so
     without the wrapper a cancel leaves the pane hanging. It also answers ADR 0003's revisit point: after the pane is
     gone, a status of 1, or no status at all (the pane was closed some other way), is a cancel, and while the pane is
     there the screen is still open. Decide's results already go to `--output`, so the rc file carries only the code.
   - **The status ends the wait.** Once the rc file holds a status, a helper still running a moment later is ended
     (terminate, then kill). A split helper was seen to never return after its terminal connection dropped.
   - **A new pane does not inherit the caller's environment.** A new iTerm2 session starts from the app's environment,
     so `tn ask` runs its line from a small script that exports the caller's `PATH`, locale and its own variables. Decide
     has a sharper case: on 2026-12-07 `command -v decide-yesno` found nothing on the author's machine, since the screens
     only run through `uv run` in this repo. The skill has to call them by a path it knows, or they get installed.
   - **No split for no one.** `tn ask` does not open a pane when the keyboard has been idle for minutes (macOS's HID
     idle time); it exits and the question is asked in the chat instead.
   - **A long wait survives the Bash limit.** Seen live on 2026-12-07: a form left open past the 10-minute Bash timeout
     was moved to the background by Claude Code, and the answer arrived later as a task notification. ADR 0001's
     "long ones run as background calls" can rely on that.
   - **The opener contract** is small: a command that takes the shell line as its last argument and returns when the
     pane closes. A user's own split script and a built-in iTerm2 one (AppleScript, splitting the caller's own session,
     never the window in front) both fit it.
2. **The choose screen overlaps with the form, but not fully.** The form covers pick one, pick any, editing the options
   and a ranking. What it does not do is what Decide is for: one question at a time, a single key that answers, and no
   recommendation shown (the form puts the sender's `★` on screen; the skill gives none until asked). ADR 0001's revisit
   point "`AskUserQuestion` gains editable options or ranking" has not fired: Claude Code's dialog is unchanged, and the
   form is a separate tool that public users of this repo do not have.
3. **One input shape could feed both.** If the choose screen takes the same `AskUserQuestion`-shaped JSON (a
   `questions` list of one), the skill can hand the same spec to either tool, and a "depends" or a free note can come
   back in the same place as the form's `Notes:`. An input for the choose screen's own task, not a decision made here.

## Decision

- The skill's split follows the findings in 1: an opener command with the same contract, the exit status through an rc
  file, the status ending the wait, the caller's `PATH` passed on, no split while the user is away. A task of its own
  (`skill: opener: ...`), built when the skill needs to block on a screen.
- Nothing is shared with TodoNauta yet: no dependency (it is not published) and no copied module.
- Whether the choose screen is built, deferred until the skill has been tried, or dropped for the form, was left to the
  author. **Amended 2026-12-08:** built as planned (the author: "build the choose screen as planned"); its design is
  ADR 0006.

## Consequences

- The opener is Decide's own code, so the same mechanism exists twice for now.
- A cancel and a pane still open become easy to tell apart, so ADR 0003's `"answer": null` idea is not needed.

## Revisit when

- TodoNauta is published: depend on its opener instead of keeping a second copy, or extract one small package both use.
- The author uses the form and Decide's screens side by side and one of them stops being picked: drop it.
- `AskUserQuestion` itself gains editable options or ranking (ADR 0001's revisit point).

## Evidence

- `tn ask`'s source and decision log, read 2026-12-07: the form, the rc-file wrapper and its grace period, the opener
  contract and the built-in iTerm2 opener, the environment script, the idle check, and the live use with the Bash
  timeout.
- This repo: exit codes in `src/decide/common.py` (0 answered, 1 cancelled, 2 input, 3 output or terminal), the
  revisit points of ADR 0001 and ADR 0003, and `command -v decide-yesno` finding nothing on 2026-12-07.
