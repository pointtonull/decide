# 0014: value of information with only ordinal answers: three verdicts from the order alone and a ranking by options left, never a number

Date: 2026-12-14. Status: proposed; an evaluation, nothing built, no skill, code or test changed. Follows ADR 0001
(decision 4: the skill's rules are decision theory applied qualitatively, no invented numbers), ADR 0007 (decision 4:
name the answer that would change the choice; stop when none would) and ADR 0013 (decisions 5 and 9: the stopping test
read off the tree, and the rule that ranks the unknowns left open). TODO task: `tree: evaluate: value of information
(EVPI, EVSI) as the rule that picks the node to expand next, with only ordinal answers, as an ADR`.

Note (2026-12-14): the ranking of decision 4 and the three verdicts of decision 3 are implemented by `decide-tree`
(`src/decide/tree.py`); the readings the code settled are in ADR 0022. Decisions 7 and 8 are in the skill (2026-12-14): the person's order is got
through `decide-yesno` and `decide-choose` as the placements and pairs `decide-tree` lists, and the skill says why a
question is next or passed over, as the second line between questions; ADR 0007 decisions 15 and 16.

## Context

The skill picks its next question by one test: name the answer that would change the choice, and among the questions
that could, take the one the person answers most cheaply (SKILL.md, "Choosing the next question"). ADR 0007 calls it ADR
0001's rule, "P(changes the decision) x benefit / cost", "in the form a model can apply without inventing numbers". ADR
0013 decision 5 read the stopping half of it off a decision tree, and decision 9 left open how to rank the unknowns that
pass. In the tree's terms the question is which open unknown to expand next, and value of information (VOI) is the
standard name for what such a rule should maximise.

What the sources say (read 2026-12-14, see Evidence):

- EVPI is what knowing an unknown before choosing is worth: the best expected result with the answer known, minus the
  best without it. It "is always non-negative". No information about an unknown can be worth more than knowing it
  outright, so EVPI caps the value of any question or look-up.
- EVSI "is a relaxation of" EVPI, and "the value of imperfect information of any uncertainty can always be framed as the
  value of perfect information ... of another uncertainty". So a source that tells only part of an unknown needs no rule
  of its own.
- Observing several unknowns gains the same "regardless of the order of observation", but the value of two is "not
  additive": one can be worth little alone and much after the other.
- All of it is computed from probabilities and a payoff scale. The person gives neither (ADR 0001 decision 4; ADR 0013
  decision 3), and "ordinal utility theory claims that it is only meaningful to ask which option is better than the
  other, but it is meaningless to ask how much".
- Weak dominance is the one comparison that needs only the order: "at least as good an outcome ... no matter what the
  other players do, and ... better" for one (Strategic dominance); the admissible-decision-rule article says the same
  with "Pareto efficiency" as the analogy.

What was open: how much of VOI survives with the order alone, what is left when the rest cannot be had, and what picks
among the questions that can matter.

## Decision

1. **VOI is kept as the question, never as a number.** Does an answer to this unknown change which option is best? No
   EVPI or EVSI is computed, since both need probabilities and a scale. Three things stand in for them. Every answer the
   person might give is *possible* (an answer they call impossible is not drawn), which is all the weight a branch has,
   as in ADR 0013 decision 3. The unknowns are *independent* unless the tree puts one under another's branch. The
   outcomes are ordered by the person (decision 7). A *state* is one answer for each unknown still open.
2. **For all the open unknowns together, the stopping test is exactly "EVPI is zero".** For every prior that gives each
   state some chance and every scale that keeps the person's order, EVPI is zero if some option is at least as good as
   every other in every state, and positive if none is. So ADR 0013 decision 5's test ("one option is best, or tied for
   best, on every branch") is not an approximation of the VOI test, it is the test, and it needs no weights. It is the
   stop. EVPI is also the cap: once it is zero, no question or look-up is worth asking.
3. **For one unknown while others stay open, there are three verdicts, and the order alone gives two.** Say an option
   *stands* if no other option is at least as good in every state still possible and better in one (so options with the
   same outcome in every state are one *class*, and the number of classes standing can only fall as answers come in).
   For an open unknown:
   - **Zero: not worth asking.** An option is already best in every state (stop). Or all its answers but one settle the
     choice, and every option still standing in the one that does not is also best in each of the others. It holds for
     any weights and any scale. Also zero when the unknown changes no outcome of any option, if it is independent of the
     rest. ADR 0013's landlord question is a zero.
   - **Positive: worth asking.** No option stands under every one of its answers. Then, for any weights and any scale,
     the option you would pick without the answer is beaten under some answer, so learning it is worth something. The
     last unknown open on a path is the special case. ADR 0013's quote question is a positive.
   - **Undetermined: the order does not say.** Same order, different worth, depending on how big the gaps are and how
     likely the other unknowns' answers. Made-up example: options A and B, unknowns X and Y (two answers each), A better
     when X and Y agree and B better when they differ. Asking X is worth most when Y is nearly sure and nothing when Y
     is a toss-up (with one scale, 4.5 when Y is 5% likely, 2.0 at 30%, 0 at 50%). No rule built on the order can settle
     it, and no weights are made up to settle it: this is where the ranking (decision 4) works.

   The two tests are sufficient, not necessary: a few unknowns they call undetermined are in fact always zero or always
   positive (7% of those that change some outcome, in the check).
