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
  to try, for how long, what would make them stop.
- **Hard to undo or costly**: look up what can be looked up first, then ask with more care.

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
two lines between questions.

## Choosing the next question

Before each question, name the answer that would change the choice. If no answer would, do not ask. Among the questions
that could, take the one that leaves the fewest options standing in its worst answer; only on a tie, the one the person
answers most cheaply.

- **No cheap filters first.** A question that leaves the options as they are costs a turn and buys nothing, however
  cheap, and "is X acceptable at all?" does that until something else is settled. The count decides, and cost only
  breaks ties. A list too long to compare (more than 24 options) is still cut by halves first (`decide-bisect`), and
  what is left is compared. An "acceptable at X?" over a scale of values (a wait, a price, a size) is one threshold
  screen (`decide-bisect --mode threshold`), not one yes/no screen per value.
- **Neutral wording.** Ask about the criterion, not about your favourite.
- **One disconfirming question.** Once the answers favour one option, ask how it could fail, concretely enough for a
  yes/no: "If <specific thing> happened, would it still be acceptable?" Once, not every turn; again only if the
  favoured option changes.
- **"Depends" is an answer.** Its note names what to ask next. A fact they do not know ("I don't know", or a
  "depends" that names nothing) is not asked again: it is to be found out, by you if you can look it up (rule 3), else
  by them: say what to fetch and from whom.
- **A look-up that stays silent** on the point the choice turns on (the text does not cover the case, or you found none
  that does) leaves that point open: neither commentary that guesses at it nor your memory closes it. Say what was
  settled and what is open, and who could answer the rest: it is the person's to fetch.
- **No numbers the person did not give.** No invented probabilities or scores.

Between questions, at most two lines. The first: what the last answer settled or ruled out, in the person's own terms.
The second: why this question is next, or what it passed over. Not a verdict, not praise. The line that says a screen is
opening (see "Asking") comes after them and is not one of the two.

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

**The person can edit what you asked.** Every screen has an `e` key: it opens the question, its context and its options
(a yes/no screen has none) in the person's editor and shows what they save. So the result may answer something you never
sent. Read its `question` and `answer` against what you sent before you use either:

- **The question.** `question` in the result is the one the person left, whatever you wrote. The context is not in the
  result, so an edit of the context alone does not show. When `question` differs from yours, the answer is to their
  wording: put theirs in the record, never yours. If it asks something else than yours, or you cannot tell, do not take
  the answer as one to yours: ask again once. A yes to a reworded question, taken as the answer to yours, is answering
  for the person (rule 4).

How `decide-rank` and the two modes of `decide-bisect` work and how to read their results, what the person's `e` key does
to each, and picture files are in "Screen details", the last section. A compaction keeps only the start of this file and
cuts it: if it is missing or cut short, invoke this skill again before you use them.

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
wait for: never poll or ask again. Use the longest Bash timeout.

**Say that a screen is opening.** Just before every call that opens one, the session's first and the final question
included, write one line in chat: that a screen is opening in a pane beside the session, and what it asks, in the
screen's first line word for word ("A screen is opening beside this session, asking: Is a week enough to try it?"). A
paraphrase can lean (rule 2) and drifts from the `question` you read back in the result. It is the screen's question,
not a second one (rule 1): say nothing more after it. Next comes the call.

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
words stand in for it and lean (rule 2). How to compare them is in "Screen details".

## Stopping

Stop when no remaining question could move the decision across the line. A fact they can fetch is a question, not a
reason to stop: while the choice still turns on one, say what is open and who could answer it, and end the reply there.
Say so in one line without saying which side ("no further question I have would change what you pick"). Then ask the
final question, which is the person's decision: a pick among the options still standing (those not ruled out), or a
yes/no when one is left ("Go with X?"). Their answer is the Decision. A cancel there is not a decision: ask what is
missing.

## Ending: write the decision down

Write it as an ADR in the person's own decision log (its folder, next number and format); in a folder with none, as
`NNNN-slug.md`.

The record holds the person's own words, and a folder may be published: know where it goes before you write it. Take
what is already settled: a place named in their words or their instructions, or the decision log (`decisions/`,
`docs/decisions/`, `docs/adr/`) of a working folder that has no remote. Else ask, in chat, "Where should the record of
this decision go?", as that turn's one question. Whether a folder has a remote is a fact, so look it up: `git -C
<folder> remote` prints a name when there is one, and fails outside a repository. With the question:

- **The working folder has no remote:** suggest its `decisions/`.
- **It has one:** say so, and that what is written there can be pushed for others to read. Suggest a folder that has
  none, such as `~/decisions/`. The working folder, its log included, is used only if they name it.

Sections:

- **Context**: what was decided and why it came up; the facts that mattered, with where each came from.
- **Options**: those on the table, which were ruled out and by which answer (for a halving, each step's `dropped`).
- **Decision**: what the person chose, as they answered it, and what they do first.
- **Consequences**: what it makes easier, harder, or closes off.
- **Revisit when**: the observable thing that would reopen it (for a trial: the date and what to look for).
- **Evidence**: the questions and the answers, verbatim; the facts looked up; whether a recommendation was asked for
  and given.

Show the path and the Decision line in your reply, so the person can change it. Commit nothing unless asked.

## Screen details

### decide-rank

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

### decide-bisect, halving

`decide-bisect` shows the options still standing in two halves, `a` and `b`, in the order given. A key keeps that half
and drops the other, until one option is left or the person presses `s` to stop with the ones left; `u` undoes a step.
Its first line asks which half to keep, by the person's own criterion. The halves follow the order of the options, so
keep rule 2's order and do not regroup the list to steer it. Each step drops half the list, so use it only on a list
too long to compare, and treat what comes out as a shortlist, not a decision. `steps` in the result says which options
each step dropped: that is the record of what was ruled out, and by which answer.

### decide-bisect --mode threshold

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

### What the `e` key does to each result

The first bullet, on the question, is in "Asking". The others:

- **The options.** A `decide-choose` `answer`, the options a halving leaves, and a threshold's `last_yes` and `first_no`
  may be options you never sent, added or reworded by the person. That is theirs, not a mistake: it joins the options
  after the ones already there (rule 2). A pick outside your list is still the pick, and at the final question it is the
  Decision.
- **Rank.** The tiers of a `decide-rank` `answer` may hold an item you never sent, and may lack one you sent (the
  person took it out of the list). An item added is theirs; an item taken out is not an answer about that item.
- **Bisect.** The result does not say an edit happened. A halving's editor holds the options still standing, so an
  option dropped earlier does not come back, and the `steps` before the edit are about the lists before it: they say what
  was ruled out, not a path to `answer`. A threshold's editor holds the whole scale, so a point the person adds is theirs
  (not one you made up, so not for the Evidence's list of those), and the screen does not check the order they leave it
  in: read `last_yes` and `first_no` as points of their scale, which may not be the one you sent.

### Picture files

No screen above shows pictures, so use a picture comparison. `f.sort_human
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
