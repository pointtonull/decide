# 0019: the tree file: a TOML file of statements, each tied to the step that said it, with the table split by option and nothing derived

Date: 2026-12-14. Status: proposed; a design checked on a made-up example and on ADR 0017's replay with a throwaway
reader and engine kept outside the repo; no code, test, skill text or `pyproject.toml` changed. Follows ADR 0013 (decision
6: the tree is the skill's belief and the person can correct it), ADR 0014 (decision 7: only comparisons the person made
count), ADR 0015 (decision 8: what the file must be able to say), ADR 0016 (decisions 2, 3 and 6: no library holds the
tree, the comparisons are taken as given, nothing added to `pyproject.toml`) and ADR 0017 (the shape the file has to
hold, and the gaps the replay found). TODO task: `tree: file: decide the tree file's contents (unknowns and answers,
outcome per option per state, the person's order of outcomes, what was asked), as an ADR`.

Note (2026-12-14): the reader is `src/decide/treefile.py`. Decision 10 is amended by ADR 0021 decision 5: `[[unknown]]`
takes an optional `cost`, built and tested. The readings the code settled are in ADR 0022; one of them is that the newest
statement about a placement or a pair wins, which is how a question asked again settles a contradiction (decision 6).

## Context

Four ADRs say what the tree file is for and left its contents to this one. What they fix:

- **It is the only state** (ADR 0015 decision 1). The outline, the verdicts and the order of asking are drawn from it by a
  plain CLI and are never stored. So the file holds what was said and what was drawn, and any number it keeps would go
  stale at the next answer.
- **It must be able to say** (ADR 0015 decision 8): each unknown with its question, its answers and, for an answered
  one, the word given and who gave it; the options and the person's order of the outcomes in their words; which option
  each unknown touches; a note on a branch in words; the link between two tied unknowns. A fact the file cannot hold is
  not drawn.
- **The person can correct it** (ADR 0013 decision 6), so it must say whether a branch is the person's word, a look-up or
  the skill's own drawing, and it must be readable by someone who is not a programmer.
- **The order is only what the person said** (ADR 0014 decision 7): a comparison never made is absent, never assumed, and
  a missing one is a question to ask.
- **No library, no new dependency** (ADR 0016 decisions 2 and 6): the file is plain data and the reader is standard
  library.

What the replay (ADR 0017) added: the model grows during a decision (the unknown W, "the replacement looks right", came
in at Q1 and doubled the outcomes of A); a question can be an errand the person takes away for days, with the answer
coming as a later message; a look-up is a source of facts and never of the person's order; and some steps change nothing
("not reliably" and "the ranges overlap" rule no answer out) but are still the record of what was asked.

What was open: the format; whether the file holds the tree, the state table or something smaller; where the person's
order and the record of what was asked go; who writes it; and what the reader refuses.

## Decision

1. **One file per decision, in TOML, written by the skill and only read by programs.** The skill writes it with Edit and
   Write, as it writes every file; the CLI of ADR 0015 and the `tree: decide-tree` task read it, with `tomllib` from the
   standard library (`pyproject.toml` asks for Python 3.13). TOML because the person can read and correct it in an
   editor, it takes comments, `yes` and `no` stay strings, and nothing is added to `pyproject.toml`. That the standard
   library has no TOML writer costs nothing while no program writes the file. The path is the caller's: the CLI takes
   it. A file of a real decision holds the person's own words, so it does not go in this repo, which is public; the
   examples here are made up.
2. **The file holds statements. It does not hold the tree, and it never holds what is derived.** A `decision` line (the
   question) and seven kinds of row: `[[step]]`, `[[option]]`, `[[unknown]]`, `[[outcome]]`, `[[cell]]`, `[[fact]]`,
   `[[order]]`. The verdict of each unknown, the options left standing, the classes, the order of asking, the tiers and
   the outline are computed from them every time (ADR 0015 decision 1).