4. **The ranking: ask the unknown whose worst answer leaves the fewest classes standing.** Among the unknowns whose
   verdict is not zero, count, for each answer, the classes of options standing; take the unknown for which the answer
   leaving the most leaves the fewest; break ties by the average over its answers. This is about the person's time, not
   about outcomes: it prefers no option and weights no answer. An unknown that changes nothing leaves the count as it
   was, so it ranks last (or tied for last) without a rule of its own.
5. **Cost is an order, and breaks ties.** SKILL.md's rule stays: of the questions that could change the choice, the one
   the person answers most cheaply, counted in answers as ADR 0009 decision 4 counts them (roughly a look-up, which
   costs the person none, then a yes/no, a choice, a threshold run, a ranking). Cost is not turned into a price and no
   value/cost ratio is made. When a dearer question would leave fewer classes than a cheaper one, the order does not say
   which is better; the cheaper goes first as today and the skill says what it passed over, so the person can redirect.
   The check had equal cost per question (Evidence), so whether this loses is for the replay and use.
6. **EVSI has no rule of its own.** A source that tells only part of an unknown (a forecast, a price range) is perfect
   knowledge of a coarser unknown, drawn as one with the answers the source can give. The same verdicts apply to it.
   Such an unknown is not independent of the one it informs, so the tree has to draw the link, and "changes no outcome"
   is no longer zero (a proxy changes none, yet tells you about the unknown that does). How much the person trusts a
   source is their word, as a note on the branch.
7. **The verdicts need the person's order of the outcomes, and a partial order is safe for the stop.** ADR 0013's
   consequences say the skill cannot assume it. Only comparisons the person has made count, so with two outcomes not
   compared, neither option is taken to beat the other: more options stand and more is asked, and a stop that holds on
   the comparisons made holds however the person would complete the order. A missing comparison is a question like any
   other, asked not assumed. Which comparison first, and by which screen, is not decided here. The verdicts of decision
   3 under a partial order were not checked.
8. **The skill says why.** A ranking by options left is a choice of what the person thinks about first, so the skill
   gives its reason in the terms SKILL.md already requires ("if X, hiring is best; if not, doing it yourself is"), and
   says when it skips a question ("the landlord's answer moves nothing"). The person can contest either. It changes no
   screen.
9. **Left to the other tree tasks**: the replay (does this rule ask what the model would have asked unaided), the
   libraries (the engine is comparisons of sets over a table of outcome by state, which a library may or may not save),
   the graphs (the verdict per open node is what to show) and the first implementation (the table, how the person's
   order is got, and whether a check on pairs of unknowns is needed: see Consequences).

## Alternatives

- **Expected values with numbers the person gives.** The textbook EVPI and EVSI. Rejected as the default (decision 1);
  see Revisit when.
- **Equal weights over the answers.** Ranking by the mean first (the only change to decision 4). In the check it asked
  1.41 and 1.40 questions against decision 4's 1.42 and 1.40: no better, so there is no reason to invent weights. ADR
  0013 rejected Laplace's weights on other grounds (the drawing would decide the answer).
