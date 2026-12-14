# 0020: where an order question ranks: in the same list as the unknowns, by the same key as ADR 0014 decision 4, an unknown first on ties

Date: 2026-12-14. Status: proposed; the by-hand replay of ADR 0017 extended to the order questions and a simulation on
random tables, both with throwaway scripts kept outside the repo; no code, test, skill text or `pyproject.toml` changed.
Follows ADR 0014 (decisions 3, 4 and 7), ADR 0017 (decisions 4 and 6, the gap this fills) and ADR 0019 (decision 6, how
the person's statements are read). TODO task: `tree: evaluate: where an order question such as 'is keeping the status
quo acceptable?' ranks among the unknowns, since ADR 0014 d4 ranks only unknowns (ADR 0017)`. Written beside ADR 0021
(cost against classes, the errand); the two touch only in the tie-break of decision 3.

Note (2026-12-14): built in `decide-tree` (`src/decide/tree.py`); the readings the code settled, including the stop
test over the options that stand, are in ADR 0022. The skill's "eliminate before comparing, cheap filters first" is
replaced by the ranking (2026-12-14, ADR 0007 decision 17).

## Context

ADR 0014 decision 4 ranks unknowns. Decision 7 says only comparisons the person made count, and a missing comparison is
a question like any other. Nothing ranks that question against the unknowns. ADR 0017 replayed a trial decision and
found the model's order questions (Q1, Q5, Q6) were the hidden work: after Q1 the key of d4, taken over the unknowns,
cannot rank "is keeping at today's bill acceptable?" (it is not an unknown), and the skill's own rule ("eliminate before
comparing, cheap filters first") has no counterpart in the key. ADR 0017 also left open, as two readings of d7, whether
an accepted kept outcome counts as at least as good as an outcome the person has not placed (the strict reading, "d7
as written", says no; the ceiling reading, "nothing ranks above acceptable", says yes).

The questions are: which order questions are asked at all, what answers they have, and where they rank against the
unknowns when there are both.

## Decision

1. **An order question is a candidate in the one list, beside the unknowns.** It has two shapes and its own answers. A
   *placement* ("is this outcome acceptable?"): yes or no; "depends" makes no statement, so the question stays open. A
   *pair* ("which of these two is better?"): better, worse or same. A hypothetical answer is a statement dated after
   every statement in the file (ADR 0019 decision 6), so it can rank a pair that sits in one tier.
2. **Only the order questions a standing option needs are candidates.** A placement is a candidate for an outcome that
   a standing option reaches in a state still possible and that is not placed yet. A pair is a candidate when two
   standing options reach its two outcomes in one possible state and the pair is uncompared or tied by tier. The rest of
   the missing comparisons are not asked.
3. **The rank is the key of ADR 0014 decision 4, unchanged, over the one list.** For each answer count the classes
   standing; take the worst answer; break ties by the mean over the answers. A tie after that goes to the cheaper rung
   (ADR 0021), then to **an unknown before an order question**. An order question has no rule of its own: one that
   changes nothing under any answer ranks last, as an unknown that changes nothing does (d4).
4. **ADR 0014 decision 3's three verdicts are read over any number of answers** (two for a placement, three for a
   pair), so an order question has a verdict like an unknown, printed beside its key. A question with the verdict zero
   is not asked.
5. **This ADR does not choose between ADR 0017's two readings of d7.** Decisions 1 to 4 hold under both (Evidence).

## Alternatives

- **ADR 0014 as it stands, order questions after the unknowns (`unknowns_first`).** An order question only when no unknown
  with a non-zero verdict is left. Asks 0.16 to 0.34 more questions than decision 3 here without closing the known
  comparisons and 0.19 to 0.52 more with it, out of 2.0 to 3.9. Not adopted.
- **Order questions first (`orders_first`), the skill's "eliminate before comparing".** The worst rule except a random
  one: 1.3 to 3.6 more questions without closure, 0.2 to 2.0 with. A filter that leaves the standing options as they
  are costs a question and buys nothing, and 82% to 98% of the order questions at the start do exactly that. Not adopted.
- **An order question first on a tie (`joint_p`).** Asks 0.1 to 1.0 more (differences of means) without closure, and
  from 0.7 more to 0.02 fewer with it. Not adopted.
- **The nearest option's missing comparisons as the second key (`joint_d`).** Asks 0.02 to 0.17 fewer without closure
  (standard errors 0.01 to 0.03), 0.00 to 0.18 fewer with it; the gain is gone at a high share known with closure. The
  measure is undefined (99) on 41 of the 47 rows of the strict replay and 36 of the 42 of the ceiling's: it is when,
  for every standing option, a comparison made already puts another above it in some possible state. A new measure for
  a gain that vanishes where the order is mostly known: not adopted.
- **A look-ahead of one step (`look2`).** Rank by the key of the best question that follows each answer. The best of the
  rules: 0.10 to 0.27 fewer than decision 3 without closure (standard errors 0.03 to 0.04), 0.06 to 0.27 with. It is a
  different rule from d4 (a table per answer per question) and the only one that sees the value of Q6 (Evidence). Not
  adopted; where to go first (Revisit when).
- **Prefer a question with an answer that stops the interview (`stop_tie`, `stop_first`).** 0.00 to 0.03 and 0.02 to 0.08
  fewer than decision 3 without closure (standard errors up to 0.025; with closure inside the same ranges): small, and
  noise for `stop_tie`. The blind spot is real, but it costs little in the simulation. Not adopted.

## Consequences

- **Order questions are almost always inert by the key.** Every placement and pair in the strict replay (26 of 26) leaves
  the standing options and the class count as they are under every answer; under the ceiling 20 of 21 do. In the
  simulation 98%, 92% to 93% and 82% to 83% of them do at the start, at 0, 30% and 60% of the comparisons known, without
  closure (98%, 75% to 77% and 58% to 62% with it). So by the key most of them rank at the end, behind every question
  that changes the count, and the order among the unknowns is what ADR 0014 decision 4 gave. The one list still asks
  fewer questions than the unknowns first in the simulation (Alternatives); why is not measured.
- **On the trial's table the rule asks the same unknowns first as ADR 0017 found: X and Y.** Under the strict reading no
  order question ranks before any unknown at any step. Under the ceiling, after Q1, "is keeping at today's
  bill acceptable?" (a placement) ranks third: undetermined, 3 classes in the worst answer and a mean of 2.50; acceptable
  leaves B and C standing, 2 classes, and not acceptable leaves 3. It is ahead of W and Z (3 / 3.00, inert). At the start
  it is inert and ties Z on the key, so the cheaper rung decides (ADR 0021): a yes/no goes before a pick, and the
  placement before Z; at equal cost the unknown goes first. The key does not say which answer ends the interview.
- **The key cannot see an answer that passes the stop test, and cannot see a two-step value.** At the start under the
  ceiling, "keeping at today's bill is acceptable" is inert by classes, yet its answer yes would pass the stop test on
  its own. Q6 (would you still swap at the same bill) is inert after Q5 under both readings, so the rule ranks it last
  and asks the unknowns first; under the strict reading its placement part turns X and Y from undetermined (2 / 2.00) to
  positive (2 / 1.50), which the next ranking shows and this one does not. On the trial this changes no order (X and Y
  are first either way), and what it costs is not shown by one decision. `look2` and the stop-aware keys are the
  measured answers to these two.
- SKILL.md's "eliminate before comparing, cheap filters first" is not supported by the key under either reading
  (`orders_first` above). A skill task owns the edit; this ADR does not touch SKILL.md.
- The CLI (`decide-tree`) generates the candidates and their hypothetical statements, evaluates each by the same
  functions as an unknown, and prints the key, the verdict and, for an order question, the standing options under each
  answer. At the sizes here (a few options, up to 16 states, about 12 candidates of 2 or 3 answers) this is small. The
  skill's questions in the chat are still one at a time (ADR 0003).
- **An assumption of the evidence, not a decision: the stop test ran over the options that stand.** An option that
  another is at least as good as in every state, and better in one, is out of the test. ADR 0014 decision 2 says "every
  other" and ADR 0019 decision 6 closes nothing, so the two readings differ when a dominated option's comparison with the
  winner was never made. The replay's rows are the same either way; the CLI task has to say which it implements.
- The replay script behind this ADR reproduces ADR 0017's rows (differences: 0, both readings), so ADR 0017's table
  stands; what it adds are the order-question rows.
- ADR 0014's Revisit when and ADR 0017's "redo decisions 4 and 7 on this table" get a pointer to this ADR and to ADR 0021.

## Revisit when

- A use asks, or the person raises, an order question that the key ranked last and that mattered (Q6's kind): rank by
  `look2` instead, or by the stop-aware key as a cheaper step, and redo the rows of ADR 0021 (its ties change).
- The CLI exists and `look2`'s table per answer is cheap enough: replace d4's key by it.
- The reading of d7 is chosen (ADR 0017's ceiling, or the strict one): the placement rows change, the unknowns' order
  does not.
- The person's order questions turn out to be mostly placements (tiers) and not pairs: the simulation had pairs only.
- ADR 0019's file is read with a transitive closure (decision 6 says no): the share of inert order questions falls and the
  one list gains more over the unknowns first (0.19 to 0.52 here); redo the rows.
- A real decision where an order question was asked and the unknowns' order would have been the same: nothing here is
  built, so the first use is the test.

## Evidence

- **The replay** (`order_replay.py`, a rewrite of ADR 0017's replay script that also lists the order questions as
  candidates, strict and with `--ceiling`; the trial's labels are those of ADR 0017: options A, B and C, unknowns X, Y,
  Z and W, the order questions are Q1, Q5 and Q6). At the root, after Q1, after Q5, after Q6, with W settled and after
  Y either way, each candidate has its key and its verdict, and for the placement the standing options under each
  answer. `regress.py` compares its unknown rows with ADR 0017's script: differences 0, both readings. Strict: 26
  order rows, all inert. Ceiling: 21, one not inert (the placement after Q1, quoted in Consequences). Q6 in parts,
  after Q5, with the mean printed: under the strict reading only the placement part changes X and Y (undetermined 2 /
  2.00 to positive 2 / 1.50) and Z (inert 3 / 3.00 to undetermined 3 / 2.50); the pairs alone, and both together, change
  none of the three. Under the ceiling X and Y are positive already, and Z changes with the placement, with the pair
  for a replacement that looks right, or with both pairs, and does not with the pair for one that looks wrong alone.
- **The simulation** (`order_sim.py`, standard library only, kept outside the repo). Random tables: 2 to 4 options, 2 or 3
  unknowns of 2 or 3 answers, 4 to 7 outcome labels (an option's outcome depends on one or two unknowns), a true weak
  order over the labels that only the person has, the skill knowing a share (0, 0.3, 0.6) of the pairs at the start,
  with and without the transitive closure of what is known. An order question is a pair, answered better, worse or
  same. Equal cost per question. Questions to the stop test, 300 tables per share, seeds 2026 and 99 (400-table runs of
  the rules without `look2` and the stop-aware ones give the same numbers within 0.05); paired differences with their
  standard errors. `joint_u` (decision 3): 3.6 to 3.7, 2.4 to 3.0 and 1.7 to 2.3 questions at 0, 30% and 60% known.
  Against it: `unknowns_first` +0.16 to +0.34 (standard errors 0.035 to 0.049) and +0.19 to +0.52 with closure;
  `orders_first` +1.3 to +3.6 and +0.2 to +2.0; `joint_d` -0.02 to -0.17 and -0.00 to -0.18; `look2` -0.10 to -0.27 and
  -0.06 to -0.27; `stop_tie` 0.00 to -0.03; `stop_first` -0.02 to -0.08. `random` asks 3.2 to 5.9 (without closure).
- **Not done, and what limits the result.** The simulation's order questions are pairs only, so it says nothing about
  placements, which fix many pairs with one answer; the replay has both and is one decision. The tables are random: the
  structure of a real decision, a person's order (uniform over labels here) and the cost per question (equal here,
  ADR 0021 treats it) are not in them. The stop test ranges over the options that stand (Consequences). The distance
  measure and `look2` were run on tables, not on a person. No screen was shown, no tree built and no order question
  was asked of a person.
