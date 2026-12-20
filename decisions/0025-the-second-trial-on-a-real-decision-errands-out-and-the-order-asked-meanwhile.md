# 0025: the second trial on a real decision: errands out, the order asked meanwhile, and what it found that ADR 0024 did not

Date: 2026-12-19. Status: proposed; records one trial and what each of its findings asks of the skill; no skill text, code
or test changed here. Follows ADR 0024 (the first trial, which ran before the tree machinery of ADRs 0019 to 0023 existed)
and ADRs 0014 to 0023 (the tree, its ranking, its errands, `decide-tree` and `decide-graph`). TODO task: `tree: try: use it
on one real decision and record how it went in an ADR`.

Note (2026-12-20): finding 3's proposed text is in the skill (ADR 0007 decision 27), tried once on a made-up case.

## Context

The skill was tried a second time on a real decision, on the night of 2026-12-18 to 19, this time with a tree file kept
from the first question. **As in ADRs 0017 and 0024 the decision is the person's own and private, and this repo is public,
so only its shape is given**: a personal decision with a date about two months away, a rule about to change, someone
else's position tied to it, and every way forward hanging on an answer from outside (an offer, a body's endorsement, an
official decision already pending, an adviser's reading). The tree file and the record belong to the person and are in a
folder outside this repo (they chose it); the trial's scratch log is in `/tmp` and may not outlive a reboot. Neither is
copied here.

How the trial was run:

- **The skill loaded through the Skill tool from its symlink**, and its screens were on `PATH`, so each ran as
  `decide-open -- decide-<screen> ...` with `DECIDE_SPLIT` passed on the call (ADR 0007 decisions 14 and 19).
- **Setup was one form, the model's own step.** Before the first question, the author's form tool asked three things:
  which decision, where the files go, and whether to use the author's split helper. The skill has no such step (ADR 0024
  finding 1, whose task is open). The decision's name was to come in the form's free-text box, which was left empty, so a
  second chat turn was needed to get it. *(2026-12-20: the step is in the skill, ADR 0007 decision 26.)*
- **The person's words, in order:** the task as handed over; a correction that the skill, not they, should help find
  options when none are given; the decision, in a sentence ending in "?"; a go-ahead to use that sentence for the trial.
- **19 screens in the pane, 22 `decide-tree` runs.** One send-now yes/no, one unknown asked as a yes/no, seven
  placements ("is this ending acceptable?"), nine pairs ("which is better?") and one placement answered "depends" that
  split an ending. The reader refused the file once (exit 2: a look-up with no `source`); every other run exited 0 with 0
  gaps and 0 contradictions. The file ended at 31 steps, 5 unknowns, 7 outcomes, 10 cells and 16 order rows.
- **Look-ups:** the person's own notes and earlier sessions (rule 3), several web searches, and one page read through a
  fetch agent.
- **How it ended: not at a stop.** After the ninth pair, `decide-tree` returned `next` null, `stop` false and five unknowns
  in `waiting`. The skill says to say what is awaited and end with no question, and the interview did. **No final
  question was asked and no Decision was written**; that half of the skill (the stop test on a real decision, the final
  pick, the record) was not exercised, and waits for the errands.

Times, from the pane's `opened` markers and the answer files: the first screen (the send-now question) opened at 21:59
and was answered at 01:11, **3 h 12 min later**; the call moved to the background at the 10-minute cap and the notice
brought the answer. The other 18 were answered 11 seconds to 8 min 20 s after opening, 12 of them within a minute.

## Decision

1. **The trial is recorded as partial and useful**: the interview ran from "no options given" through errands, order
   questions, a ruling-out and a split ending, to its wait. Where the skill and the tree behaved as written, that is said;
   the stop and the record are not covered (Revisit when).
2. **Eight findings are not covered by any ADR or by the skill's text, or are evidence for one that is.** Each says what
   happened, the reading, and what the skill would say; the text is the follow-up tasks', not this ADR's.

### Finding 1: a "depends" or "I don't know" on an unknown loops

**What happened.** The model asked an unknown as a yes/no (does the person, or someone tied to them, hold another right
that settles it?). The answer was "depends" with the note "I don't know." The skill says a "depends" gives no fact: a step
with its note. The unknown was still the best-ranked, so the next `decide-tree` run returned it as `next` again.
**Reading.** A question the person cannot answer is not one to ask again; it is something to find out, which is an errand
(ADR 0021). The model changed the unknown's `cost` from `yesno` to `errand`, said so in a step's `note`, and sent it as
a request; the next run listed it in `waiting` and moved on. **Proposed text.** When the person cannot answer an unknown
("I don't know", or a "depends" whose note names no other fact), its `cost` becomes `errand`, a step's `note` says so, and
the request goes out; do not ask it again.

Note (2026-12-20): the skill text is changed (ADR 0007 decision 25). It sends the request by the errand rules, so the
send-now question still comes first when it has not been asked (ADR 0021 decision 4).

### Finding 2: a "depends" that names a fact splits an ending, and it worked as written