3. **Every node has an id and the person's words.** An option has `id` and `name`; an unknown has `id`, `question` and
   `answers` (two or more distinct strings, the person's own, such as `["within", "over"]`); an outcome has `id` and
   `words`. An unknown may have `notes`, a note in words on one answer (ADR 0013 decision 3), and `tied_to`, the unknown
   it is tied to (ADR 0014 decision 6). An id is lowercase letters, digits and underscores, unique over all kinds of
   node, and `q<N>` is reserved for steps. Screens and the outline show the words; the ids are only the file's
   references, so rewording an outcome edits one line and breaks none.
4. **The table is split by option, with partial conditions.** A `[[cell]]` has an `option`, a `when` (a table of
   `unknown = "answer"` that may name only some of the unknowns, or none) and an `outcome`: where that option leads in
   every state that matches. A state is one answer for each unknown. Two cells that match one state with different
   outcomes are refused. **A state of an option that no cell matches is a gap**: the engine gives it an outcome that
   compares with nothing, so the option cannot win on it, and the CLI reports the count. The skill asks or draws the
   missing cell and never assumes it (ADR 0014 decision 7). The tree of ADR 0013 and the full table of states are
   renderings of the cells, not the file (Alternatives): the replay's 3 options by 16 states are 8 cells.
5. **A fact is an answer, or one answer ruled out, with the step that gave it.** A `[[fact]]` has the `unknown`, either
   `answer` (the one that holds) or `not` (the one that does not), and a required `by`: a step that has a reply, the
   person's or a look-up's. A weight is not a fact: "not reliably" and "the ranges overlap" are steps with no fact row,
   because only what is possible counts (ADR 0014 decision 1; four of the nine steps in ADR 0017's table changed
   nothing). Facts are
   the one thing the person can take back: the skill deletes the row and appends a step whose `note` says so. The reader
   refuses facts that leave an unknown no answer.
6. **The person's order is the statements the person made, each with who said it.** An `[[order]]` has exactly one of
   `better` (outcome ids, best first, each better than the next), `same`, `acceptable` or `not_acceptable` (lists), and a
   required `by` that names a step with the person's reply: **a look-up is refused as the source of an order** (ADR 0013
   consequences: the skill cannot assume it). A comparison never made has no row. The file does not close the order and
   builds no tiers, and statements that contradict one another are loaded, since they are what was said: the engine
   says "ask again" (ADR 0016 decision 3). How a program reads the statements is that program's rule, with one reading
   checked here and proposed to `tree: decide-tree` (Evidence): **a pair of outcomes placed in different tiers goes by
   tier; a pair in one tier is tied, unless a `better` said at or after the later of the two placements ranks it; any
   other pair goes by the `better` and `same` statements; no transitive closure.** The rule for a pair in one tier is
   mine, chosen because it reproduces the rows of one replay (Evidence, Not done). That the reading goes by the step
   numbers is why they must increase (decision 7). It is ADR 0016 decision 3's "takes the comparisons the person made
   as given", and Consequences say what closing it does.
7. **What was asked is a log of steps, and a step is never rewritten.** A `[[step]]` has an `id` (`q1`, `q2`, with numbers that increase down the file, gaps allowed), a
   `how` (`request`, the person's opening words; `yesno`, `choose`, `bisect`, `threshold`, `sort`, the screens; `chat`, a
   question in the reply; `lookup`), a `question` (all but a request), a `reply` (the person's word, a look-up's
   finding, a list for a ranking), a `source` (required for a look-up), a `for` (the ids of the nodes it served) and a
   `note`. **A step with no reply is something the person was asked to fetch: an errand out.** Its answer comes as the
   next step, with the same `for` (`q6` below), so the pending step is never filled in. A row's `by` is the step that
   said it: "you said this at q4". **A node with no `by` is the skill's own drawing** (ADR 0013 decision 6), and a `by`
   on a look-up step says it came from a look-up.
