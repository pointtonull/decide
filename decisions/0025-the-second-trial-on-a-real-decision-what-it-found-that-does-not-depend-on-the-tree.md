# 0025: the second trial on a real decision: what it found that does not depend on the tree

Date: 2026-12-19. Status: proposed; records one trial and the findings of it that outlive the tree layer; no skill text,
code or test changed here. Follows ADR 0024 (the first trial). **Cut 2026-12-29 (ADR 0028):** the trial was run with a
tree file kept from the first question, `decide-tree` and `decide-graph`, which ADR 0028 removes. Six of its eight
findings were about that machinery (an unknown the person cannot answer looping in the tree, a split ending, nine pair
screens moving nothing, a ruling-out resting on rows the person never saw, the graph's length) and are removed with it;
git has the whole text. Finding numbers are kept so that references to this ADR still point to the same thing. TODO task:
`tree: try: use it on one real decision and record how it went in an ADR`.

## Context

The skill was tried a second time on a real decision, on the night of 2026-12-18 to 19. **As in ADR 0024 the decision is
the person's own and private, and this repo is public, so only its shape is given**: a personal decision with a date
about two months away, a rule about to change, someone else's position tied to it, and every way forward hanging on an
answer from outside (an offer, a body's endorsement, an official decision already pending, an adviser's reading). The
record belongs to the person and is in a folder outside this repo; the trial's scratch log is in `/tmp` and may not
outlive a reboot. Neither is copied here.

How the trial was run: the skill loaded through the Skill tool from its symlink, and its screens were on `PATH`, so each
ran as `decide-open -- decide-<screen> ...` with `DECIDE_SPLIT` passed on the call (ADR 0007 decisions 14 and 19). Nineteen
screens ran in the pane (yes/no and `decide-choose`), with several web searches and one page read through a fetch agent.
The interview ended at a wait, not a stop: every way forward hung on an answer from outside. **No final question was
asked and no Decision was written**; that half of the skill (the stop, the final pick, the record) was not exercised.

Times, from the pane's `opened` markers and the answer files: the first screen opened at 21:59 and was answered at 01:11,
**3 h 12 min later**; the call moved to the background at the 10-minute cap and the notice brought the answer. The other
18 were answered 11 seconds to 8 min 20 s after opening, 12 of them within a minute.

## Decision

1. **The trial is recorded as partial.** Two findings stand without the tree: a look-up can end silent (3), and what came
   up again from ADR 0024 (8). The rest is removed (header).

### Finding 3: a look-up can end silent, and a first look-up can be second-hand

**What happened.** The fact that decided the choice came first from a standard search: advisory firms' commentary. The
rule's own explanatory text needed a page read through a fetch agent; it confirmed the change and the one exception, and
was **silent on both points the decision turned on** (an application already submitted and undecided, and a change of
position before the end). The model recorded the look-up with a note saying what the source did and did not settle, then
treated the open point as something to ask an adviser, and asked it in one message with another question to the same
adviser.

**Reading.** Rule 3 says facts are looked up, not from where, and not what a look-up that does not answer becomes.
**Proposed text.** For a fact the choice turns on, read the rule's own text and say whether the source is first-hand or
commentary; when it is silent on what the choice turns on, say what it settled and what stays open, and who could
answer the rest; neither commentary nor memory closes it. *(2026-12-20: in the skill. ADR 0007 decision 27 had it for
the tree file; since ADR 0028 it is the bullet "A look-up that stays silent" of "Choosing the next question".)*

### Finding 8: the first trial's findings came up again

**What happened.** (a) The person asked for the options to be discovered rather than supplied (ADR 0024 finding 2; the
model's own opening question had asked for the decision and its options in one, which broke rule 1). (b) The decision
came as "what should I do about ...?", which ends in "?": under the author's global rules that is a question to answer,
so the model answered read-only and did not start; the person then said "let's use this question to test the skill".
That is ADR 0024 finding 3's "should I?" in other words, and the author's collision of ADR 0024's last bullet; the
person's go-ahead resolved it without saying whether they wanted a view. (c) The 10-minute cap on a screen (ADR 0024
finding 4) came back on the first screen, although the chat had said a pane was opening and what it asked; the 3-hour gap
was at night and is unexplained.

**Reading.** Nothing new beyond a second occurrence; the staging (the person was asked for a decision to try) weighs on
(a) and (b) as in ADR 0024. For (c), the one chat line before a screen (ADR 0007 decision 22) is a cheap habit and not a
fix for the cap.

## Alternatives

- **Wait for the answers from outside, then write one ADR for the whole trial.** Rejected: the answers take days or
  weeks and the findings above are already known.
- **Write the skill text now.** Rejected, as in ADR 0024: the skill's changes go through ADR 0007's amendments, one task
  each.

## Consequences

- ADR 0007's revisit line on running the screens unprompted is partly answered: the model used `decide-open` with the
  split it was told, from `PATH`, and the 19 screens exited 0.
- The private interview this trial started has no tree reader any more (ADR 0028). Its record and notes are the person's,
  outside this repo.

## Revisit when

- A second real decision where a look-up of the rule's own text is silent: whether the bullet in "Choosing the next
  question" is enough.
- A second trial where a screen waits past the cap: whether a person missed an open pane, or the long first answer is the
  question and not the wait (ADR 0024's revisit line).

## Evidence

- The trial's scratch log (each question and its time) and the session's transcript were read. Neither is in the repo.
- The times are the pane's `opened` markers against the answer files' modification times.
- Not done, and what limits the result: **one decision, one person, staged, one night.** The interview did not reach its
  stop, so what the final question and the record do on a real decision is unknown.