**What happened.** The ending "working for a new backer, with the next step to apply for again" got "depends", with the
note that a rule about to change would lengthen the wait for that step. **The model had found that rule in its own
look-up before the first screen and wrote the ending's words without it**; the person caught what the words left out.
SKILL.md's step 1 of "Each turn" ("an outcome that splits in two: edit the cells it touches and say so in a step's `note`") covered it:
two outcomes, one new unknown, two cells, the reader exited 0. The person then said yes to both halves, so the split cost two
screens and moved no `standing`. Its unknown (which half applies) **moved nothing on `standing` at any point, not even
with all 16 order rows in**: `decide-tree` said both answers leave the same options standing, and `decide-graph` marked it
"the order does not say" to the end. **The model's own expectation was wrong**: when it first read the graph, its log
noted that this errand would move nothing "until the pair on the ten-year ending is answered"; that pair and two more
were answered, and the final graph still said the same. **Reading.** Nothing to change in the text. The fault was the
wording of the ending, not the rule. Why the unknown stays at zero is the model's reading, not checked in the reader:
it matters only together with another unknown (an outside offer; the half decides which of two options is better once the
offer is in), and each unknown is scored alone. Evidence for ADR 0014's ranking, noted (Revisit when).

### Finding 3: a look-up can end silent, and a first look-up can be second-hand

**What happened.** The fact that decided the split came first from a standard search: advisory firms' commentary. The
rule's own explanatory text needed a page read through a fetch agent; it confirmed the change and the one exception, and
was **silent on both points the decision turned on** (an application already submitted and undecided, and a change of
position before the end). The tree has no row for "looked up, not answered". The model recorded the look-up with a note
saying what the source did and did not settle, then made the open point an errand (an adviser's reading), to be sent in
one message with another errand to the same adviser.
**Reading.** Rule 3 says facts are looked up, not from where, and not what a look-up that does not answer becomes.
**Proposed text.** For a fact the choice turns on, read the rule's own text and say whether the source is first-hand or
commentary; when it is silent on what the choice turns on, write it as a look-up whose `note` says so and make the open
point an errand, with its request grouped with any other errand to the same party.

### Finding 4: two of the errands are the options' own actions

**What happened.** Of the five unknowns left waiting, two ("does anyone offer me this?", "does a body endorse this?") are what
working on those options consists of, and one (an official decision already pending) can only be waited on. The send-now
question (ADR 0021) was asked once and answered yes, after the 3-hour gap, so it started work on two options before the
person had placed any ending. **Reading.** The skill's text handled it: an errand is asked once, sent as a request, and
the answer holds for the session. What it does not say is that a yes can mean starting an option. Noted and left; nothing
yet shows it mattering.

### Finding 5: with no order said, every candidate tied, and nine pairs moved nothing

**What happened.** The person said no order at the start, so all 25 candidates tied and `next` came by cost and then by
the outcomes' place in the file. Eight placements came first, one of them an ending anyone would accept. **One**
answer changed `standing` (the second "no" to a bad ending ruled an option out by dominance); **none of the nine pairs
did**, and each run said so ("moves nothing yet"), as the skill says to. The person was told, and answered every
pair. **Three of the nine pairs were implied by earlier
answers** (each by a chain of two or three of them); the tree asks them anyway, since ADR 0019 decision 6 reads no
transitive closure. The person was told each followed from the chain and offered "take the chain"; they did not take it
and answered each of the three in under a minute. **The person's own tasks point the other way from "they accepted the
screens".** Within minutes of the last pair, two tasks of theirs appeared in TODO.md, both about this skill and both
in progress: one asks for a sorting screen in place of the a/b keystrokes for the order of preference
(the pair screens), the other that the next question be prepared before the current answer is in, so that the flow feels
more responsive. Whether the trial prompted them was not asked; the timing (an empty task line was committed 3 minutes
after the last pair) is the only evidence. **Reading.** Evidence for ADR 0019 decision 6's and ADR 0020's closure
measurements, on one real decision: 3 of 9 pairs. And, on timing alone, a hint that nine pair screens in a row felt slow
or clumsy (the first task proposes a screen that takes the order at once). Both tasks exist; none is added here. No change proposed to the closure (Revisit when).

### Finding 6: a ruling-out rests on rows the person never saw

**What happened.** An option ("leave") was ruled out once the person had said that both ways of ending up elsewhere were
not acceptable: the tree read the two as one class, since the person had not ordered them, and found another option never
worse and sometimes better. The endings' words and the cells that lead to them (that a "no" from an outside party leads to
a forced exit) were the model's drawing, written into the file with a step's `note` saying so, and not shown to the
person. The skill's rule 5 was followed: the ruling, its reason and the invitation to correct it ("if being forced out is
worse to you, say so and I'll replace the row") were in the chat; none came. The ruling's named dominator changed between
two runs (it names one, the first it finds), so the line has to name the latest run's. **Reading.** The rule worked; the
drawn cells are the model's reading, and the "no" to a bad ending that removed an option took 11 seconds. Noted and
left; revisit if a person disowns a ruling.

### Finding 7: `decide-graph` is not in the skill, and its output runs long