8. **The reader refuses a malformed file and says where.** A syntax error; a key it does not know (a typo is not dropped
   silently, and a key written below a table header, TOML's usual trap, is caught as an unknown key of that table); a
   duplicate or a reserved id; step numbers that do not increase down the file; fewer than two options, or an unknown with fewer than two answers; a cell, fact or
   order that names an id or an answer that does not exist; two cells that disagree; a `by` that names no step, or a
   step with no reply; an order whose `by` is a look-up; a fact with no `by`, or with both `answer` and `not`; facts
   that leave an unknown no answer; a look-up with no source. **It does not refuse** a cycle in the order (decision 6), a
   gap in the table (decision 4), an unknown no cell mentions (its verdict is zero) or a node with no `by`.
9. **Growing the model edits earlier rows, and the file says so in a step.** Drawing a new unknown, or splitting an
   outcome because of it, rewrites the cells it touches and restates each order statement on the new outcomes, under
   the same `by` (ADR 0017: W entered at Q1, A's two outcomes became four, and the opening message's comparison now
   covers two pairs). A dropped option stays, with `dropped = "q<N>"` naming the step that dropped it. So steps, facts and
   orders are only appended, and options, outcomes and cells are edited; every edit has a step with a `note`. The skill
   is the only writer, so it is the one that has to remember this.
10. **Left out until a use needs it**, since nothing is added for a feature that might not be needed: a subtree under
    one answer, numbers, a point on a scale, errand fields, dates, a veto flag, a format version. Revisit when says
    what would call for each.

### The file, by example

Made up, the painters of ADR 0015. The state is that of its first outline (the weekend answered), with the person's
order given and one errand out. `q3` is a look-up, so it is no source of the order; `q5` has no reply.

```toml
# Repaint the room (made up). A tree file, ADR 0019. State: the order and one answer given, one errand out.
decision = "Repaint the room: do it myself or hire a painter?"

[[step]]
id = "q1"
how = "request"
reply = "I want the room a new colour. Should I paint it myself or hire a painter?"

[[option]]
id = "diy"
name = "do it myself"
by = "q1"

[[option]]
id = "hire"
name = "hire a painter"
by = "q1"

[[unknown]]
id = "landlord"
question = "does the landlord allow a new colour?"
answers = ["yes", "no"]
notes = { yes = "the lease asks for written consent (q3)" }

[[unknown]]
id = "quote"
question = "is the painter's quote within budget?"
answers = ["within", "over"]

[[unknown]]
id = "weekend"
question = "is the weekend free to paint?"
answers = ["free", "busy"]

[[outcome]]
id = "hire_in"
words = "painted by the painter within budget"

[[outcome]]
id = "diy_done"
words = "painted by me"

[[outcome]]
id = "hire_over"
words = "painted by the painter over budget"

[[outcome]]
id = "old"
words = "old colour stays"

[[cell]]
option = "diy"
when = { landlord = "yes", weekend = "free" }
outcome = "diy_done"

[[cell]]
option = "diy"
when = { landlord = "yes", weekend = "busy" }
outcome = "old"

[[cell]]
option = "diy"
when = { landlord = "no" }
outcome = "old"

[[cell]]
option = "hire"
when = { landlord = "yes", quote = "within" }
outcome = "hire_in"

[[cell]]
option = "hire"
when = { landlord = "yes", quote = "over" }
outcome = "hire_over"

[[cell]]
option = "hire"
when = { landlord = "no" }
outcome = "old"

[[step]]
id = "q2"
how = "chat"
question = "Best first, how would you rank these four endings?"
reply = ["painted by the painter within budget", "painted by me", "painted by the painter over budget", "old colour stays"]

[[order]]
better = ["hire_in", "diy_done", "hire_over", "old"]
by = "q2"

[[step]]
id = "q3"
how = "lookup"
question = "what does the lease say about wall colours?"
reply = "A tenant needs the landlord's written consent to change them."
source = "lease.pdf, clause 7"
for = ["landlord"]

[[step]]
id = "q4"
how = "yesno"
question = "Is the weekend free to paint?"
reply = "yes"
for = ["weekend"]

[[fact]]
unknown = "weekend"
answer = "free"
by = "q4"

[[step]]
id = "q5"
how = "chat"
question = "Could you ask the painter for a quote?"
for = ["quote"]
```

The quote comes back as one more step and one fact, 12 lines appended and nothing above them touched:

```toml
[[step]]
id = "q6"
how = "chat"
question = "What did the painter quote?"
reply = "Within what I can pay."
for = ["quote"]

[[fact]]
unknown = "quote"
answer = "within"
by = "q6"
```

What a reader and the engine of ADR 0014 make of it (the check, Evidence): before `q4` and `q5` (98 lines), `landlord`
is zero and `quote` and `weekend` undetermined, and the ask order is the quote, then the weekend. With the file above
(115 lines), `quote` is positive (worst answer leaves 1 class), `landlord` is zero and the ask order is the quote alone:
the first outline of ADR 0015 decision 3. With `q6`, the stop test passes and `hire` is the best option.

## Alternatives

- **JSON.** The standard library reads and writes it, but no program writes this file, so the writer is worth nothing;
  it has no comments, wants every string quoted and every comma right in a file the person is meant to read, and a
  stray comma makes the whole file unreadable. First thing to revisit if a program has to write the file (Revisit when).
- **YAML.** Not in the standard library, so a dependency (ADR 0016 decision 6), and in YAML 1.1 an unquoted `yes` or
  `no` is a boolean: the answers of most yes/no unknowns would silently change type.
- **The outline of ADR 0015 as the file.** It is a rendering (decision 1 of that ADR): parsing it back would make the
  words on screen the keys and would lose the facts that no line shows.
- **A nested tree** (decision node, chance nodes under it, an outcome at each leaf). It is the textbook record, but a new
  unknown means rewriting every leaf below it, a chance node repeats under each option that shares it, and a fact has
  no place to be said once. The cells say the same thing once per case.
- **The full table**, one row per option per state. Grows by the product of the answers (ADR 0015 decision 7: 48
  entries for the replay's three options and four unknowns); the partial `when` is 8 cells, and adding an unknown that
  only one option touches adds cells to that option alone.
- **SQLite.** Not readable or diffable by the person, and a second tool to say what a file says in a few lines.
- **Storing the derived** (verdicts, the options standing, the ask order). Stale at the next fact, and two places to
  say one thing (ADR 0015 decision 1).
- **An outcome named by its words, with no id.** The words are the person's and get reworded; every cell and order that
  quotes them would then break.
- **A command that writes the file** (`decide-tree add-fact`). The skill already has Edit and Write, a write command
  would need a form for every kind of row, and it would be a second way to be wrong. Revisit when a second writer exists.
- **The person's order as numbers or ranks per outcome.** The person gives an order, not a magnitude (ADR 0001 decision
  4, ADR 0014 decision 1); a rank per outcome would also force a comparison between outcomes never compared.

## Consequences

- **The skill's job, each turn, is a few lines** (task `skill: decide-together: keep the tree file each turn`): the
  question as a step before it is asked when it may take days, then the reply as a step, then the facts and statements
  it gave. In the example the weekend answer and the errand out are 17 lines appended and the quote's answer is 12.
  Editing happens only when the model grows (decision 9).
- **The file cannot name a missing comparison.** It holds what was said, so which comparisons the person has not made is
  computed from the outcomes and the statements, not read from the file. Where that question ranks among the unknowns
  is ADR 0017's open gap and stays with its task (`tree: evaluate: where an order question ...`); so does the errand's
  place in the cost order (`tree: evaluate: a place for an errand ...`). An errand out is visible in the file (a step
  with no reply `for` an open unknown), which is all this ADR gives them. ADR 0020 and ADR 0021 (both proposed) took
  those two tasks; ADR 0021 decision 5 would add an optional `cost` on `[[unknown]]`, which amends decision 10.
- **The check found that the reading of the order matters, and the file does not settle it.** ADR 0017's rows come from
  reading pairs one at a time (decision 6). Read with a transitive closure, the same statements are a cycle from Q1 on:
  Q1's note puts the "looks wrong" outcomes in the not-acceptable tier, where they are tied, while the opening message
  still says the lower bill beats the higher one among them. Read without tiers, the rows differ from Q5 on (nothing
  becomes positive after Q6). ADR 0016 decision 3 said the first engine takes the comparisons as given and closes them
  "if it needs to": it does not need to, and closing them would have broken the replay. How a person's ranking inside a
  tier and the tier's tie are to be combined is the one reading rule the file leaves open, and `tree: decide-tree` takes
  it as decision 6 says until a use shows another.
- **A gap makes an option lose by default.** An option with no cell for a state never wins on it and always stays
  standing; the CLI reports the count, so a gap is a thing to ask about and never a silent best. An option with no
  cell at all loads, every state of it a gap.
- **Editing the table by hand is possible but is the skill's to do.** Decision 9 means a bad edit can leave a cell naming
  an outcome that was split; the reader refuses it, which is the check that the skill remembered.
- **The reader and its rules belong in the package** with tests (the `tree: decide-tree` task), written from this ADR:
  the throwaway reader of the check is not kept. The refusals of decision 8 are the cases to test.
- **Privacy.** A real decision's file is the person's. It lives where the skill runs, never in this repo, and the CLI
  takes its path.

## Revisit when

- **A program has to write the file** (a second writer, a CLI that adds a fact): JSON, or a TOML writer library, and a
  version of the file's rules that a writer can hold.
- **A decision needs a subtree that exists under one answer only** ("depends: on how it looks", ADR 0017 Q1; a pick of
  one from nine under a replacement): today a second unknown, tied to the first, and the cells that name it carry it.
  An `under` on an unknown, or a file of its own for a sub-decision, when a use shows the cells cannot.
- **The person gives a point on a scale** (the threshold screen, ADR 0009: before the first point, between two, after the
  last): a `threshold` step holds the reply as text now; a field for the point, when an engine has to use it.
- **An errand needs more than a step with no reply** (who, until when, a reminder): fields on the step, with the
  errand's place in the cost order from its own task (ADR 0021 proposes it: a `cost` on the unknown, no fields on the
  step).
