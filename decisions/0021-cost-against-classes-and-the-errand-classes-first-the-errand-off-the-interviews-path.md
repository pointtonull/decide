# 0021: cost against classes, and the errand: classes first and cost on ties, the errand on the dearest rung and off the interview's path, and one question to the person about when to send it

Date: 2026-12-14. Status: proposed; a simulation on random tables and the by-hand replay of ADR 0017 rerun with cost labels,
both with throwaway scripts kept outside the repo; no code, test, skill text or `pyproject.toml` changed. Follows ADR 0014
(decisions 4 and 5), ADR 0017 (decision 7, the conflict this settles) and ADR 0019 (decision 7, an errand out; decision 10,
which this amends). TODO task: `tree: evaluate: a place for an errand (a fact only the person can fetch, taking days) in
ADR 0014 d5's cost order, and cost against classes when they disagree (ADR 0017)`. Written beside ADR 0020 (order questions);
the two touch only in the tie-break of decision 1.

Note (2026-12-14): built in `decide-tree` and the tree file reader (the `cost` field, the tie-break, an errand out as
`waiting`); the readings the code settled are in ADR 0022. A tie is broken by cost only when every question in it has
one, which is how "absent means no tie-break" (decision 5) is read.

Note (2026-12-14): the skill text is changed (ADR 0007 decision 17): the ranking replaces "cheap filters first", and the
question about sending an errand (decision 4) is a `decide-yesno`, asked once per session.

## Context

ADR 0014 decision 5 says two things about cost. Cost is an order (a look-up, a yes/no, a choice, a threshold run, a
ranking) and breaks ties. And when a dearer question would leave fewer classes than a cheaper one, "the cheaper goes first
as today", and the skill says what it passed over. ADR 0017 decision 7 replayed the trial's table and found the two
sentences give different orders: after Q1, W (a yes/no, then a pick; 3 classes in the worst answer) against Y (an errand; 2
classes). Classes first asks Y before W; cost first asks W first, as the model did. It also found that the cost order has
no place for an errand, a fact only the person can fetch, which takes days and can be answered later while the screens
go on. ADR 0019 decision 7 already writes an errand out as a step with no reply, and decision 10 leaves errand fields out
until a use needs them.

Two questions follow. What does the skill ask first when cost and classes disagree? And where does an errand go, given
that its cost is two things: effort off the screen, and time?

## Decision

1. **Classes first, cost on ties.** The next question is the one with the key of ADR 0014 d4 (fewest classes in the worst
   answer, then the lowest mean). Ties go to the cheaper rung, then to an unknown before an order question (ADR 0020).
   This reverses the second sentence of d5 for the pick, and keeps its last clause: **the skill says which cheaper
   question it passed over**, so the person can redirect. Of the rules compared here that use only the order (no
   numbers) it asks the fewest questions (cost first and `tol1` ask more). It is not shown to be cheaper for the
   person: see Evidence, where that depends on weights nobody has.
2. **An errand takes the dearest rung**, after a ranking, in d5's list (look-up, yes/no, choice, threshold run, ranking,
   errand). The rung is its effort: the person leaves the chat to fetch something. It only matters on ties.
3. **An errand's time is not a rung: an errand that is out does not block the interview.** When it is sent, the file
   gets a step with no reply `for` its unknown (ADR 0019 decision 7) and the skill goes on with the best question that
   does not need it. When no other question is live and the stop test fails, the skill says it is waiting for the
   errand, which is not a stop. When the stop test passes without it, the skill says so and the errand is not needed.
4. **When to send is the person's call, asked once.** The first time an errand is first by the key (or tied for first)
   while a question for the chat is still live, the skill asks one yes/no: send it now and carry on, or ask the rest
   first. The answer holds for the session. "Depends" or no answer means ask the rest first, so no errand is sent
   unasked. Sending it now saves rounds and wastes errands; asking first does the reverse (Evidence). The skill cannot
   price the two, since only the order exists, and the errand is the person's effort.
