# 0017: the trial decision replayed as a tree: the rules refuse the stop the model made, and leave the order questions and the errand unranked

Date: 2026-12-14. Status: proposed; a replay by hand of one decision, with the counts checked by a throwaway script that is
not in the repo; nothing built, no skill, code or test changed. Follows ADR 0013 (the tree as a record and a check, never
a solver) and ADR 0014 (value of information from the order alone). TODO task: `tree: evaluate: replay the skill's trial
decision as a tree by hand and note which question value of information would have asked first`.

## Context

ADR 0013 and ADR 0014 both name this replay as the thing that could show the tree adds nothing: "the tree asks the same
questions in the same order the model chose unaided". The skill was tried once on a real decision on 2026-12-14. **The
decision is the person's own and private, and this repo is public, so only its shape is given here**: a running cost of
something the person owns went up, and they asked whether to replace it with something cheaper to run, or keep it and
wait for the bill to fall as it ages. A third way, found by a look-up and not named by the person, was to keep it and ask
other suppliers for a quote. The trial's own record (every question and answer verbatim) is in a private log outside
the repo. No ADR recorded the trial itself when this was written; ADR 0024 does, since 2026-12-14.

What the trial asked, in order, with what each question is in the terms of ADR 0013 (decision 2) and ADR 0014:

| # | Asked | Answer | Node type |
|---|---|---|---|
| look-up | does a bill fall with age, and what moves it | not reliably | a proxy for an unknown (ADR 0014 d6) |
| Q1 | is a replacement acceptable at all? (yes/no) | depends: on how it looks | an order comparison (ADR 0014 d7); "depends" opens a subtree |
| Q2 | which replacements look right to you? (chat) | "I don't know, give me options" | option generation: no screen, no VOI |
| Q3 | pick one of nine alternatives from a look-up, alphabetical, "none of these" last (choose) | one | a sub-decision under the replacement |
| look-up | the chosen one's running cost against the current one's | the two ranges overlap | a proxy for an unknown |
| Q4 | have you got a quote from another supplier? (yes/no) | no | the status of an unknown, not its answer |
| Q5 | if the bill stayed as it is, would that be acceptable? (yes/no) | no | an order comparison (the status quo) |
| Q6 | if the replacement's bill were the same as now, would you still swap? (yes/no) | no | an order comparison |
| stop | "no further question I have would change what you pick" | | the stopping test (ADR 0007 d4) |
| Q7 | which do you go with? (choose) | the replacement | the final pick |

The person then said it had not worked. The trial session's own post-mortem (the model's reply to that, in the same
session) named five faults: the person's "should I?" asked for a view and got none; the missing piece was a fact (a
quote), not a preference; the cheap, reversible step (get quotes) was passed over; "looks" cannot be judged from a list
of names; and the filter that could end the decision (is the bill as it stands acceptable) came after the questions
about the replacement. It is used below only as something to compare the replay with. The replay's author had read it
first, which Evidence counts as a limit.

## Decision

1. **The method keeps the person's order honest.** The table is rebuilt at each step from only what the person had said by
   then (ADR 0014 d7), so Q7's pick, and Q6's and Q5's answers, are not in the table before they were asked. An
   outcome is *ok* (a bill the person accepts) or *high*, for a thing that is *kept* or *swapped*. **Only comparisons
   the person has made count** (ADR 0014 d7). An outcome the person has placed (acceptable or not) is tied with the
   others in its tier (ADR 0013 decision 3, satisficing), and an outcome they have not placed is not compared with
   one of the other kind: a replacement's outcomes enter the order only when Q1 and Q6 place them. A person who ranks
   inside a tier would change the ties. A second reading, **the ceiling** (nothing ranks above acceptable, so a kept
   outcome the person accepts is at least as good as any replacement not yet placed), is not d7's and is not used for
   the table; decision 6 says what it changes.