**What happened.** The skill does not mention `decide-graph` (the open task `skill: decide-together: say the graph can be
shown, ...` is about this). It was run twice, shown to the person as it came out, and read: the outline is 20 to 21 lines
and 3.2 to 3.5 thousand characters, and **every branch repeats every option's name in full**, so the longest line is 303
characters. It showed what the chat had said less plainly: the ruled-out option with its dominator, what each errand's
two answers would leave standing, and (the second time) that the order questions were all asked. **Reading.** Useful to the
person as a state-of-play after the first order answers; the repeated names are the cost. No new task: this is evidence for
the one that exists.

### Finding 8: the first two trials' findings came up again

**What happened.** (a) The person asked for the options to be discovered rather than supplied (ADR 0024 finding 2: the task is
open; the model's own opening question had asked for the decision and its options in one, which broke rule 1). (b) The
decision came as "what should I do about ...?", which ends in "?": under the author's global rules that is a question to
answer, so the model answered read-only and did not start; the person then said "let's use this question to test the
skill". That is ADR 0024 finding 3's "should I?" in other words, and the author's collision of ADR 0024's last bullet;
the person's go-ahead resolved it without saying whether they wanted a view. (c) The 10-minute cap on a screen (ADR 0024
finding 4) came back on the first screen, although the chat had said a pane was opening and what it asked; the 3-hour
gap was at night and is unexplained. **Reading.** Nothing new beyond a second
occurrence; the staging (the person was asked for a decision to try) weighs on (a) and (b) as in ADR 0024.

3. **Two follow-up tasks are added, for findings 1 and 3**, and a third to resume the trial when the errands return.
   Findings 2, 4, 5, 6 and 7 are noted; finding 8's items belong to ADR 0024's tasks.
4. **Three smaller things are noted and left**, since nothing yet shows them repeating (plan iteratively):
   - Reading `decide-tree`'s JSON each turn needed a small helper script (the author's `h.prefer_scripts` hook refused six
     lines of inline Python once); the skill offers no summary of it.
   - The setup form's free-text "name the decision" box was left empty, so the decision came a turn later in chat; a choice
     of "named in the notes" with nothing in the notes is a form fault, not the skill's.
   - Several of the model's own rows (`note`s of "model grown") are in the file next to the person's: they are marked as
     the model's, and `decide-tree` does not tell the two apart. Whether it should is not asked yet.

## Alternatives

- **Wait for the errands, then write one ADR for the whole trial.** Rejected: the answers take days or weeks, the findings
  above are already known, and the stop is a separate check (the resume task).
- **Write the skill text now.** Rejected, as in ADR 0024: the skill's changes go through ADR 0007's amendments, one task each.
- **Close the order by transitivity in `decide-tree` now.** Rejected: ADR 0019 decision 6 chose against it and this is one
  decision; it is recorded as evidence.

## Consequences

- The tree and its errands are shown to work through a real interview up to the wait: the reader, the ranking, the
  send-now question, the ruling-out and the split all behaved as the skill and the ADRs say, with one gap (finding 1)
  that sent the interview in a circle until the model made the unknown an errand.
- A model that finishes the interview at `next` null with errands out leaves a private file with unanswered requests and no
  record. The person has to send the requests (the model cannot) and bring the answers back, and the second session finds
  the file only if the person points to it, as the skill says.
- ADR 0007's revisit line on running the screens unprompted is partly answered: the model used `decide-open` with the
  split it was told, from `PATH`, and the 19 screens exited 0.

## Revisit when

- The errands come back: resume the interview in a second session and run it to `stop`, the final question and the
  record (the task added with this ADR). Read whether the skill's text finds the file, whether the ranking asks anything
  after the answers, and whether `stop` says the answers settle it.
- A second real decision with a "depends" or "I don't know" on an unknown: whether finding 1's text is enough.
- A second decision where the order is not given and an interview reaches its pairs: whether three implied in nine repeats,
  and so whether ADR 0019 decision 6 should close the order.
- An unknown that matters only together with another keeps scoring zero (finding 2): read the reader on a second
  decision where two errands are out, and see whether ADR 0014's ranking should look at pairs of unknowns.
- A person disowns a ruling-out: show the cells to the person before the first one.
- Findings 2 and 3 on a decision with no outside rule to read.

## Evidence

- The trial's scratch log (each question, its time, the tree's `next`, `waiting` and `ruled_out` per run), the 22
  `decide-tree` results and the graph outputs, and the session's transcript were read. None is in the repo; the tree file
  and record are the person's, outside it.
- The times are the pane's `opened` markers against the answer files' modification times; the counts of screens, runs, rows
  and exits are the log's and the file's (`grep -c` of each table).
- Checked against the skill: rule 1, rule 2, rule 3 and rule 5; the paragraphs on a "depends", on errands (send now, the
  request, `waiting`) and on the order questions; the Stopping section (`next` null with errands out); the symlink and
  `PATH` install of ADR 0007 decisions 14 and 19.
- Not done, and what limits the result: **one decision, one person, staged, one night.** The model's own notes in the tree
  file and the log are the source for what the model drew; the person confirmed only their answers. The interview did not
  reach its stop, so what `stop`, the final question and the record do on a real decision is unknown.