- **Information gain and its relatives** (Bayesian experimental design's "gain in Shannon information", active
  learning's uncertainty sampling and query by committee). They need a distribution, and they measure uncertainty about
  the state, so they would ask what cannot move the choice as readily as what can. The question is about the choice.
- **Info-gap decision theory.** A stability radius around "a given estimate of the parameter of interest": it starts
  from a number.
- **Minimax regret and maximin as the rule.** Rejected in ADR 0013; regret needs differences between payoffs.
- **Skip what is worth nothing and ask the rest in any order.** Skipping the zero verdicts alone asked 1.99 and 1.98
  questions, the same as no rule: they are rare (14 and 11 of about 3,400 cases). Skipping also the unknowns that change
  no outcome (zero when independent; 583 and 616 of the cases) asked 1.74 and 1.73: a real gain, but small next to
  decision 4's 1.42 and 1.40. Most of the gain is in the order of the rest.
- **Ask the surely-positive unknowns first.** 1.51 and 1.50: better than no order, worse than decision 4. Sure to be
  worth something is not the same as leaves little to ask.
- **The order listed or the model's own (as now).** 1.98 and 1.98 on random tables, where listed order ignores the
  table. The model's real order is not random; whether it does better than decision 4 is the replay's.
- **Exhaustive search for the best order.** It needs the weights it was meant to do without: the best order for the true
  prior (1.34 and 1.32) is the bar, not a method.

## Consequences

- The skill could say why a question is next and why a question was skipped, and the person could see why it stopped.
  That is what SKILL.md's test already asks for, now written down. The order alone settles about half the cases (zero,
  or surely positive, or changes nothing: 49% and 48%) and the other half is undetermined. Of the undetermined ones that
  change some outcome, 93% are in fact worth something for some weights and nothing for others, so the ranking has to
  carry them: no order-only rule can do more.
- Against asking in an order that ignores the table, decision 4 asked about 29% fewer questions (1.42 and 1.40 against
  1.98 and 1.98), and within 6% of the best order for the true prior, which the skill cannot know. Random tables, equal
  cost: a direction, not a measure of the skill.
- **The table of outcomes by state is the price.** The verdicts compare every combination of answers of the open
  unknowns, which grows as a product. ADR 0013 decision 7 (sparse, one expansion at a time) and its warning about
  judging branches the person will never reach apply: keep the named open unknowns to a few, and fill a combination as
  "the same as" its neighbour where it is. How many is for use to show.
- The one-unknown view is myopic. Two unknowns worth something only together are not found by it. The stop is not
  affected, since it is the total test of decision 2. In the check, with no dominant option, an open unknown with a
  verdict other than zero always existed (about 54,000 states in two runs), so the one-unknown view never ran out of
  questions while the stop test said to go on; that is a count, not a proof.
- The ranking is a choice the person does not see unless the skill says it (decision 8). It is not neutral about framing
  even if it is about outcomes.
- An unknown tied to another (a proxy, a source) breaks the independence the "changes nothing" zero needs: with joint
  priors, 98% of the unknowns that change no outcome (573 of 583, 608 of 616) were worth something in some draws. The
  tree must say which are tied.
- This ADR changes nothing the person sees, and no task was added for it: the replay and the implementation, both open
  tree tasks, are where decisions 5, 7 and 9 get tried.

## Revisit when

- The replay, or a first use, shows decision 4's order asks the same questions in the same order the model chose
  unaided: VOI adds nothing, keep the skill as it is. (The replay was done by hand in ADR 0017: it refuses the stop the
  model made, ranks the quote first only if classes beat cost in decision 5, and shows decisions 4 and 7 rank no order
  question while decision 5 has no place for an errand. One decision, so this stays open for a first use. ADR 0020
  proposes where an order question ranks, and ADR 0021 proposes classes before cost and a place for the errand,
  reversing the second sentence of decision 5; neither is accepted yet.)
- A cheaper question is passed over for a dearer one and the person finds it did not pay (or the reverse): the cost rule
  of decision 5 needs a value/cost trade, which may need the person's own numbers.
- A person gives probabilities or payoffs of their own: carry them as theirs and show an EVPI beside the ordinal
  verdicts, never by default and never filled in for them.
- Use shows two unknowns worth asking only together: add a check on pairs.
- A person cannot order the outcomes, or the table outgrows a turn: fall back to acceptable or not, or cap the open
  unknowns.
- The ranking is seen to steer (the unknown asked first shapes the answer): tighten decision 8 or ask the first unknown
  at random among the ties.
- The undetermined share is nearly everything in real trees: the verdicts add little over dominance, and the stop test
  alone may be what to keep.

## Evidence

- Wikipedia, fetched 2026-12-14 through the MediaWiki API as plain text (the API drops formulas, figures and tables, so
  the formulas were not read; the definitions used are the standard ones, written in the check). The sentences quoted
  above were checked against the fetched text: "Expected value of perfect information" ("always non-negative"),
  "Expected value of sample information" ("a relaxation of" EVPI), "Value of information" ("regardless of the order of
  observation", "not additive", imperfect information as perfect information on another unknown), "Ordinal utility" (the
  sentence quoted), "Strategic dominance" and "Admissible decision rule" (weak dominance, Pareto), "Info-gap decision
  theory", "Bayesian experimental design" and "Active learning (machine learning)" (the alternatives). "Possibility
  theory" (only "possible" is used as a weight), "Satisficing", "Decision theory" and "Sensitivity analysis" were
  fetched and gave no sentence quoted here. "Qualitative decision theory" has no article. A fetch of "Dominance
  (decision theory)" was refused for rate limits and not retried; ADR 0013 already says no such article exists.
