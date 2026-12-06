# 0002: editing the options of a running sort with `[e]`

Date: 2026-12-06. Status: implemented in `f.sort_human` and `f.sort_human_tui` (both in `~/bin`), tested. Follows decision 3
of ADR 0001. TODO tasks: back up and add the `[e]` key to `f.sort_human`; the `[e]` key in the terminal client; check
that a restart replays cached verdicts.

## Context

ADR 0001 decided that every screen has an `[e]` key that opens the options in `$EDITOR`, and that for the ranker the
edit restarts the sort and the verdict cache replays the pairs already answered. The second half was untested. The
pieces that made it a design question and not a keybinding:

- The sort is a Flask server plus one worker thread; the terminal client only polls `/next` and posts `/choose`. The
  client cannot edit anything itself: the engine owns the list.
- `--limit` is a wall-clock budget, and the task-list sorter that calls `f.sort_human` always passes one. Time spent in
  an editor would count against it, and an exhausted budget makes even a cached verdict raise.
- A verdict is cached under the identity of each of its two lines (the issue-tracker id when the line has one, else the
  whole stripped line), in canonical order. A reworded line with no id is a new identity.
- `q` and enter finish the sort, so a key typed as the editor closes must not reach them.

## Decision

1. **Two routes on the engine.** `GET /options` hands out the lines as given (held ones included) and starts the edit;
   `POST /edit` with `{"text": str|null}` ends it. `text: null` means nothing to change (editor failed, `:cq`, or saved
   untouched) and is still sent, because it is what ends the pause. A changed text restarts the sort: an exception
   (`EditRequested`) unwinds the bisection to the worker's loop, the same road as undo, and the loop re-parses and starts
   again. The cache then answers every pair whose two lines are unchanged.
2. **The `--limit` clock stops at `GET /options` and runs again at `POST /edit`** (`ComparisonBudget.pause/resume`,
   which shifts the start forward by the time paused). `GET /options` is refused with 409 when the sort is ending or out
   of time, so no editor opens for nothing.
3. **An edit is not an answer.** It does not go through `Arena.submit`, so the rules about quitting stay tied to real
   comparisons: quit before the first comparison writes nothing, and closing the pane after only editing cancels. An
   edit that leaves nothing to rank is refused (422) and the sort goes on.
4. **The client suspends itself** (`App.suspend()`) so the editor owns the pane, then waits like after an answer
   ("restarting on the edited options"), and re-arms the same delay the pane has when it opens (`ARM_SECONDS`) so stray
   keys from the editor's last moments are dropped. The editor is `$VISUAL`, then `$EDITOR`, then `nvim`, on a temp file
   called `options.md`.
5. **Image sorts are not editable** (the engine keeps no lines to edit); the page of the browser UI has no `[e]`.

## Consequences

- A restart replays what is unchanged and asks only about what is new or reworded. Checked with a real sort: pairs
  answered before the edit are never asked again, and the first question after it is the one that was open.
- The task-list sorter refuses a result that is not the same set of lines as its input, so an `[e]` edit made from it
  makes it discard the result. Using `[e]` there needs that check relaxed (a separate task); in a direct
  `f.sort_human` run the edited list is what is written.
- A duplicate line stays a pre-existing quirk of the sort (they share a cache identity); it is not made worse.
- Undo after an edit is coherent: checkpoints are sets of cache keys, not item lists.

## Revisit when

- A screen other than the ranker gets `[e]`: the protocol (`/options`, `/edit`, pause) may move out of the ranker and
  into the shared tool contract of ADR 0001.
- An edit is lost, or a sort ends at `--limit` right after one: the pause is wrong.
- A line reworded on purpose should keep its verdicts: the cache identity would need a stable id for lines without one.

## Evidence

- `~/bin/tests/test_f_sort_human_edit.py` (real engine, over HTTP): replay after an edit, the pause (an edit longer
  than `--limit`), no change, refused edit, quit after an edit, out of time, undo after an edit. Each of the first two
  fails when its mechanism is removed (pause disabled; cache cleared on restart), checked by hand on 2026-12-06.
- `~/bin/tests/test_f_sort_human_tui.py` (client): the `e` tests against a stand-in server, one on a real pty with a fake
  editor (suspend, the editor's keys, re-arm), and one with the real client and the real engine together. Removing the
  re-arm, or the `POST /edit` for an unchanged file, fails them.
- Backups made before editing: `f.sort_human.bak-2026-12-06` and `f.sort_human_tui.bak-2026-12-06`, in `~/bin`.