5. **The tree file says which unknowns are errands.** An optional `cost` on `[[unknown]]`: `lookup`, `yesno`, `choice`,
   `threshold`, `ranking` or `errand`. Absent means no tie-break. This amends ADR 0019 decision 10 (it is no longer left
   out); ADR 0019's text is not changed. Who the errand is for, until when, a reminder: still left out.

## Alternatives

- **Cost first (d5's second sentence).** Asks more questions (+0.05 to +0.33 over classes first, 2 to 8 standard
  errors), is no different on a linear cost of 1, 2, 3 per rung, and is cheaper by 2% to 9% only when a choice costs nine
  look-ups. Not adopted: whether rungs are that steep is the person's, and the order cannot say.
- **Cost first among questions within one class of the best (`tol1`).** Equal to cost first to two decimals at every
  share but one (60% known, seed 2026: questions +0.26 against +0.27, steep cost -1.13 against -1.19). A third rule for
  no gain: dropped.
- **Classes removed per rung of cost (`ratio`).** Better than classes first on cost under both weightings (0.12 to 0.26
  on 1, 2, 3; 0.69 to 1.02 on 1, 3, 9) and level on questions (-0.05 to +0.07); cost first is ahead of it by about 0.2 on
  1, 3, 9 at 60% known. It does arithmetic on a rung and subtracts classes: the value/cost ratio ADR 0014 d5 refuses
  (d1 refuses the number it would need). It would amend them; it is where to go if a person gives numbers (Revisit
  when).