- **A date** in a step, when a decision has to say how old a fact is.
- **A veto that is no correction** ("keep the current one anyway", with no reason): today it is recorded as the
  comparison it implies, and a bare "keep it" has no row. A `keep` flag on an option if a use shows the person means it.
- **A second reader of the file** (the graph, the skill, the CLI in different versions): a `version` key. Not before.
- **The cells outgrow a hand edit** (about 40, say): a generator from a shorter file, or the nested view, drawn from the
  cells rather than stored.
- **The first real use writes a statement this file cannot hold.** That is the use the `tree: try` task is for.

## Evidence

- ADRs 0013 to 0018, `SKILL.md` ("Choosing the next question", Stopping) and `pyproject.toml` (Python 3.13) were read for
  what the file has to hold. ADR 0017's replay script (throwaway, outside the repo)
  was read for how the order and the outcomes were built, since the rows to reproduce came from it.
- **The check**, standard library only, throwaway scripts outside the repo, not kept: a reader and the rules of
  decision 8 (about 330 lines with the engine of ADR 0014 decisions 1 to 4 over the file's table), the example above as
  a file, ADR 0017's replay written as five files (one per step) and as two more (Y answered yes, no), 26 malformed
  files and 4 valid ones that use the fields the refusals never load.
  - **The example loads in its three states** (98, 115 and 127 lines), each the next one's prefix, so nothing above the
    appended rows changed. The verdicts and the ask order are those given under the example, the same on the pairwise
    reading of decision 6 and on the transitive one (one `better` chain has no tier to clash with), and the marks agree
    with the outlines of ADR 0015 decision 3 (the quote worth asking, the landlord not, and the stop with the painter
    best). The example's embedded text is the file the check ran, byte for byte.
  - **ADR 0017's five rows are reproduced** by files, for the three unknowns and W at every step (start; after Q1, Q5, Q6;
    after Q3 and Q6 with W yes): undetermined 2 / 2.0, 2 / 2.0 and 3 / 3.0; then W at 3 / 3.0, 3 / 2.5; then X and Y
    positive at 2 / 1.5, Z and W undetermined at 3 / 2.5; then all three positive at 2 / 1.5. After Q6 with Y answered
    yes the stop passes with C best, and with Y no A and B stand with X, Z and W undetermined at 2 classes at worst, as
    ADR 0017 counted. This is on the pairwise reading (decision 6). The tiers were written as `acceptable` and
    `not_acceptable` statements by the steps that placed them, the opening message's comparison as `better`.
  - **The other two readings fail**: with a transitive closure the file is a cycle from Q1 on; with the raw statements
    and no tiers the rows differ from Q5 on (Q5: W 3 / 3.0 and not 3 / 2.5; Q6: X and Y undetermined and not positive).
  - **26 malformed files, one rule each, are refused** with a message that names the row: the TOML trap, an unknown key
    at the top and in a section, a repeated id, a step-like id on an option, step numbers that do not increase, a
    look-up with no source, an order citing a look-up, a step that does not exist, or none, a fact citing the errand,
    with no `by`, not an answer, with `answer` and `not`, leaving no answer, a cell naming an undeclared outcome,
    option or answer, two cells that disagree, an order naming an undeclared outcome or of one outcome, an unknown with
    one answer, a note on a non-answer, an unknown `how`, a `for` on nothing, a decision of one option. A cycle in the
    order loads and the engine reports it. A removed cell is a gap the engine counts (2, and 4 with no cell for
    `hire`), and the option stays standing.
  - **Four valid files load** with the fields the refusals never reach, on the pairwise reading: a `not` fact (the
    unknown leaves the open ones), a `same` statement, `tied_to` as a string and as a list, and a dropped option (the
    verdicts are those of the file without it, and a drop by a step that does not exist is refused). `tied_to` changes
    no verdict in that file, so its effect on the zero test (ADR 0014 decision 6) is not exercised, only its loading.
- **Corrections the check made.** The engine first called an unknown zero when every answer was settled by a different
  option, so the example's second state printed the quote as not worth asking where ADR 0015 draws it as worth asking;
  fixed by the rule that such an unknown is not zero. My first shape for the replay had five outcomes and did not
  reproduce the rows: the replay's outcome for A carries whether the replacement looks right, so it has six, and it ties
  the outcomes of the not-acceptable tier as well as the acceptable one; the engine tied only the second. Both are in
  the rows above as corrected.
- **Not done, and what limits it.** No one has had the skill write this file: that a model writes it right each turn
  (decision 9 above all) is untested, and the biggest risk. One made-up example and one replay of a decision whose end
  was known to the author. The engine of the check is not the one that will be written, and its rule for a pair in one
  tier is mine, chosen to reproduce one replay, so a second decision may need another. Nothing was run on a real
  decision, and no code, test or skill text was written in the repo.
