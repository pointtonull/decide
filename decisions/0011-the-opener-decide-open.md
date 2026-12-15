# 0011: the opener: `decide-open` runs a screen in a split, and the exit status comes back through a side file

Date: 2026-12-13. Status: implemented and tested; tried on a real split helper with commands that are not screens; no
person has answered a screen through it yet. Builds the opener that ADR 0005 proposed. TODO task: `skill: opener: run
each screen in a split, exit status through an rc file, caller's PATH passed on (ADR 0005)`.

## Context

ADR 0001 gave the skill the job of opening each screen in a split and blocking until it exits, and said the screens
never know about the split. ADR 0005 listed what a sibling tool learned doing the same: the exit status goes through a
side file, the status ends the wait, a new pane does not inherit the caller's environment, no split for no one, and the
opener is a small contract. SKILL.md said "none ships with this skill yet", so the skill could only ask in chat or hope
the person opened the pane.

What decided the shape:

- A screen exits 1, 2 or 3 on a cancel, bad input or no terminal, and a split helper keeps open a pane whose command
  failed. A cancel would leave the pane hanging, and the skill could not tell "cancelled" from "still open" (ADR 0003's
  revisit point).
- `decide-yesno` is on `PATH` only under `uv run` in this repo (`command -v decide-yesno` found nothing on 2026-12-07).
  A new pane starts from the terminal app's environment, not the caller's.
- The skill is published with the repo, so it cannot name the author's split helper.

## Decision

1. **`decide-open` is its own command** (`decide.opener`, entry point in `pyproject.toml`), not a flag of the screens:
   ADR 0001 decision 1 keeps the split out of them.
   `decide-open [--split CMD] [--away-after SECONDS] -- SCREEN [ARGS]`. The screen's own arguments, `--output`
   included, follow the `--`; the answer goes to that file as before, and `decide-open` reads none of it.
2. **The opener is `--split`, else `$DECIDE_SPLIT`**: a command that takes the shell line as its last argument, runs it
   in a second pane and returns when the pane closes. The contract is ADR 0005's. No opener ships: with none set,
   `decide-open` exits 3 and says what to set. It never falls back to this terminal, which in the skill's case is a
   Bash tool with no keyboard.
3. **The screen runs from a script, never as the opener's own process.** The script ends with
   `echo $? > rc.tmp && mv rc.tmp rc`, so the status appears whole, and it always ends with status 0 itself, so the
   pane closes. The opener's line is `/bin/sh <script>`: nothing for the opener's own command parser or the person's
   shell to misread. The script and the rc file live in a fresh temp folder, removed afterwards.
4. **`decide-open` exits with the screen's status**, so the skill reads the same 0 to 3 with or without a pane (ADR
   0003). Any other status passes through (127 for a screen not found in the pane). No status once the opener has
   returned means the pane was closed some other way: **1, a cancel**, as ADR 0005 said. An opener that returns
   non-zero without a status, or cannot be run, is **3**, with its exit code on stderr. A status wins over the opener's
   own exit code.
5. **The status ends the wait.** While the opener runs, the rc file is looked at every 0.2 s. Once it holds a status, an
   opener still running 2 s later is terminated, then killed. This handles a helper that keeps the pane of a failed
   command, and one that never returns after its terminal connection drops.
6. **The caller's environment is passed on, a few variables only**: `PATH`, `LANG`, `LC_ALL`, `LC_CTYPE`, `VISUAL`,
   `EDITOR`, `NVIM_APPNAME`, `XDG_*` and `DECIDE_*` (`DECIDE_ARM` included), as `export` lines, and the script goes to
   the caller's folder first (status 3 if that folder is gone). The `PATH` is what makes
   `uv run --project <checkout> decide-open -- decide-yesno ...` work: `uv run` puts the checkout's `.venv/bin` on the
   `PATH` of `decide-open`, and the pane gets it. The folder keeps a relative `--output` meaning what the caller meant
   (a new pane does not start where the session is).
7. **No pane for no one**: before opening anything, the keyboard's idle time (`ioreg`'s `HIDIdleTime`, macOS) is
   compared with `--away-after` (default 300 s, `$DECIDE_AWAY_AFTER`, `inf` never). An idle person gets exit 3 and a
   line on stderr, and the skill asks in chat (it already lists "the person is away" as a no-pane case). Where the idle
   time cannot be read (no `ioreg`), the person counts as present.
