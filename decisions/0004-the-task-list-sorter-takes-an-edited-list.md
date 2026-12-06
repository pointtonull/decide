# 0004: `s.todo sort` takes the options edited with `[e]`

Date: 2026-12-06. Status: implemented in `s.todo` (in `~/bin`), tested, and run once against the real `f.sort_human`.
Resolves the second consequence of ADR 0002. TODO task: `s.todo: sort: accept the options edited with [e] in
f.sort_human`.

## Context

`s.todo sort` hands each section's open tasks to `f.sort_human` through files and read the result back, accepting it
only when it was the same lines in a new order; anything else was "the sort did not return the same tasks; nothing was
written". With the `[e]` key of ADR 0002 that is exactly what an edit produces: the engine restarts on the edited text
and writes that text, ranked. So the sort was discarded after minutes of comparing, and with it the edit.

Facts that shaped the answer:

- The engine gives no sign that an edit happened: its output is just the lines. A quit at the first question leaves an
  **empty** file (not a missing one), so "no lines" can come from a cancel as well as from a mistake.
- A task list holds three kinds of line (heading, one-line task, blank) and `s.todo` refuses to write anything else.
- The engine holds `- [b]` and `- [w]` lines in place, so an edit can hand back a line that is not an open task.
- `nvim`'s `,mtt` runs `s.todo sort Backlog` and shows only "Backlog sorted" on success; it drops the command's output.

## Decision

1. **An answer that is not a reordering is an edit, told by its content.** The engine never loses a line on its own
   (`bisect_sorted` returns every item, also on quit and past its `top`; the worker's error fallback is the full list),
   so a different set of lines can only come from `[e]`. Checked with a real sort of 31 lines, one of them twice,
   finished early with `q`: all 31 came back and nothing was read as an edit.
2. **The edited lines are the section's open tasks, in the order the sort ended with.** A line the edit removed is
   gone from the list, a new one is in it, a reworded one is replaced. Only the section that was edited changes; each
   section is its own sort.
3. **Refused, with nothing written:** an answer with no line (a cancel, never "delete everything"; the engine already
   refuses an emptied edit with 422), and any new line that is not `- [ ] text`: a heading, `- [x]`, `- [-]`, `- [b]`,
   bare text, an empty checkbox. The error quotes the lines and says the edit is not kept. The 200-character task limit is
   not applied: the user wrote the line.
4. **Say what changed.** `s.todo sort` prints, per section, `N removed, M added` and each line (a reword is one of
   each). It prints before the "file changed while you were sorting" check, because a refusal there would otherwise
   leave no record of the edit; that error then says the verdicts are remembered and the edit is not.
5. **Lines are compared stripped**, as the engine writes them, so a task with a trailing space is not a phantom edit.

## Consequences

- A task deleted in `[e]` is deleted from `TODO.md`. The report names it and git has the rest; there is no
  confirmation, because the user just did it on purpose in an editor.
- The permutation check is no longer a net for an engine bug that drops lines. It was the only one; decision 1 is the
  argument for removing it.
- Through `,mtt` the report is not seen (see Context). The reloaded buffer shows the result, except when the buffer had
  unsaved edits meanwhile: `keep_edits` then puts the buffer's own lines back over the sorted file, which overwrites
  the `[e]` edit. A task in the list covers each of the two.
- An edit is lost when the sort is refused, in any section (file changed, bad line, a cancel in a later section); the
  verdicts stay cached. The edits of the sections already sorted are printed first, and the error says they are not kept.

## Revisit when

- An engine change can drop a line without an edit: have `f.sort_human` say that an edit happened (an exit code or a
  side file) and relax the check only then.
- Someone wants a removed line to mean "leave it out of the comparison but keep it in the list": that needs a held
  marker, which the engine has for `[b]` and `[w]` only.
- An edited task must keep its verdicts although reworded: the cache identity needs a stable id (ADR 0002).

## Evidence

- `~/bin/tests/test_s_todo.py`: an edit written in the answer's order with its change recorded, an edit in one section
  leaving the other alone, an edit that leaves one task, an empty answer, seven kinds of bad line, the CLI report, a bad
  edit leaving the file as it was, the report surviving a "file changed" refusal and a refusal in a later section, no
  report without an edit, a trailing space and a repeated line that are only reorderings. Run against the original
  `s.todo`, 18 of the 19 new tests fail (the repeated-line one only because the old `do_fmt` has no `edits=` argument);
  the 19th guards the silence when there was no edit. The 602 older tests pass on both.
- A real run, `s.todo sort` with the real `f.sort_human` over HTTP in a scratch folder with its own verdict cache:
  one answer, then `[e]` rewording one task, deleting one and adding one: the file and the report were as decided;
  the 31-line finish above; a quit at the first question: refused, file untouched.
- Backup made before editing: `s.todo.bak-2026-12-06`, in `~/bin`.