- **An errand ranked like any question, the interview waiting for it (today's behaviour).** The slowest by far, and it
  sends about as many errands as sending it now does. Not adopted.
- **Send every live errand at once.** Fastest, and the most errands sent and wasted (up to 1.0 wasted per table). The skill
  would send effort the person was not asked about, for questions that rank low. Not offered.
- **Put an errand first, as the cheap reversible step.** The post-mortem named it; the key already puts Y ahead of W and Z
  when it leaves fewer classes, which is the same order for a different reason, and when it does not the errand should
  not go first.

## Consequences

- On the trial's table (ADR 0017), by this decision: the order after Q1, Q5 and Q6 is X, Y, W, Z, and at the start X, Y,
  Z; once W is settled, X, Z, Y (the three tie at 2 classes and Y has the dearest rung). Cost first gives X, W, Z, Y
  once W is drawn, and X, Z, Y before and after. **The model asked about the replacement (Q1 to Q3) before the quote; this
  asks for the quote after the look-up X and, if the person says "now", asks W and Z while it is out.** What the trial's
  person would have answered to "send it now?" is not known. ADR 0017 found no conflict at the start (W not drawn); with
  the errand on the dearest rung there is one there too, between Y (2 classes) and Z (3 classes, a pick): classes first
  asks Y before Z, cost first the reverse.
- The skill's rules in SKILL.md ("take the one the person answers most cheaply"; "eliminate before comparing, cheap
  filters first") give way to the ranking, with the cost as the tie-break. A skill task owns that edit, not this ADR.
- The CLI (`decide-tree`) needs the `cost` field to rank ties, and prints for each unknown its key and whether it is an
  errand. The question to the person about sending it is the skill's, not the CLI's: the CLI stays a plain reader.
- A wasted errand is real effort. The person's "now" covers sending, not that it pays: an errand sent that way can turn
  out unneeded when a chat answer makes it zero, and the skill says so when it happens.
- The result does not depend on the tree being right about which unknowns are errands: a wrong `cost` only changes ties.

## Revisit when

- A person gives numbers for cost (minutes, days), or says a dearer first question was too heavy: use `ratio`, which then
  has real weights, and amend ADR 0014 d5.
- An errand is run with a person (ADR 0017's revisit): how long it takes against a chat turn (here 3 or 6 rounds, made
  up), how often it is unneeded, and whether "send it now?" is a question the person minds.
- "Asked once per session" is wrong: the person wants it per errand, or never.
- More than one errand is out at once: which of them to send first when two rank alike is not decided.
- The ranking with a look-ahead (ADR 0020) replaces the key of d4: redo this table, since the ties it breaks change.

## Evidence

- **Cost against classes, by simulation** (`errand_sim.py`, part A; with part B a few hundred lines, standard library
  only, kept outside the repo; it imports the engine of ADR 0020's simulation). Random tables: 2 to 4 options, 2 or 3
  unknowns of 2 or 3 answers, 4 to 7 outcome labels, a true weak order known to the person only, the skill knowing a share of the
  pairs at the start (0, 0.3 or 0.6), 400 tables per share, seeds 2026 and 99. Each unknown has a cost rung of 1, 2 or 3 at
  random, independent of the table; an order question costs 3. Mean questions to the stop test, and the cost summed
  with rungs 1, 2, 3 and with 1, 3, 9; paired differences, `cost first - classes first`, with their standard errors.
  Questions: +0.05 to +0.33 in the six rows (standard errors 0.02 to 0.04). Cost with 1, 2, 3: -0.12 to +0.12 (0.06 to
  0.08), no difference. Cost with 1, 3, 9: -0.47 to -1.19 (0.17 to 0.24) on totals of 11.8 to 25. The first question differs
  between the two rules in 49 to 168 of 400 tables (12% to 42%). `tol1` equals cost first except at one share (above).
  `ratio`: questions -0.05 to +0.07, cost -0.12 to -0.26 and -0.69 to -1.02. `random` asks 3.1 to 6.0.
- **The errand, by simulation** (part B, same tables, each with at least one errand unknown, 40% of unknowns at random).
  A question in the chat takes 1 round; an errand takes L rounds, 3 or 6 (made up). Four rules, all using the key of d4 for
  the order: `inline` (ranked like any question, the interview waits), `last` (only when no other question is live, and
  waits), `launch_top` (sent when first by the key, the interview goes on: the "now" of decision 4) and `launch_live`
  (every live errand sent at once). "Wasted" is an errand sent whose answer the stop test did not need: it had not come back
  when the test passed, or the test passes without it. Rounds to the stop test, per table, over both seeds and the three
  shares: `inline` 3.5 to 6.1 (L = 3) and 5.4 to 9.3 (L = 6). Against it, `last`: rounds -0.14 to -0.53 and -1.2 to -3.0,
  errands sent -0.34 to -0.83, wasted 0.00 to 0.01 (`inline` 0.03 to 0.05), and 0.8 to 2.0 more questions in the chat.
  `launch_top`: rounds -1.0 to -2.3 and -2.1 to -4.5, errands sent +0.07 to +0.12, wasted 0.33 to 0.43 per table at L =
  3 and 0.47 to 0.80 at L = 6. `launch_live`: rounds a little less again, errands sent +0.2 to +0.64, wasted up to 1.0.
  An errand was first by the key with a chat question still live in 224 to 356 of 400 tables (0.7 to 1.2 times per table),
  so decision 4's question comes up in most decisions that have an errand. Both gaps grow with L: the rounds saved and
  the errands wasted. A real errand takes days against a chat turn of minutes, so L = 3 or 6 understates it.
- **The replay of ADR 0017** (`order_replay.py`, now with the cost labels X a look-up, W a yes/no, Z a pick, Y an errand,
  which are mine and not measured): the order of the unknowns by each rule at the start, after Q1, Q5 and Q6, strict and
  with the ceiling, and with W settled, quoted in Consequences. They do not depend on the reading of d7. The unknowns were
  ranked by the same code as the replay of ADR 0020, whose output reproduces ADR 0017's rows (differences: 0).
- **Not done, and what limits the result.** The tables are random: costs are independent of the table, so a real person's
  rungs, which go with the kind of question, could move the cost rows. The weights (1, 2, 3 and 1, 3, 9) and the errand
  share and delay are made up. Part A has no errand; part B has no cost in the order of chat questions beyond ties. "Wasted"
  is counted after the fact, on the true state, which the skill does not see. The person's answer to "send it now?" was not
  simulated; the two rules it picks between were. No errand was run with a person, no screen shown, no tree built.