- Reasoning behind decisions 2 and 3, checked by the simulation below. *Total:* with the answer to every unknown known,
  the best option in each state is chosen, so EVPI is the expected gain over the best single option. It is zero exactly
  when one option is best in every state, and any state where another is strictly better, with a positive weight and a
  utility that keeps the order, makes it positive. *Positive verdict:* if the option best under the prior stood under
  every answer it would be in the intersection, which is empty, so some answer beats it strictly (an option that does
  not stand is strictly worse in expectation under any prior with every state possible), and an answer with positive
  weight that beats it makes the gain positive. *Zero verdict:* the option that is optimal in the one open answer stands
  there, so by the condition it is best in all the others, so it is optimal under every answer and knowing the answer
  adds nothing. *Changes nothing:* with an independent unknown that changes no outcome, the posterior over the other
  unknowns is the prior, so the best option does not move. The zero and positive tests were run with joint priors too
  (below); a proxy unknown drawn into a tree, and the partial order of decision 7, were reasoned, not run.
- The simulation (a throwaway script of about 350 lines, standard library only, in `/tmp` and not in this repo; two
  runs, seeds 2026 and 99, 3,000 random tables each). A table: 2 to 4 unknowns with 2 or 3 answers, 2 to 4 options each
  depending on one or two unknowns, 3 to 5 outcome ranks. Weights and scales were drawn at random (independent unknowns,
  and a joint prior with no independence, each state given a floor of 1e-6 before normalising). Results, seed 2026 then
  seed 99:
  - Total (decision 2): 60,000 draws each; the sign of EVPI disagreed with "an option is best in every state" in 0 of
    them, and 11,300 and 10,960 draws had a dominant option.
  - One unknown (decision 3), no dominant option, two or more unknowns open, at the root or after one random answer, 40
    random weights and scales each: 3,398 and 3,461 cases. *Zero* verdicts: 14 and 11, zero in every draw, independent
    or dependent. *Positive* verdicts: 1,064 and 1,038, positive in every draw but one or two cases per run, whose value
    fell under the 1e-9 threshold; a recheck of 6,113 positive verdicts (80 draws each) found five such draws, each in a
    prior with a state weight under 1e-6 (the smallest value 2.5e-10, none negative), which is consistent with the
    outliers and was not traced one by one. *Undetermined*: 2,320 and 2,412. Of these, 583 and 616 changed no outcome:
    zero in every draw for independent unknowns, but under joint priors 573 and 608 of them were worth something in some
    draws and only 10 and 8 never (the proxy case of decision 6). Of the other 1,737 and 1,796, 1,618 and 1,676 were
    worth something for some draws and nothing for others, 97 and 93 were zero in every draw, 22 and 27 positive in
    every draw. With joint priors 97% of all the undetermined were mixed.
  - Ranking (decision 4): 2,464 and 2,475 tables with no dominant option at the root (a further 536 and 525 stop with no
    question). Mean questions until the stop test passes, each unknown asked whole at equal cost, independent unknowns
    with a prior the rules do not see:

    | order of asking | seed 2026 | seed 99 |
    | --- | --- | --- |
    | best for the true prior (not knowable) | 1.34 | 1.32 |
    | decision 4: fewest classes in the worst answer | 1.42 | 1.40 |
    | the mean first (equal weights over answers) | 1.41 | 1.40 |
    | surely-positive unknowns first, otherwise any | 1.51 | 1.50 |
    | as listed | 1.98 | 1.98 |
    | at random | 1.99 | 1.98 |
    | skip the zero verdicts, otherwise any | 1.99 | 1.98 |
    | skip the zero verdicts and unknowns that change no outcome, otherwise any | 1.74 | 1.73 |

  - States with no dominant option and at least one open unknown (at the root and after one random answer), in two runs
    of 20,000 tables: 53,826 in all, and in none of them did every open unknown have a zero verdict.
- This repo, read for the claims above: ADR 0001 decision 4; ADR 0007 decision 4; ADR 0009 decision 4; ADR 0013
  (decisions 3, 5, 7 and 9, and its consequences); SKILL.md ("Choosing the next question", Stopping, "No numbers the
  person did not give").
- Not done: no tree was built, no real decision was replayed, and the skill's trial decision was not used (its replay is
  its own task, and the repo is public). The tables are random, not decisions; every question reveals one unknown whole
  at equal cost; the check has at most four unknowns and four options. The worked example of decision 3 is made up. The
  numbers show that the rules do what decisions 2 to 4 say on such tables, not that they help a person.
