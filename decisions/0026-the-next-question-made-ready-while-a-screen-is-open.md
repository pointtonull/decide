# 0026: the next question made ready while a screen is open: `decide-tree --ahead` and screens run in the background

Date: 2026-12-19. Status: proposed; the tool and its tests are written and pass, the skill text is written, and **no model
has run the new text yet** (Revisit when). Follows ADRs 0014 to 0023 (the tree and `decide-tree`), ADR 0007 decisions 12,
15 to 19 (the opener, the tree file, the errands, the edit key), ADR 0024 finding 4 (the 10-minute cap on a call) and ADR
0025 finding 5, where the task came from. TODO task: `skill: decide-together: some effort should be made to make it async;
pre-emptively prepare the next question before the answer for the current one is in; to make the decision flow feel more
responsive`.

## Context

Each turn of an interview with a tree file runs the same way: the model opens a screen in the foreground and is blocked
until the person answers; then it reads `answer.json`, appends the step and rows (Edit), runs `decide-tree`, reads the
result, composes the two lines between questions and the next screen's input, and opens it. The person waits for the
last part with a closed pane. ADR 0025 recorded how long they take to answer (11 seconds to 8 min 20 s, 12 of 18 within a
minute); **it did not record the gap from an answer to the next pane opening, so there is no baseline** and this ADR
cannot say how much of the interview that gap is.

What can be known in advance is not the answer but the question after each possible answer. A yes/no or a pick has a few
labels, and `decide-tree` on the file with a label written is what the model would run once it is. So the model can do
its composing while the pane is open, for every label, and use only the one that comes. That is not answering for the
person (rule 4): nothing is written to the file for an answer not given.

