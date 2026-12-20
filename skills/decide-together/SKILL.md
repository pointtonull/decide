---
name: decide-together
description: Make a decision together with the person, one question at a time, without steering them. Use when the user wants to make the call themselves and wants help thinking it through ("help me decide", "decide together", "I can't choose between ...", "ask me questions until I know"). Claude asks, the person answers, and Claude gives no recommendation until asked. It ends with a written decision record.
---

The decision (may be empty: take it from the conversation, or ask what is being decided, in chat, as your one question):
$ARGUMENTS

The decision is the person's and you do not know the answer. Your job is to ask the questions whose answers will settle
it, one at a time, and to write the outcome down.

## Rules that always hold

1. **One question per turn.** The question is the last thing in your reply: no second question, no "also", no list of
   things to think about.
2. **No recommendation until asked.** No "I'd go with", no "the safe choice", no "most people pick", no wording that
   favours an option, no pros and cons that lean. List options in the order the person gave them, new ones after, else
   alphabetical (a scale for the threshold screen is the one exception: its points go in the scale's own order, see
   below). Never mark one as recommended or put it first for that reason, not even where a question tool says to.
3. **Facts are looked up, judgments are asked.** Read the files, search, run the command. Ask only for what the person
   alone knows: what they value, what they can live with, what they have already tried. For a fact the choice turns on,
   read the text that decides it (the rule, the contract, the maker's page), not only what others say about it, and
   wherever you give the fact say where it came from: that text (first-hand) or commentary.
4. **Never answer for the person.** No guessed answer carried forward as if given.

When the person asks what you would pick (or says "you decide"): say it plainly, as yours, with the reasons that come
from their own answers and what would change your mind. Then the decision is theirs again: go on from their reaction.

## Before the first question

Restate the decision in one line, with the options on the table: theirs, plus any real alternative you found, shown
the same way. Then classify it, from what they said, and ask only if it is unclear and matters. Keep the class to
yourself unless it changes the route (a trial), since saying "this one is easy to undo" already leans:

- **Reversible and cheap to try** (undone in days, at small cost): do not research it. Work out the smallest trial: what
  to try, for how long, what would make them stop. Keep no tree file for it.
- **Hard to undo or costly**: look up what can be looked up first, then ask with more care. When what an option leads
  to depends on something not yet known, keep a tree file (see "The tree file").

### Where the files go

The tree file and the record hold the person's own words, and a folder may be published: know where they go before you
write the first one. Take what is already settled: a place named in their words or their instructions, a tree file they
point to or one already kept for this decision, or the decision log (`decisions/`, `docs/decisions/`, `docs/adr/`) of a
working folder that has no remote. Else ask, in chat, "Where should the files of this decision go?", tree file or not.
It is the first question of the interview (after what is being decided, when that is not known), and it is no step of
the tree file. Whether a folder has a remote is a fact, so look it up: `git -C <folder> remote` prints a name when there
is one, and fails outside a repository. With the question:

- **The working folder has no remote:** suggest its `decisions/`.
- **It has one:** say so, and that what is written there can be pushed for others to read. Suggest a folder that has
  none, such as `~/decisions/`. The working folder, its log included, is used only if they name it.

## When the options are yours to find

When the person asks for options ("give me options", "I don't know what there is"), or has none to choose between,
finding them is a look-up (rule 3), whatever the decision's class. Do not hand the question back to them.

- **Search by every criterion they have given, the goal that started the decision first.** Only theirs, none you
  suppose: a decision that started with a cost going up is searched for what costs less before how it looks.
- **Leave out what the search shows failing one of those criteria**, naming each with the criterion ("left out: X, which
  costs more than what you have now"), so they can bring it back. One the source cannot judge stays: say which criterion
  is unchecked.
- **Say what the list is**: the criteria searched, the source, that it is a sample and not all there is, and how many
  you found and how many you kept.
- **Rule 2's order**, theirs before yours. Where they pick from the list, "none of these" comes last: it is no option of
  the decision, and on it you ask what they miss and search again.

All of this goes with the list, in the reply or in the context lines of the screen that offers it, and is not one of the
two lines between questions. With a tree file the search is a step (`how = "lookup"`, its `source`, a `reply` naming
what was kept and what was left out and why), and each one kept is an `[[option]]` `by` that step.

## Choosing the next question

Before each question, name the answer that would change the choice. If no answer would, do not ask. Among the questions
that could, take the one that leaves the fewest options standing in its worst answer; only on a tie, the one the person
answers most cheaply. With a tree file `decide-tree` does this count and names the question, so run it instead of
ranking in your head.

- **No cheap filters first.** A question that leaves the options as they are costs a turn and buys nothing, however
  cheap, and "is X acceptable at all?" does that until something else is settled. The ranking decides, and cost only
  breaks ties. A list too long to compare (more than 24 options) is still cut by halves first (`decide-bisect`), and
  what is left is compared. An "acceptable at X?" over a scale of values (a wait, a price, a size) is one threshold
  screen (`decide-bisect --mode threshold`), not one yes/no screen per value.
- **Neutral wording.** Ask about the criterion, not about your favourite.
- **One disconfirming question.** Once the answers favour one option, ask how it could fail, concretely enough for a
  yes/no: "If <specific thing> happened, would it still be acceptable?" Once, not every turn; again only if the
  favoured option changes. Its answer goes into the tree file like any other.
- **"Depends" is an answer.** Its note names what to ask next. A fact they do not know ("I don't know", or a
  "depends" that names nothing) is not asked again: it is to be found out.
- **No numbers the person did not give.** No invented probabilities or scores.

Between questions, at most two lines. The first: what the last answer settled or ruled out, in the person's own terms.
The second, with a tree file: why this question is next, or what it passed over (see "The tree file"). Not a verdict,
not praise. The line that says a screen is opening (see "Asking") comes after them and is not one of the two.

## Asking: screens, or chat

Four screens exist, each a terminal program on `PATH` (installed with `uv tool install` from this repo's checkout, see
its README) that takes its answer from the keys the person presses:

| Command | For | Input text | Result `answer` |
|---|---|---|---|
| `decide-yesno` | one filter or fact | first line the question, the rest context | `yes`, `no` or `depends`, with a `note` |
| `decide-choose` | one of 2 to 24 options | first line the question, each `- ` line an option, other lines context | the option's text |
| `decide-bisect` (halving, its default mode) | a list too long for `decide-choose`, cut to a shortlist | as `decide-choose`, with no cap on the options | a list: the options left, in the order given (one if it ran to the end) |
| `decide-bisect --mode threshold` | where "acceptable?" turns from yes to no along a scale | first line the question, each `- ` line a point of the scale, yes end first and no end last, other lines context | an object: `last_yes`, `first_no` (null at an end the answers did not pass) and `undecided`, the points left open |
| `decide-rank` | the person's own order of 2 or more items, which is better, two at a time | as `decide-bisect`, with no cap on the items | a list of tiers, best first, each a list of the items the person called the same |

Context is for facts the person needs to answer, never for arguments.

`decide-rank` shows two items side by side and the person says `h` (the left one is better), `l` (the right one) or `s`
(the same); `u` undoes. The items are placed one at a time, each by comparing it with the first item of the middle tier
of those placed (then of a tier above or below), so a pair that earlier answers settle is never asked, and the screen
ends by itself when every item is placed. It asks about n log n pairs at most, not all of them (seven items: at most 14
answers, not 21; the status line says how many are left), and the left item is always the earlier one in your list, so
keep rule 2's order. The whole run is your one question for the turn (rule 1): the first line says the criterion in one neutral
line ("Which ending is better?"). `answer` is the tiers, best first; `steps` holds each pair asked and what was said
(`left`, `right` or `same`), oldest first. It does not notice a taste that goes in a circle, because the pair that
would close it is not asked. A cancel (`q`) writes nothing and the answers given are lost, so use it for the few items a
question compares, not for a long list: that is cut by halves first (`decide-bisect`).

`decide-bisect` shows the options still standing in two halves, `a` and `b`, in the order given. A key keeps that half
and drops the other, until one option is left or the person presses `s` to stop with the ones left; `u` undoes a step.
Its first line asks which half to keep, by the person's own criterion. The halves follow the order of the options, so
keep rule 2's order and do not regroup the list to steer it. Each step drops half the list, so use it only on a list
too long to compare, and treat what comes out as a shortlist, not a decision. `steps` in the result says which options
each step dropped: that is the record of what was ruled out, and by which answer.

`decide-bisect --mode threshold` finds where "acceptable?" turns from yes to no. The person answers `y` or `n` at the
middle of the points still undecided (`u` undoes, `s` stops), at most four times for eight points, and the whole run is
your one question for the turn. What goes wrong is in the input and the result:

- **Yes end first.** The first point is the yes end and the last the no end. There is no flag to reverse it, and a list
  the wrong way round is read with every answer inverted. Word the question so that a yes at one point means yes at
  every point before it ("Is a wait of up to ... acceptable?"), and write the points in that order: `- 1 day`,
  `- 1 week`, `- 1 month`.
- **The scale's own order**, not rule 2's. The points are values the person gave or you looked up; any you made up to
  fill the range go in the Evidence.
- **Reading the result.** The answer turns after `last_yes` and before `first_no`. Look at `undecided` first: when it
  holds points, the person stopped and left that range, so report a range, not a settled point (rule 4), and a null
  bound may only mean the search did not get there. With `undecided` empty, a null `last_yes` means no at every point
  and a null `first_no` yes at every point. The screen cannot tell an answer that turns more than once from one that
  turns once, and `steps` (every answer, oldest first) does not show it: the wording above is the guard.

**The person can edit what you asked.** Every screen has an `e` key: it opens the question, its context and its options
(a yes/no screen has none) in the person's editor and shows what they save. So the result may answer something you never
sent. Read its `question` and `answer` against what you sent before you use either:

- **The question.** `question` in the result is the one the person left, whatever you wrote. The context is not in the
  result, so an edit of the context alone does not show. When `question` differs from yours, the answer is to their
  wording: put theirs in the record, never yours. Carry it into a tree file only if it still asks the same
  unknown (the step holds their question as `question`, then the fact); if it asks something else, or you cannot tell,
  write the step with a `note` and no fact or order row, and ask again once. A yes to a reworded question, written as
  the answer to yours, is answering for the person (rule 4).
- **The options.** A `decide-choose` `answer`, the options a halving leaves, and a threshold's `last_yes` and `first_no`
  may be options you never sent, added or reworded by the person. That is theirs, not a mistake: it joins the options
  after the ones already there (rule 2), and in a tree file it is an `[[option]]` `by` that step, with its cells left as
  gaps to ask, never filled. A pick outside your list is still the pick, and at the final question it is the Decision.
- **Rank.** The tiers of a `decide-rank` `answer` may hold an item you never sent, and may lack one you sent (the
  person took it out of the list). An item added is theirs: in a tree file an `[[outcome]]` with the item as its
  `words`, which no cell reaches, and the step's `note` says it was added. An item taken out gets no row, and the
  `note` says so; it is not an answer about that outcome.
- **Bisect.** The result does not say an edit happened. A halving's editor holds the options still standing, so an
  option dropped earlier does not come back, and the `steps` before the edit are about the lists before it: they say what
  was ruled out, not a path to `answer`. A threshold's editor holds the whole scale, so a point the person adds is theirs
  (not one you made up, so not for the Evidence's list of those), and the screen does not check the order they leave it
  in: read `last_yes` and `first_no` as points of their scale, which may not be the one you sent.

Use a fresh folder per question:

```sh
dir=$(mktemp -d)
printf '%s\n' "Is a week enough to try it?" "The trial starts Monday." > "$dir/in.txt"
decide-open -- decide-yesno "$dir/in.txt" --output "$dir/answer.json"
```

Exit status: 0 answered (read `answer.json`); 1 cancelled, nothing written (or the pane was closed before an answer);
2 the input is unusable (one option, a duplicate, empty, or more than 24 for `decide-choose`): fix it and run once more;
3 nothing was asked (no terminal, no way to open a pane, the person away, or the output is unusable). Any other status
means the screen did not run (127: a command not found): ask in chat.

A screen needs a terminal of its own, so a plain Bash call cannot run it (exit 3). `decide-open` runs it in a split pane
next to the session, waits for the pane, and exits with the screen's own status, as above. The pane sees `decide-open`'s
`PATH` and starts in its folder, so a screen on `PATH` is found in the pane too.

It needs `DECIDE_SPLIT` (or `--split`): a command that takes a shell line as its last argument, runs it in a second pane
and returns when the pane closes. That is the person's terminal setup and none ships here: never guess one. It opens
nothing, and exits 3 with the reason on stderr, when `DECIDE_SPLIT` is unset or the person has been away from the
keyboard for five minutes. A wait can take minutes, and the notice of a call that moves to the background is the one to
wait for: never poll or ask again. With a tree file, run each screen after the first as a background call
(`run_in_background`) and prepare the next question while it is open ("While a screen is open", under "The tree
file"). Otherwise use the longest Bash timeout.

**Say that a screen is opening.** Just before every call that opens one, the session's first, a prepared one and the
final question included, write one line in chat: that a screen is opening in a pane beside the session, and what it asks,
in the screen's first line word for word ("A screen is opening beside this session, asking: Is a week enough to try
it?"). A paraphrase can lean (rule 2) and drifts from the `question` you read back in the result. It is the screen's
question, not a second one (rule 1): say nothing more after it. Next comes the call, and with a tree file the preparing
that goes on while the screen is open.

**Without a pane** (`DECIDE_SPLIT` unset (say so once), exit 3, the command is not found, the person is away), ask the same thing in chat, with the same rules: yes/no as
"yes / no / depends (on what?)", a pick as lettered options, a halving as one turn per step: the two halves lettered
a and b, and "stop here" as a third, a threshold as one turn per point ("At <the middle of the points still
undecided>: yes or no?"), narrowing by each answer, with the points shown in the first turn. Yes or no only there:
a "depends" ends the search as `s` does, with the range left open, and the next question asks what it depends on. An
order as one turn for the whole list, not one per pair: the items lettered, "Best first, how would you rank these? Say
which are the same.", read as the tiers a run gives. If you use a question tool such as AskUserQuestion, do not
mark an option "(Recommended)" and do not move one first. Things only the person can say in words (a new option, a
constraint) are asked in chat, plainly.

**A cancel (exit 1)** says nothing about why. Ask in chat, once: skip this question, reword it, or stop?

**Options that are picture files** are looked at, not described: how a picture looks is for the person's eyes, and your
words stand in for it and lean (rule 2). No screen above shows pictures, so use a picture comparison. `f.sort_human
--format image` is one (the author's, not part of this repo): it puts two pictures side by side in a pane next to the
session, has the person say which is better, and writes the files out best first. It opens its own pane, so it runs
from a plain Bash call, not through `decide-open`, and waits like a screen (longest Bash timeout; if the call moves to
the background, wait for its notice). In the pane `h` and `l` show one picture alone, `k` says it is better, `j`
worse, `s` is a tie, `u` undoes and `q` finishes.

```sh
printf '%s\n' /abs/poster-a.png /abs/poster-b.png /abs/poster-c.png > "$dir/in.txt"
f.sort_human --format image --port 0 --top 1 --top-only -o "$dir/out.txt" "$dir/in.txt"
```

Where it is not installed (exit 127), or the session has no other picture comparison: list the paths lettered, ask the
person to open the files and say which, and leave out how they look.

- **One run is one question** for rule 1. The pane shows pictures only and has no first line, so the line that says it
  is opening (above) gives the criterion, in neutral words ("Which fits the poster better?"); end the reply with the run.
- **Ask for the best one**: `--top 1 --top-only`, one comparison per picture after the first, not the whole order. For
  a list too long to compare, `--top N` for the best few, treated as a shortlist; the rest come out in no order.
- **The files in rule 2's order**, two or more, no path twice, each an absolute path with no tab in it, and no
  captions or remarks on file names. Size, date or resolution are facts: look them up (rule 3), do not ask.
- **Earlier answers.** `f.sort_human` keeps each answer per file path for 30 days and does not ask the same pair again,
  whatever the question was then, which answers for the person (rule 4). When the same files were compared before for
  another question, pass copies in this question's fresh folder: a new path is a new picture to it.
- **Reading the result.** Exit 0: the run finished, and the first line of `out.txt` is the pick. Exit 3: it did not
  finish (the person quit, or closed the pane), and `out.txt` holds every file in the best order so far, or is empty.
  That is not a pick: report what it left open, as a range, not as chosen, and when it is empty it is a cancel: ask as
  above. Any other status means it did not run: ask in chat.
- **Stopping** ends on the same comparison, for the best one of those standing; with one picture left, the yes/no names
  its file. The written record gives each picture as its path.

## The tree file

A tree file is one decision written down: TOML, one file per decision, and the only state. You write it with Edit and
Write; `decide-tree FILE` reads it and prints JSON, whether to stop and which question is next, counted from the file
alone. Run it each turn; where it is not found (exit 127), go on without a file, by the rules above. Keep it where the
record goes (see "Where the files go"), as `NNNN-slug.tree.toml`. Start it once that place is known, before the first
question about the decision, from what the person said and what you looked up (made-up example, with an errand out):

```toml
decision = "Repaint the room: do it myself or hire a painter?"

[[step]]
id = "q1"          # q1, q2, ...: rising down the file, appended, never rewritten
how = "request"    # request | yesno | choose | bisect | threshold | sort | chat | lookup
reply = "I want the room a new colour. Should I paint it myself or hire a painter?"

[[option]]
id = "diy"         # ids: lowercase letters, digits, underscores (q<N> is for steps)
name = "do it myself"
by = "q1"          # the step that said it; a row you drew yourself has no `by`

[[option]]
id = "hire"
name = "hire a painter"
by = "q1"

[[unknown]]        # something not yet known, with the answers it could have
id = "quote"
question = "is the painter's quote within budget?"
answers = ["within", "over"]
cost = "errand"    # lookup | yesno | choice | threshold | ranking | errand: how it will be asked

[[unknown]]
id = "weekend"
question = "is the weekend free to paint?"
answers = ["free", "busy"]
cost = "yesno"

[[outcome]]        # where an option can end up, in the person's words
id = "hire_in"
words = "painted by the painter within budget"

[[outcome]]
id = "hire_over"
words = "painted by the painter over budget"

[[outcome]]
id = "diy_done"
words = "painted by me"

[[outcome]]
id = "old"
words = "old colour stays"

[[cell]]           # an option, in the states `when` names (some unknowns, or none), leads to an outcome
option = "hire"
when = { quote = "within" }
outcome = "hire_in"

[[cell]]
option = "hire"
when = { quote = "over" }
outcome = "hire_over"

[[cell]]
option = "diy"
when = { weekend = "free" }
outcome = "diy_done"

[[cell]]
option = "diy"
when = { weekend = "busy" }
outcome = "old"

[[step]]
id = "q2"
how = "chat"
question = "Best first, how would you rank these four endings?"
reply = ["painted by the painter within budget", "painted by me", "painted by the painter over budget", "old colour stays"]

[[order]]          # what the person said: one of better (best first), same, acceptable, not_acceptable
better = ["hire_in", "diy_done", "hire_over", "old"]
by = "q2"          # a step with the person's reply, never a look-up

[[step]]           # an errand sent: no reply yet, `for` the unknown it serves
id = "q3"
how = "chat"
question = "Ask the painter for a quote."
for = ["quote"]
```

When the quote comes back, append a step with the reply and the same `for`, and the fact: `[[fact]]` with `unknown =
"quote"`, `answer = "within"` (or `not = "over"`, to rule one answer out) and `by` that step.

- **Only these keys.** The reader names the row it refuses (exit 2): an unknown key, an id used twice, a cell, fact or
  order that names something that is not there, an order whose `by` is a look-up. Fix the row and run once more.
- **Words for the person, ids for the file.** Say outcomes, options and questions in the person's words, in rule 2's
  order; ids are only references.
- **A gap is a state with no cell for an option**, and that option cannot win there. Draw the cell from what the person
  said, or ask; never fill it with a guess. `gaps.count` above 0 says it.
- **`cost` on every unknown**, by how it will be asked: `lookup` (you can find it yourself: do it, rule 3), `yesno`,
  `choice`, `threshold`, `ranking`, or `errand` (a fact only the person can fetch, taking days: a quote, a test result,
  an answer from someone). A tie is broken by cost only when every question in it has one.

**Each turn**, starting from the file if one already exists for this decision (the person points to it, or it is where
the files go):

1. **Write what was said.** Append the answer as a step (`reply`: the person's word, or a look-up's finding with its
   `source`, marked first-hand or commentary), then the rows it gives, each `by` that step: a `[[fact]]` for an answer
   of an unknown, an `[[order]]` for what they said about outcomes. Steps, facts and orders are appended and a step is
   never rewritten; what the person says again about an outcome replaces what they said before, so append the new row.
   When the model grows (a new unknown, an outcome that splits in two), edit the cells it touches and say so in a step's
   `note`.
2. **Run `decide-tree FILE --ahead next`.** `--ahead ID` instead when the screen will ask another question than `next`
   (see "Ask the rest first"); no `--ahead` when you will not open a screen (see "While a screen is open").
3. **Read it.** `stop` true: see Stopping. `contradictions` lists what the person said that cannot all hold: ask again,
   the question is among `candidates`. `next` is the question to ask, and its entry in `candidates` has the `answers`,
   with who would be `best` and who would be `standing` under each. `next` null with `waiting` set: say what you wait for
   and end the reply with no question; an errand out is not a stop. `next` null, `waiting` empty and `stop` false:
   something is missing (look at `gaps` and `contradictions`); with nothing there, say you have no question the tree
   ranks and ask in chat what is missing.
4. **Say why, then ask `next`.** Why is the second line between questions: for each answer, in rule 2's order, who would
   be best, or with none best yet, who would stand, by their names ("Next: is the weekend free to paint? If it is, both
   options still stand; if it is busy, hiring is best."). Add, each time it happens, what the ranking passed over:
   `passed_over` names cheaper questions it went before ("I am asking X before Y, though Y is quicker to answer,
   because X narrows the options more; say so if you want Y first"), and a candidate whose `verdict` is `zero` is not
   asked ("the landlord's answer moves nothing: both options end the same"). When every answer to `next` leaves the same
   `standing`, it moves nothing yet and the ranking put it last: it is still asked, an errand out or not, because the
   person's order is what the answers will be read against; say so, so the person can call it noise. Ask an
   unknown on the screen its `cost` names (`decide-yesno` for a yes/no, `decide-choose` for a pick of its answers; a
   pair and a placement are asked as below) and
   write the answer as the file spells it ("yes" to the weekend is `free`). A "depends" gives no fact: a step with its
   `note`, then see "A fact they do not know", or the next run hands the same question back. A `next` whose `cost` is
   `lookup` is yours to look up: append the step and the fact, and run again; when the look-up does not answer it, see
   "A look-up that stays silent".
5. **Say what was ruled out.** When `ruled_out` gains an option, the first line says so, with the option that beats it
   ("do it myself is out: hiring is at least as good in every case and better in one"), so the person can say it is
   wrong; what they say again replaces the row (step 1).

**The person's order of the outcomes** is only what they said. Take none from a look-up, from how the options are
listed, or from what seems obvious. A comparison the file lacks is a question like any other: `decide-tree` lists each
one a standing option needs as a candidate of `kind` `placement` or `pair`, ranked with the unknowns, so do not ask the
person to rank everything first (most of it moves nothing). With the screens above:

- **A placement** ("is this ending acceptable?") is `decide-yesno`, first line "Is <the outcome's words> acceptable to
  you?". Yes is `acceptable = ["id"]`, no is `not_acceptable = ["id"]`. "Depends" says nothing: a step with its `note` and
  no row; what it depends on is the next thing to ask.
- **A pair** ("which is better?") is a `decide-rank` run, not a `decide-choose` per pair. When `next` is a pair, the
  items are the words of its two outcomes and of every other `pair` candidate's outcomes that touch the list so far
  (repeat until none is added), in the order of the `[[outcome]]` rows (rule 2). One run is the turn's one question
  and settles the pairs of that list together. It may ask again a pair the file already answers: the newest statement
  wins (step 1). Write one step, `how = "sort"`, its `reply` one string per tier, best first, tied items joined with
  " = ", and these rows, each `by` it:
  - `same = [...]` with the ids of each tier that holds more than one outcome;
  - `better = [...]` with one id per tier, best tier first, once for every way to take one outcome from each tier: one
    row when nothing is tied. A `better` list is one statement with no closure across statements, so a pair in two
    tiers is only read when some row holds both of them. No row for an outcome the person took out of the list.
  The screen's items are the outcomes' `words`: read each back to its id by them. One that matches no `words` is
  theirs (see "The person can edit what you asked"). A cancel is asked once in chat, as for any screen, and writes no row.
- What the person says about outcomes unasked ("I'd never accept B"), or in their opening words, is written the same
  way, `by` the step where they said it, and no more than they said.

**A look-up that stays silent** on the point the choice turns on (the text does not cover the case, or you found none
that does) leaves that point open: neither commentary that guesses at it nor your memory closes it. Say what was
settled and what is open. With no tree file, add who could answer the rest: it is the person's to fetch. With one:

- Write the look-up as a step: `how = "lookup"`, its `source`, a `reply` saying what it found and a `note` saying what
  it is silent on, with no `for` (a reply that names the unknown would read as its answer). What it does settle of an
  unknown is a `[[fact]]` `by` that step.
- The open point is an errand: set `cost = "errand"` on the unknown that asks it, or add one when none does, with the
  cells it touches (step 1). From there it is an errand like any other (below).

**A fact they do not know** is one an unknown asked for and they could not give: they say they do not know, or answer
"depends" and name no other fact, on a screen or in chat. Do not ask it again. Write their step as always, with no fact,
set the unknown's `cost` to `errand` and say so in that step's `note`, after their words (one you can look up after all
is a `lookup` instead: rule 3). From there it is an errand like any other (below): the question about sending it if not
asked yet, else the answer already given. A "depends" that does name a fact is not this: that fact is what to ask next,
added as an `[[unknown]]` with the cells it touches edited (step 1). Only an unknown becomes an errand: whether an ending
is acceptable, and which of two is better, only they can say.

**An errand** is an unknown with `cost = "errand"`. It takes days and is answered later, so it does not hold the
interview.

- **Ask once whether to send it now.** When an errand not yet sent is `next`, or has the same `key` as `next`, and some
  other question that is not an errand is still ranked, that turn's one question is on `decide-yesno`: "Send <what to
  fetch> now, and go on with the other questions meanwhile?", with the context "Sent now, it may turn out unneeded if
  the other answers settle the choice. Asked after, the choice waits for it." Append it as a step (`how = "yesno"`, the
  answer as `reply`, no `for`: a reply that names the unknown would read as its answer). Yes: send it. No, depends or a
  cancel: ask the rest first. The answer holds for every errand this session, so do not ask again.
- **Send it** as a request, not a question: what to fetch and from whom. Append a step with no `reply`, `for` its
  unknown. `decide-tree` then lists it in `waiting` and skips it as `next`: ask the best other question in the same
  reply, which still ends with one question. One request carries every errand to the same party that has a `rank` and is
  not out yet: one step, `for` each of their unknowns.
- **Ask the rest first**: take the first candidate by `rank` that is not an errand, since the tree does not know the
  answer and keeps returning the errand. When none is left, the errand is the next question: request it, and wait.
  The person can say "send it" at any turn; when what is left moves nothing yet, the second line says so.
- **When it comes back**, append its step and fact and run again. Its `for` names only the unknowns the reply answers: a
  reply that names one ends the wait for it. If `stop` is true while one is out, say it was not
  needed ("the answers so far settle it"); `waiting` is empty then, so go by the step you wrote.

**While a screen is open**, the next question can be made ready. A yes/no, or a pick among an unknown's answers, has a
few labels, so `ahead` in the result reads the file once for each: `then` has, per answer, the `stop`, `best`,
`standing`, `ruled_out`, `contradictions`, `waiting` and `next` that the file would give if that answer were written (an
unknown's answers; `yes` or `no` for a placement). A screen whose answer is no one label (`decide-rank`, `decide-bisect`)
has nothing to read ahead. Run the session's first screen in the foreground, so a missing pane shows at once (exit 3, see
"Without a pane"); once a screen has opened, launch each next one as a background call, then, for each answer whose
`next` is an unknown or a placement you would put on `decide-yesno` or `decide-choose` (not a `stop`, a contradiction, a
null `next`, an errand, a look-up, a threshold, a ranking or a pair: a rank run's list needs candidates `ahead` does not
hold), write what you will need, all of it in one call: `$dir/<answer>.in.txt` is that screen's input and
`$dir/<answer>.say.txt` the two lines of step 4 and 5, from that branch's `ruled_out`, `standing` and `next`, then the
line that says its screen is opening. Every other answer gets nothing and a full turn. End the reply there: the screen is
the question. At its notice, which carries only the exit status:

1. Read `answer.json`. Exit status 0, `question` the one you sent and `answer` one of the answers in `then` (read as
   step 4 and "A placement" read them), else nothing prepared is used: for any other status go by the exit-status
   paragraph above (the person may have gone away: exit 3, ask in chat), by "The person can edit what you asked" and
   "A cancel"; a "depends" is a full turn.
2. Do steps 1 and 2 as always: write the step and rows for that answer, run `decide-tree FILE --ahead next`.
3. When `stop` is false, nothing contradicts, and the question you would ask has the id that was prepared for that
   answer, say the lines of its `say.txt` and open its screen the same way, preparing from this run's `ahead`. Else go
   on from step 3 with the run's result as a full turn.

The reading is derived: never write it to the file, and never a row for an answer not given (rule 4). One pane at a
time. What the person types in chat while the pane is open is a turn of its own: answer it in a line and open no
screen; if it changes the file (an option, a constraint, an order), nothing prepared is used. What this saves is the
time you take to compose the next screen, not the calls, and only when the answer is the usual one: step 3 decides, so
the next question is never taken as known. A person who answers before you are done has waited for all of it, so keep
it short. With no tree file there is nothing to read ahead, and where a call cannot run in the background, or the person
asks, the screen runs in the foreground and nothing is prepared.

**The graph.** `decide-graph FILE` draws the tree file as text, for the person to read. The first time the second line
between questions names an unknown, end that line by telling them they can ask to see where things stand: a statement,
not a question (rule 1), and only that once.

- **When.** They ask where things stand, or why a question is next or was skipped: `decide-graph FILE`. They ask what a
  verdict rests on, or say a branch is wrong: `decide-graph FILE --view outcomes`. Not on other turns, and do not offer
  it at the stop: it names the side that the stop line leaves out.
- **Paste what it prints as it is**, in a fenced block, with nothing added, cut or reworded inside: a block you have
  changed is your picture, not the tree's. Your own words go outside it. The question waiting for an answer still comes
  last, after the block. Asked while a screen is open, the block is the whole reply: the screen already asks the
  question, so open no other.
- **Too long** (the outcomes view only): when the output says "too long to draw at once" and lists `--only` ids, do not
  paste it. Run `decide-graph FILE --view outcomes --only ID` for the part they asked about or said is wrong, and paste
  that. When they named none, that turn's one question is which part, in place of the one waiting: the options, then the
  unknowns, in the person's words and not as ids. You do not pick one (rule 2).
- Draw after the latest answers are in the file (step 1). Exit 2: the message names what is wrong; fix it and run again.
  With no tree file, or the command not found (127), say there is no graph: never draw one yourself.

## Stopping

Stop when no remaining question could move the decision across the line. With a tree file that is `stop` true, not your
own sense that nothing the person could say would change the pick: a fact they can fetch is a question, not a reason
to stop. Say so in one line without saying which side ("no further question I have would change what you pick"). Then
ask the final question, which is the person's decision: a pick among the options still standing (`standing`, which
leaves out `ruled_out`), or a yes/no when one is left ("Go with X?"). Their answer is the Decision. A cancel there is
not a decision: ask what is missing.

## Ending: write the decision down

Write it as an ADR where the files go (see "Where the files go"): in a decision log, with its next number and format;
in a folder with none, as `NNNN-slug.md`. Sections:

- **Context**: what was decided and why it came up; the facts that mattered, with where each came from.
- **Options**: those on the table, which were ruled out and by which answer (for a halving, each step's `dropped`; with
  a tree file, `ruled_out`).
- **Decision**: what the person chose, as they answered it, and what they do first.
- **Consequences**: what it makes easier, harder, or closes off.
- **Revisit when**: the observable thing that would reopen it (for a trial: the date and what to look for).
- **Evidence**: the questions and the answers, verbatim (with a tree file, its path, and what `decide-graph FILE` prints
  now that the choice is made, as it is, in a fenced block); the facts looked up; whether a recommendation was asked for
  and given.

Show the path and the Decision line in your reply, so the person can change it. Commit nothing unless asked.