2. **The tree at the start.** Options: A replace it, B keep it and wait, C keep it and ask other suppliers. Unknowns, each
   drawn from the message or a look-up: X (the bill falls by itself to an ok one: B), Y (another supplier quotes an ok
   one: C), Z (the replacement's bill is ok: A). A fourth, W (the replacement looks right to the person: A), is in
   neither: it entered at Q1, from the person's note. Each option rests on one unknown, so the table is 3 options by 3
   or 4 unknowns. **The order at the start has one comparison, from the message: the same thing at a lower bill beats it
   at a higher one.** Nothing compares a swapped outcome with a kept one.
3. **What the rules say at each step** (ADR 0014 d2 to d4, checked by the script; "classes" is the number standing in the
   worst answer, then the mean over the answers):

   | Step | Stop? | X | Y | Z | W |
   |---|---|---|---|---|---|
   | start (message and look-ups) | no | undetermined, 2 / 2.0 | undetermined, 2 / 2.0 | undetermined, 3 / 3.0 | not drawn |
   | after Q1 | no | same | same | same | undetermined, 3 / 3.0 |
   | after Q5 | no | same | same | same | undetermined, 3 / 2.5 |
   | after Q6 | no | positive, 2 / 1.5 | positive, 2 / 1.5 | undetermined, 3 / 2.5 | undetermined, 3 / 2.5 |
   | after Q3, Q6 (W settled yes) | no | positive, 2 / 1.5 | positive, 2 / 1.5 | positive, 2 / 1.5 | settled |

   Q2, Q4 and both look-ups leave every row as it was: no answer of any unknown was ruled out ("not reliably" and
   "the ranges overlap" are weights, and only "possible" counts, ADR 0014 d1).
4. **At the start, with nothing asked, the first question the rules rank is the quote, after a free look-up.** X and Y are
   tied for first (2 classes), Z is last (3). X can be looked up at no cost to the person, which the trial did and which
   removed nothing. That leaves **Y: ask other suppliers for a quote**. It is an errand, not a yes/no: the skill has no
   such quote to look up, since it needs the person's own details. The trial asked about it fourth, as "have you got
   one?", and a "no" resolved nothing. The questions about the replacement's looks (Q2, Q3) serve W, which enters at
   Q1 and ranks last (3 classes), and Z ranks last too, until Y has come back: with Y yes and the order of Q5 and Q6,
   C is best in every remaining state (stop), so W and Z would not have been asked; with Y no, X, Z and W tie at 2.
5. **The stop did not pass, and the tree says why.** After Q6 and Q3, the stop test (an option at least as good as every
   other in every state) fails, and X, Y and Z are each positive: each one's answer changes which option is best. The
   model said no further question of its would change the pick, reasoning (private log) that what remained were quotes,
   a fact neither side had, and not judgments. In the tree that is an open node with a positive verdict, so the stop
   was not supported, and the final pick was asked with all three open. **A fact the person can fetch is a question
   of the skill's, not a reason to stop:** the skill's own "smallest trial" (what to try, for how long, what would
   make them stop; for a decision cheap to undo) is the node's other half, and no step of the trial put it forward.
6. **The order questions are the hidden work, and the rules do not rank them.** Q1, Q5 and Q6 are order comparisons, which
   ADR 0014 d7 says are "a question like any other" without saying which first. The replay shows what they do:
   - Before Q6 every verdict is undetermined. Q6 is the first answer that makes any (X, Y) positive: until the person
     says how a swap that does not lower the bill stands, the swapped outcome is incomparable with the kept ones and the
     replacement stands in every state.
   - **Q5, the filter the post-mortem blamed the order for, does not end the decision on d7 as written.**
     Counterfactually, with Q5 asked first and answered yes (the bill as it stands is acceptable), the stop still
     fails: keeping is acceptable in every state, but nobody has said how a replacement at an acceptable bill compares
     with keeping, so A still stands. It ends the decision only with one more comparison of the person's, which is a
     question like Q6's. With the ceiling a yes passes the stop (B), and that is the whole difference. Answered no, as it
     was, Q5 leaves every X, Y and Z verdict as it was. Either way ADR 0014 d4 cannot rank it, because d4 ranks unknowns
     and Q5 is a comparison with no unknown behind it.
   - Q1 and Q5, as answered, change none of the X, Y and Z verdicts or counts (Q1 adds W; Q5 only moves W's mean).
     **Q6 is the only order question of the trial that changed what the rules said about X, Y and Z**, and it came
     sixth of seven. With the ceiling, X and Y are positive one step earlier (after Q1, over the 16-state table), so which
     order question does the work depends on that assumption. The refused stop (decision 5), the first unknown by classes
     (decision 4) and the cost conflict (decision 7) are the same either way.
7. **Cost and classes are not combined, and the cost order has no slot for an errand** (ADR 0014 d5). d5 says cost breaks
   ties, and also that when a dearer question would leave fewer classes than a cheaper one "the cheaper goes first as
   today". At the start the replay hits no conflict (W is not drawn). After Q1 it does: W (a yes/no, then a pick;
   3 classes) against Y (an errand; 2 classes).
   - **Classes first, cost on ties:** Y first, W only if Y comes back no. This differs from the model.
   - **Cost first (d5's second sentence):** Q1 and Q3 before Y, as the model did. The rules then add nothing to the
     order of the trial, only the refused stop and the errand in place of Q4.
   - The cost order lists a look-up (free), a yes/no, a choice, a threshold run, a ranking. An errand (a fact only the
     person can fetch, taking days, answerable later while the screens go on) fits none, and it cannot be placed by the
     skill's own words. ADR 0014's Revisit when already names this case ("a cheaper question is passed over for a dearer
     one ... needs a value/cost trade"); this replay is its first sighting.
8. **Dominance prunes nothing here, and the framing decides that.** B (wait) is dominated by C (ask other suppliers, and
   still wait) if asking costs the person nothing: C is then at least as good as B in every state and better when a
   quote comes back and the bill would not have fallen. Nobody asked the person whether asking is worth the effort, so
   under d7 it is not taken, and B stays. It is one more missing comparison of the kind decision 6 describes. Reasoned,
   not run.
9. **The replay disagrees with the unaided order in what it excludes, and agrees in what it keeps.** Against the order
   the model actually chose (Q1 to Q6, not the post-mortem's):
   - *Differs, under any reading:* the stop is refused (decision 5); Q4 is replaced by the errand itself; the stop
     line (that no further question would change the pick) would have been false and would not have been said.
   - *Differs under classes first:* the quote comes before the looks (decision 4).
   - *Same under cost first:* the cheap yes/no and the pick come before the errand (decision 7).
   Against the post-mortem's five faults, the tree sees the missing fact (it is the open node) and the passed-over cheap
   step (the refused stop and the errand). On the ordering fault it does not agree on d7 as written: Q5 is the cheap
   filter the skill's own rule names ("eliminate before comparing"), but a yes would not have ended the decision unless
   acceptable outcomes are taken to tie (decision 6). It does not see "should I?" asking for a view (rule 2's business)
   or "looks cannot be judged from names" (the picture rule's), and says nothing on either.
10. **Verdict on ADR 0013's and ADR 0014's first revisit line: not met.** The tree does not ask the same questions in the
    same order on every reading, and it refuses a stop the model made. That is not a result in the tree's favour yet: it
    is one decision, replayed knowing the ending (see Evidence), and a first use may still show it adds nothing. Both
    lines carry a note and stay open.

## Alternatives

- **Replay with the later answers in the table from the start.** Rejected: it would give the order the person only gave
  at Q5 and Q6 to a root that had not heard it, and the "first question" would be hindsight. The post-mortem was read
  before the replay, which the method (decision 1) limits but cannot undo.
- **The replay with the real details in the repo.** Rejected: the decision is private and the repo is public; the shape
  is enough for what the replay shows.
- **The replay as code (the engine of the implement task).** Not this task: it is by hand. The throwaway script only
  checks the hand counts.
- **A made-up decision in place of the trial.** Rejected: the task is the trial's, and a made-up one proves only what its
  author drew into it.

## Consequences

- **The rules of ADR 0014 cannot be run as written on this decision**: they leave open where an order comparison ranks,
  where an errand sits, and how cost and classes combine (d5 itself leaves that last to "the replay and use"). The
  first is the largest: until Q6 every verdict is undetermined and the ranking has nothing to rank (or until Q1, with
  the ceiling), and an order question such as Q5 has no unknown to rank it by. Two tasks were added for these gaps
  (the order questions; the errand and cost against classes).
- The stop test is the part that earns its place: a stop the model made would have been refused by a check that is
  cheap to state ("is there an option at least as good as every other in every state?"). It needs the table, and a
  check on a table of three options and four unknowns is small.
- A trial of this shape needs an errand node: the person goes and gets a fact, and the decision waits or goes on
  without it. The skill's text has "the smallest trial" for a reversible decision, and no step of the trial used it.
  Whether the skill text changes for it is not decided here; it is for the task that records the trial's own findings,
  added with the two above.
- The table is symmetric (each option rests on one unknown), which makes X, Y and Z tie on classes. A decision whose
  options share unknowns would rank them apart. This one proves the ranking can tie completely and cost has to break
  it, not that it works.
- The look-ups removed nothing. A source that says an answer is unlikely, not impossible, moves a weight, which the
  order-only rules cannot see: it goes on the branch as a note (ADR 0013 d3). Here that means the generic fact "bills do
  not reliably fall with age" cannot, under these rules, make waiting less worth asking about.

## Revisit when

- The first use of the tree (the implement task) asks the same questions in the same order as the model unaided: ADR 0013's
  and ADR 0014's line is met after all, and the skill should go on without one.
- ADR 0014 d5 is amended (an errand slot, one reading of cost against classes): redo decisions 4 and 7 on this table.
  ADR 0021 proposes that amendment and ADR 0020 the rank of the order questions (decision 6); both redo these rows, and
  neither is accepted yet.
- A second decision is replayed, one whose options share unknowns: whether the ranking still ties.
- The person ranks inside the acceptable tier (decision 1): the dominance of decision 8 and the standing sets change.
- ADR 0014 d7 is amended to let acceptable outcomes tie with any outcome not yet placed (the ceiling): rerun the rows;
  Q5 answered yes then ends the decision, and the post-mortem's ordering fault stands.
- An errand is run with the person in a trial: whether it answers in time to matter, and what the skill does while it
  waits.

## Evidence

- The private log of the trial (every question, answer and look-up, verbatim) and the trial session's transcript were
  read. Neither is in the repo or copied here. The table in the Context is the shape of the log, not its text.
- The check: a throwaway script of about 140 lines, standard library only, kept outside the repo. It builds the table of
  decision 2 (three options, four unknowns, 16 states), applies the order known after each step, and computes the stop
  test, the standing options (an option stands unless another is at least as good in every state and better in one),
  classes (options with the same outcome in every state are one) and the verdicts of ADR 0014 d3. It reproduced
  decision 3's table. **Two hand claims were wrong and the check corrected them:** the first count of classes counted
  options, not classes (B and C tie when both stay high), and Q6 was first taken to add nothing, when it is the step that
  makes X and Y positive. **One result depends on an assumption and is reported both ways:** the Q5-yes counterfactual
  prints "no stop" on d7 as written (a replacement not yet placed is not compared with keeping) and "stop (B)" with the
  ceiling. A first draft of this ADR used the ceiling for that one case only, which would have made the table and
  decision 1 disagree; the script now takes the ceiling as a switch for every row, off for the table.
- Counted by the script, on d7 as written: at the start and after Q1 and Q5 every verdict is undetermined; after Q6, X
  and Y are positive with 2 classes at worst and a mean of 1.5; with W settled yes, Z too, a three-way tie; Q5 first
  answered no changes no verdict, and answered yes does not pass the stop; after Q6 with Y yes the stop passes (C); with
  Y no, A and B stand and X, Z and W tie at 2 classes. With the ceiling on: X and Y are positive after Q1 and after Q5
  (16 states) and Q5 first answered yes passes the stop (B); the rows with W settled, and both Y rows, do not change.
- ADR 0013 (decisions 2 to 7) and ADR 0014 (decisions 1 to 7), and SKILL.md ("Choosing the next question", Stopping), read
  for the rules replayed.
- Not done, and what limits the result: **one decision, one person, replayed once.** The unknowns X, Y and Z were drawn
  knowing how the trial ended and which three options reached the last screen; the order at each step was not. The
  labels of how costly each question is (a look-up, a yes/no, a pick, an errand) are mine, not measured. Dominance
  (decision 8) and the cost readings (decision 7) were reasoned, not run. No screen was shown, no tree built, and the
  skill's reaction to a refused stop was not tried.