8. **SKILL.md and README name it** (the opener task's own words: "run each screen in a split"): the example runs
   through `decide-open`, exit 1 also means a closed pane, exit 3 also means no pane, and the paragraph that said none
   ships is replaced. ADR 0007 is amended (decision 12).
9. **No built-in opener** (tmux, iTerm2) and nothing of the author's: the author's own helper is set through
   `DECIDE_SPLIT` in the environment of the session that runs the skill, not in this repo.

## Consequences

- A cancel, an answer, bad input and a closed pane are four separate outcomes for the skill, and ADR 0003's
  `"answer": null` idea stays unneeded.
- Until `DECIDE_SPLIT` is set, a new user's skill asks in chat. The skill says so once. It works, with none of the
  screens' keys, which is the weaker half of what this repo is for.
- The pane's environment is a whitelist, so a screen run through `decide-open` does not see other variables of the
  caller (a token, say); it gets what the new terminal gives it. A screen that needs another variable would have to be
  added to the list.
- What a screen writes to its stderr (the reason behind an exit 2, say) appears in the pane and goes when the pane
  closes: `decide-open` does not capture it, so the skill sees a status and not a reason. Capturing it was not tried: it
  depends on which stream Textual draws on.
- If `decide-open` itself is killed (a Bash timeout, SIGTERM), the opener process is not ended and the pane stays, with
  a screen nobody reads. The skill uses a fresh folder per question, so a late answer cannot be taken for a later one.
- A person who closes the pane by hand gets a cancel (1), and the skill asks "skip, reword or stop?" (SKILL.md), which
  is what a cancel already does.
- The idle check is macOS only; on other systems the pane always opens.

## Revisit when

- A user without a split helper tries the skill: build a built-in opener for tmux and for the terminal they use, or
  point at one. (TodoNauta's has both; ADR 0005's revisit point says to depend on it once it is published.)
- A skill run needs the reason behind an exit 2 or 3: capture the screen's stderr in a file beside the rc file.
- A killed `decide-open` leaves a pane that matters: handle SIGTERM by ending the opener, which closes the pane.
- ~~The skill is installed away from a checkout (the `skill: install` task): the command may be on `PATH`, and the
  `uv run --project` line in SKILL.md goes.~~ Done 2026-12-15 (ADR 0007 decision 19): `uv tool install --editable .`
  puts the commands on `PATH`, and the line is gone. `decide-open`'s `PATH` reaches the pane as before (decision 6).
- The whitelist of variables misses one a screen needs.
- A person is seen to be asked in a pane while away, or refused a pane while present: the idle check's limit or its
  default.

## Evidence

- `tests/test_opener.py` (30 tests): each status 0, 1, 2, 3 and 127 coming out; the answer file written where the
  screen was told; a closed pane as a cancel; a helper that keeps its pane (`exec sleep 60` after the line) ended once
  the status is in, with its process gone; a status winning over a helper that exits 9; no opener, an opener that fails
  and one that is not there as 3, each with its message; `DECIDE_SPLIT`; the idle check (over and under the limit, the
  flag, the environment, a bad value, an unknown idle time, and `ioreg`'s text parsed); `PATH` reaching a pane started
  with `env -i`; the whitelist (`DECIDE_ARM` and `EDITOR` in, a made-up token and an invalid name out); the pane
  starting in the caller's folder; a folder that is gone giving status 3 from a script that still exits 0; awkward
  arguments (spaces, quotes, `$`, backticks, `;`) arriving whole; no temp folder left; and the real command on a pty
  with a real `decide-yesno` (an answer, a cancel) and `decide-choose` on one option (2).
- Checked on 2026-12-13 that the tests fail when the mechanism is removed, one change at a time except the last two:
  `PATH` and `EDITOR` out of the list (2 fail: the `PATH` test and the whitelist test), the `cd` removed (1: the pane
  starting in the caller's folder), and the opener never being ended together with the away check removed (3 fail: the
  helper that keeps its pane, caught by the first; the idle person and the `--away-after` flag, by the second). The
  restore of the first of those two was refused by the sandbox, so they ran in one pass. The status-3 script for a
  missing folder was written after review found the first version exiting without a status; it was not run against the
  old script.
- Tried live on 2026-12-13 with the author's own split helper (iTerm2), with `--away-after` at its default (the idle
  time read 1.2 s): a command that is not a screen exited 3 in the pane, `decide-open` exited 3 and its file was
  written; a second run wrote, from inside the pane, `command -v decide-yesno` (the checkout's `.venv/bin`, from the
  caller's `PATH`), the caller's folder and that stdin was a terminal. Separately, with a fake opener that runs the
  line in the same terminal (not the helper), `uv run --project <checkout> decide-open` run from another folder found
  the screen and kept that folder. A real screen was not left waiting for a person: no one was asked for a key.
- `decide-open` was written after reading the sibling tool's opener (its source and its ADR-052, 2026-12-07, and the
  opener again 2026-12-13), not copied from it.
