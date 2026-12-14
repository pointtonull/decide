# 0013: a decision tree for Decide with no probabilities or payoffs: a record of the questions and a check, not a solver

Date: 2026-12-14. Status: proposed; an evaluation, nothing built, no code, test or skill text changed. Follows ADR 0001
(decision 4: the skill's rules are decision theory applied qualitatively, no invented numbers), ADR 0007 (decisions 4
and 5: one test picks the next question and ends the questions; the disconfirming question) and ADR 0009 (decision 4:
the threshold's questions counted). TODO task: `tree: evaluate: how a decision tree fits Decide when the person gives no
probabilities or payoffs (en.wikipedia.org/wiki/Decision_tree), as an ADR`.

## Context

The skill asks one question a turn and decides when to stop with one test: name the answer that would change the choice,
and if none would, do not ask (ADR 0007, decision 4). That test is the model's judgment, made each turn and kept in its
head. The only written trace is the record at the end, which lists the questions and answers (ADR 0007, decision 7).
ADR 0007's consequences name what follows: in chat the model has to keep a threshold's undecided points straight across
turns, and the stopping test is the only brake on the number of questions. A decision tree is the standard way to write
such a structure down, so the question is whether it fits.

What the Wikipedia article says that bears on it (read 2026-12-14, see Evidence):

- It uses the name for two things. In decision analysis a tree has decision nodes, chance nodes and end nodes, and
  "the expected values (or expected utility) of competing alternatives are calculated". In machine learning each
  internal node tests an attribute, each leaf is a class label, and the tree is built from data by information gain or
  a similar measure (ID3, CART). Most of the article's text is the second, and none of that applies to one person and
  one decision.
- Even its "Have value even with little hard data" point is about experts who describe "alternatives, probabilities,
  and costs", so the numbers are still there.
- It can be linearised into rules (`if condition1 and condition2 and condition3 then outcome`), it only splits (no
  paths join), and "Calculations can get very complex, particularly if many values are uncertain and/or if many
  outcomes are linked". The influence-diagram article adds that a tree "typically suffers from exponential growth in
  number of branches with each variable modeled".

What the person gives is not numbers. ADR 0001 decision 4 and SKILL.md ("No numbers the person did not give. No
invented probabilities or scores.") say so. What they give is ordinal: yes, no or depends; one pick of several; where
on a scale "acceptable" turns; at most a ranking. What was open:

- Which of the two trees is meant.
- Whether anything in a decision-analysis tree survives with no probabilities and no payoffs.
- What a tree would be for: solving, recording, picking the next question, or showing the person.
- Whether it replaces a screen, and how big it gets.

## Decision

1. **The tree meant is the decision-analysis one, as a record and a check, never as a solver.** No expected value is
   computed and no branch is rolled back. The classification tree is not meant: information gain needs class
   frequencies, which a single decision has none of. It is also a rule for choosing the next question, which is the
   value-of-information task's, not this one's.
2. **Decide already has the three node types; the tree only writes them down.**
   - **Decision node**: the person picks among options. `decide-choose`, a `decide-bisect` halving step, and the final
     pick of the Stopping section. The edges are the options.
   - **Chance node, read as an unknown**: something the person does not control or the skill does not know, with the
     answers it could have and no weight on any of them. A yes/no filter is one, "depends" (whose note names what to ask
     next) is a branch that opens a subtree, the disconfirming question ("If <specific thing> happened, would it still
     be acceptable?") is one, a fact to look up (rule 3) is one, and a threshold run is one whose branches are the n+1
     places the answer can turn (ADR 0009, decision 4). A search that halves or bisects is already a tree of the
     person's answers.
   - **End node**: an outcome in the person's own words ("painted by the painter", "old colour stays").
3. **Payoffs are the person's ordinal judgments of the end nodes, and probabilities are absent.** An end node is
   acceptable or not (the yes/no and threshold screens; Simon's satisficing is the same idea, an acceptability line in
   place of an optimum), and the person may order the ones that matter (choose). The person compares outcomes as wholes,
   so cost is folded into the outcome ("painted by the painter within budget") and no weights are asked. A branch
   carries no weight. When the person says one answer is likelier, it is a note on the branch in words, not a number.
4. **Two rules use only that, and they differ in what they are allowed to do.**
   - **Dominance prunes.** An option that is no better than another on every shared branch and worse on one is dropped,
     and the skill says so and why, so the person can veto it. It needs the options to face the same unknowns, which
     holds for the landlord's answer and not for a quote that only one option has; where the unknowns differ it does not
     apply. It is value-free given the person's own order, so it falls under "eliminate before comparing".
   - **The worst case is shown, not applied.** Each option's worst end node, in the person's order, can sit beside the
     others (this is the input of Wald's maximin). Using it to choose is a stance on risk that is the person's, and
     picking it would be a recommendation (rule 2). So it is a fact on the screen and the person decides.
5. **The bridge to value of information is the existing stopping test, read off the tree.** An open unknown is worth a
   question only if some option is best on one of its branches and not on another. If one option is best, or tied for
   best, on every branch, the answer cannot move the choice and the question is not asked. Two made-up cases, each over
   the options *do it myself* and *hire a painter* in a room to repaint:
   - **Not worth asking.** The person's order is *painted by the painter, painted by me, old colour stays*, and the
     unknown is "does the landlord allow a new colour?". If yes, hiring is best. If no, both options end in "old colour
     stays" and tie, so hiring is tied for best. The answer moves nothing, so it is not asked. For one unknown that
     both options share, this is dominance (decision 4): hiring dominates, and the skill drops *do it myself* before
     it asks anything.
   - **Worth asking.** The order, with cost folded into the outcomes (decision 3), is *painted by the painter within
     budget, painted by me, painted by the painter over budget, old colour stays*, and the unknown, which only hiring
     has, is "is the painter's quote within what I can pay?". Within budget, hiring is best. Over budget, *do it
     myself* is. The best option differs between the branches, so the question can move the choice.

   How several unknowns in one tree interact, and how to rank the ones that pass the test, is not decided here.
6. **The tree is the skill's belief about the problem, so the person can see and correct it.** Which unknowns are drawn
   and which branches are left out is a framing, and a framing leans. So a branch comes from what the person said or
   what was looked up, and the skill says which. Branches follow rule 2's order. The person can change the tree as they
   can change options (ADR 0001 decision 3, ADR 0012), and their word stands. How they do it, and the format and the
   picture, are other tasks' (decision 8: the tree is not a screen, so the `[e]` key of a screen is not that way).
7. **The tree is sparse and grows from the answers.** It holds what has been asked and the open unknowns the skill has
   named, and one is expanded at a time. A tree grown in full in advance asks the person to judge outcomes of branches
   they will never reach. How many levels are worth it is for use to show.
8. **The tree is not a screen and replaces none.** Yes/no and choose are each one node of a tree already, bisect a
   short fixed search of them, and the person still answers one question per turn on them. A tree adds something only
   when a decision is conditional: what one answer opens or closes decides which later questions matter. For a decision
   that is reversible and cheap to try, SKILL.md says not to research it, and a tree is overhead there.
9. **What is left to the other tree tasks**, one each: the rule that ranks the unknowns (value of information, with only
   ordinal answers); a replay of the skill's trial decision as a tree; libraries; the graphs that show the person the
   tree; the format of the tree file and the first implementation. Not decided here.

## Alternatives

- **Expected-value rollback with numbers the person gives.** The article's own method. Rejected as the default: it
  needs probabilities and payoffs the person does not give, and the skill may not supply them. If a person offers them,
  see Revisit when.
- **Equal weights on the branches (Laplace's principle of indifference).** The article on it says agents should
  "distribute their credence ... equally among all the possible outcomes". It invents probabilities, and worse, the
  weights would come from how many branches the skill drew: split one branch in two and it counts double. The drawing
  would decide the answer.
- **Scored payoffs (1 to 10).** Invented numbers with a precision nobody has, against ADR 0001 decision 4.
- **Minimax regret (Savage).** It needs the difference between payoffs. The regret article says it "requires interval
  or ratio measurements, as well as ordinal measurements", which ordinal answers are not.
- **Maximin as the choosing rule.** Needs only the order, but it is pessimism built into the tool. Shown, not applied
  (decision 4).
- **The classification tree, by information gain.** Rejected as the meaning (decision 1). Whether anything like it
  picks the next question is the value-of-information task's.
- **An influence diagram.** The article says much of a tree "can be represented more compactly" as one, and it avoids
  the growth of branches. It is a way to draw, so it goes with the graph task. Solving one is by maximum expected
  utility, which needs the numbers we do not have.
- **No tree** (as now). The cost is partly what ADR 0007 lists (the stopping test as the only brake, a chat that must
  keep a threshold's points straight across turns) and partly this ADR's own point: the structure lives in the model's
  head and the person cannot see why it stopped. Whether the tree earns its keep is for a replay and a first use to
  show: see Revisit when.

## Consequences

- The skill could show why it stopped: no open unknown has a branch where a different option is best. Today "no further
  question I have would change what you pick" (SKILL.md, Stopping) cannot be checked by the person.
- **The test needs the person's order of the outcomes, and the skill cannot assume it.** To know which option is best
  on each branch of an unknown, it has to know how the person ranks the end nodes, which is what rule 4 says never to
  guess. So in practice the person's ordering of outcomes, or what they value, has to be asked before an unknown's
  worth can be judged. That is a question the value-of-information task has to answer.
- More is asked of the person up front than today: the outcomes at the frontier, in their words. Decision 7 keeps it to
  the ones that can matter.
- A branch the skill failed to draw is a silent hole, as an option it never listed would be. The person's edit is the
  only guard.
- Dominance is narrower than it sounds: in a tree each option more often faces its own unknowns than shared ones.
- The linearised rules ("if the landlord allows it and the quote fits, hire") give a way to state a decision that is
  conditional. Whether the written decision should be able to say so is not decided.
- This ADR changes nothing the person sees, and no task was added for it: the follow-ups are the five open tree tasks.

## Revisit when

- The replay of the trial decision, or a first use, shows the tree asks the same questions in the same order the model
  chose unaided: it adds nothing, and the skill should go on without one. (The replay was done by hand in ADR 0017: the
  tree refuses the stop the model made, and under one reading of ADR 0014 d5 asks the quote first. One decision, so this
  stays open for a first use.)
- A person gives probabilities or payoffs of their own: carry them as theirs, say they are, and decide then whether to
  show an expected value beside the ordinal view. Not by default, and never filled in for them.
- A person cannot order the outcomes without a score: nothing is left but acceptable or not, and the dominance rule has
  little to work on.
- The tree is seen to steer (a branch the skill drew shapes the answer, or the order of branches leans): tighten
  decision 6 or drop the tree.
- Dominance prunes something the person did not want pruned: make it a question and not a statement.
- The tree outgrows a pane or a turn: a cap on levels, or the influence diagram.

## Evidence

- Wikipedia, "Decision tree" (en.wikipedia.org/wiki/Decision_tree), fetched 2026-12-14 through the MediaWiki API as
  plain text and read in full. The API drops figures, tables and formulas, so the article's analysis example (its
  numbers) and its confusion matrices were not read, and the two meanings of "decision tree" were told apart from the
  text alone. Quoted above: the three node types, "the expected values (or expected utility) of competing alternatives
  are calculated", "Have value even with little hard data" (whose next sentence names alternatives, probabilities and
  costs), "only burst nodes (splitting paths) but no sink nodes", the linearised rule form, and "Calculations can get
  very complex, particularly if many values are uncertain and/or if many outcomes are linked". The sections on
  optimising and evaluating a tree (depth, node-splitting functions, accuracy, sensitivity) are classifier material and
  were set aside as not applying.
- Read the same way and the same day: "Wald's maximin model" (decisions ranked on their worst-case outcomes, "a
  non-probabilistic decision-making model"); "Regret (decision theory)", section "Minimax regret" (the sentence quoted
  in Alternatives); "Satisficing" (Simon, 1956: an acceptability threshold in place of an optimum; background for
  treating "acceptable" as the person's own line); "Principle of indifference" (the sentence quoted); "Influence
  diagram" (the two sentences quoted); "Strategic dominance" (game theory: weak dominance is at least as good against
  every action of the others and better against one; applied here to the unknowns by analogy, which was not checked in
  a source on decisions under uncertainty: no Wikipedia article is titled "Dominance (decision theory)").
- This repo, read for the claims above: ADR 0001 decisions 3 and 4; ADR 0003 (the "depends" note); ADR 0007 decisions 4,
  5 and 7 and its consequences; ADR 0009 decision 4; ADR 0012 (the editor); SKILL.md (rules 2 to 4, "Choosing the next
  question", Stopping, Ending, "No numbers the person did not give").
- Not done: no tree was built, drawn or run, and no decision was replayed. The fit above is reasoning from the reading,
  not a result. The example in decision 5 is made up and worked by hand. The decision the skill was tried on is not
  used, by design: its replay is its own task, and the repo is public.