The foreground call stands in the way: `decide-open` returns when the pane closes, and the model cannot work meanwhile. The
completion notice of a background call was probed on 2026-12-19: it carries a summary (task id, output file path, "exit
code 0") and **not the command's output**, so the answer has to be read from `answer.json`.

## Decision

1. **`decide-tree FILE --ahead ID|next` adds an `ahead` key** and leaves the rest of the result as it was. For the open
   question `ID` (or `next`), `ahead` is `{id, kind, question, then}`, and `then` has one entry per answer: `{answer, says?,
   stop, best, standing, ruled_out, contradictions, waiting, next}`, the reading the file gives once that answer is written.
   - **How:** an unknown's answer is a fact appended in memory; a placement's `yes` and `no` are `acceptable` and
     `not_acceptable`; a pair's `better`, `worse` and `same` are the one statement each says (`says`). The skill asks pairs
     as a `decide-rank` run since ADR 0007 decision 20, so it prepares none; the tool still reads them. The tree is not touched (`dataclasses.replace` on a copy) and nothing is written anywhere.
   - **`next` of an entry** is that state's next candidate with its `answers` and `passed_over`, or null.
   - **One level only.** The branches of the branches are not read.
   - **Errors, exit 2:** an id that is not an open question (the message lists them), and `next` when there is none.
   - **No gate on cost in the tool**: it reads any open question. The skill limits what it prepares (decision 2).
2. **With a tree file the skill runs each screen after the session's first as a background call**, and prepares while it
   is open: for each answer whose next question goes on `decide-yesno` or `decide-choose`, the input file and the two
   lines (`$dir/<answer>.in.txt`, `$dir/<answer>.say.txt`), all written in one call. A stop, a contradiction, a null
   `next`, an errand, a look-up, a threshold, a ranking and a pair get nothing: they are a full turn. The reply ends with
   the call; the screen is the question. **The first screen runs in the foreground**: with no pane (`DECIDE_SPLIT`
   unset, no terminal) `decide-open` exits 3 at once, and a background call would end a reply with no question and no pane.
3. **At the notice the model checks before it uses anything:** `answer.json` read; exit 0 (any other status goes by the
   exit-status paragraph, a person who went away included); `question` the one it sent
   (decision 18's edit rule); `answer` one of the answers in `then`; then the step and rows are written as always and
   `decide-tree FILE --ahead next` run. The prepared screen opens only if `stop` is false, nothing contradicts and the
   question to ask has the prepared id. That one run is also the next round's look-ahead. Anything else is a full turn
   from step 3 of the text, with the run's result in hand.
4. **One pane at a time. Chat typed while a pane is open is a turn of its own**: a line, no screen; if it changes the
   file, nothing prepared is used, and the pane's answer is to the question as sent.
5. **No tree file, no background:** the screen runs in the foreground with the longest Bash timeout, as before; so it does
   where a call cannot run in the background, or the person asks for it, with nothing prepared.
6. **The text says what this saves:** the model's time to compose the next screen, not the tool calls, and only when the
   answer is the usual one.

## Alternatives

- **A foreground screen, with the next screens prepared before it opens.** Rejected: the preparation then comes before the
  pane opens, so it lengthens the wait it was meant to hide, and preparing the screen after the next one needs the look-ahead
  of each look-ahead (two levels, (1 + answers) squared plain readings).
- **A driver script that opens the screen and, on the answer, runs the prepared next one.** Rejected: opening a pane is the
  skill's business, never a tool's (CLAUDE.md), and the next screen's wording and context are the model's to write (rule 2).
- **`cat answer.json` after `decide-open` in the same command, so the notice carries the answer.** Probed, and dropped: the
  notice does not carry output (Context).
- **Per answer, a ready-made rows file appended at the notice.** Not built. It would save the Edit round trip, but picking
  the file from `answer.json` in one shell call needs `jq` or a script, and neither is assumed on the person's machine;
  the rows would be text written before the answer, which the checks of decision 3 would have to precede anyway.
- **A second pane opened hidden, to be shown on the answer.** Rejected: two open questions break rule 1.
- **Reading the answer to prepare for it (a guess).** Never: rule 4.

## Consequences

- **What it saves is the composing, and what it does not is the round trips.** After a notice the model still reads
  `answer.json`, edits the file, runs `decide-tree` and opens the screen: three or four calls. Whether the saved composing
  is enough to feel quicker is not known (Revisit when).
- **The cost of the look-ahead** is about one plain reading per answer: `evaluate` took, on a table of n unknowns with
  two answers each, 0.00 s against 0.01 s at 6, 0.01 s against 0.03 s at 9 and 0.14 s against 0.27 s at 12 (4096 states,
  the biggest table the reader takes), about (1 + answers) times a plain run.
- **Branches not taken are paid for**: for a yes/no, two prepared screens and two pairs of lines, one used. They are
  words the person never sees.
- **A wrong prepared screen is the risk the checks are for**: the person edits the question with `e`, types in chat, or
  answers "depends". Each ends in a full turn, so the worst case is the old flow plus the time spent preparing.
- **A quick answer can make the new flow slower than the old one.** The model prepares while the pane is open, and a
  notice reaches it only once the turn is over, so a person who answers in 11 seconds (ADR 0025's fastest; 12 of its 18
  answers came within a minute) waits for all of the preparation, every branch's, before the old flow's calls start. The
  text asks for the files in one call to keep it short. Whether the average turn gains or loses is not measured.
- **The skill grows by about 32 lines and 3.2 KB**, a new section of 29 lines and 2.9 KB and two edited places (the
  skill's amendment is ADR 0007 decision 21; decision 20 there is ADR 0027's).
- **A background screen needs the model to end its reply on the call and wait for the notice.** If a session does not
  deliver notices, the interview stalls: the text's fallback is the foreground flow, which the person can ask for.
- **"Ask the rest first" prepares nothing.** `ahead` gives each branch's `next`, which in that mode is the unsent errand
  again, not the first question that is not an errand, so the text finds nothing to prepare and the turns go as before.
- **Overlap with an open task** (`say in one chat line that a screen is opening and what it asks, before the call that
  opens it`): that line is the reply's end, which this text also ends with the call. ~~Nothing here decides it, and the
  task stays as it is.~~ Decided on 2026-12-20 (ADR 0007 decision 22): the line comes just before the call, and a prepared
  screen's `say.txt` ends with it.

## Revisit when

- **A trial with this text:** read the gap from each answer file's modification time to the next pane's `opened` marker,
  against ADR 0025's log if it is kept. If the gap does not shrink, or the model prepares and then ignores it, drop the
  text and keep `--ahead`, which costs nothing when unused.
- **The three or four round trips are what is felt slow:** a command that takes `answer.json` and the prepared rows and
  does the append, the run and the check in one call.
- **The trial shows quick answers waiting for the preparation:** prepare nothing for a yes/no the person answers in
  seconds, or only the branches that are not a stop.
- **"Ask the rest first" is common:** have `ahead` name, per branch, the first candidate that is not an errand.
- **A threshold, a ranking or a send-now question is asked often enough** that a full turn after each one is felt.
- **The notice of a background call changes** to carry the output: the Read of `answer.json` can go.

## Evidence

- **The probe of the notice** (2026-12-19): a background `printf` and `cat` ended with a notice naming the task, its output
  file and "exit code 0"; the printed text was not in it.
- **Tests:** `tests/test_tree.py` has 10 for `--ahead` (no key without it and the rest unchanged; an unknown, a
  placement and a pair each equal the file with the row written; a question that is not `next`; the two errors; the
  next question's `answers`; the tree left alone; the CLI flag and its error; a table of twelve unknowns).
  `tests/test_skill.py` has 3: for four states of the skill's own example (the weekend with and without the order, a
  placement, a pair as a rank run of two) **every branch equals `evaluate` of the file with the step and row the text says to write for
  that answer**, so the text and the reader cannot drift apart. **The full suite passed on 2026-12-19: 624 tests**
  (465 when this work began; the others are these 13 and the rank screen's, ADR 0027's).
- **On the skill's example** (`--ahead next`): `next` is the weekend; `free` leaves `diy` and `hire`
  standing, the quote waiting and the placement of "painted by the painter within budget" next; `busy` stops with `hire`
  best and `diy` ruled out by it.
- **Not run:** a model on the new text, and any measure of the gap in Context.
