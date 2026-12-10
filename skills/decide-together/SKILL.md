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
   alphabetical. Never mark one as recommended or put it first for that reason, not even where a question tool says to.
3. **Facts are looked up, judgments are asked.** Read the files, search, run the command. Ask only for what the person
   alone knows: what they value, what they can live with, what they have already tried.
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

## Choosing the next question

Before each question, name the answer that would change the choice. If no answer would, do not ask. Among the questions
that could, take the one the person answers most cheaply.

- **Eliminate before comparing.** Cheap filters first ("is X acceptable at all?"); a comparison only among the ones
  left.
- **Neutral wording.** Ask about the criterion, not about your favourite.
- **One disconfirming question.** Once the answers favour one option, ask how it could fail, concretely enough for a
  yes/no: "If <specific thing> happened, would it still be acceptable?" Once, not every turn; again only if the
  favoured option changes.
- **"Depends" is an answer.** Its note names what to ask next.
- **No numbers the person did not give.** No invented probabilities or scores.

Between questions, at most one line: what the last answer settled or ruled out, in the person's own terms. Not a
verdict, not praise.

## Asking: screens, or chat

Two screens exist, each a terminal program (`uv run` in a checkout of this repo, or installed) that waits for one key:

| Command | For | Input text | Result `answer` |
|---|---|---|---|
| `decide-yesno` | one filter or fact | first line the question, the rest context | `yes`, `no` or `depends`, with a `note` |
| `decide-choose` | one of 2 to 24 options | first line the question, each `- ` line an option, other lines context | the option's text |

Context is for facts the person needs to answer, never for arguments. Use a fresh folder per question:

```sh
dir=$(mktemp -d)
printf '%s\n' "Is a week enough to try it?" "The trial starts Monday." > "$dir/in.txt"
<open in a pane> decide-yesno "$dir/in.txt" --output "$dir/answer.json"
```

Exit status: 0 answered (read `answer.json`); 1 cancelled, nothing written; 2 the input is unusable (one option, a
duplicate, more than 24, empty): fix it and run once more; 3 no terminal or the output is unusable: nothing was asked.

A screen needs a terminal of its own, so a plain Bash call cannot run it (exit 3). It has to open in a split pane next
to the session, by something that runs a line in a new pane and returns when the pane closes; none ships with this skill
yet. A wait can take minutes: use the longest Bash timeout, and if the call moves to the background, wait for its
notice rather than polling or asking again.

**Without a pane** (no opener, exit 3, the command is not found, the person is away), ask the same thing in chat, with the same rules: yes/no as
"yes / no / depends (on what?)", a pick as lettered options. If you use a question tool such as AskUserQuestion, do not
mark an option "(Recommended)" and do not move one first. Things only the person can say in words (a new option, a
constraint) are asked in chat, plainly.

**A cancel (exit 1)** says nothing about why. Ask in chat, once: skip this question, reword it, or stop?

## Stopping

Stop when no remaining question could move the decision across the line. Say so in one line without saying which side
("no further question I have would change what you pick"). Then ask the final question, which is the person's decision:
a pick among the options still standing, or a yes/no when one is left ("Go with X?"). Their answer is the Decision. A
cancel there is not a decision: ask what is missing.

## Ending: write the decision down

Write it as an ADR in the person's decision log: the folder the project keeps them in (`decisions/`, `docs/decisions/`,
`docs/adr/`), the next number, its format. With no log, ask once where it goes, suggesting `decisions/NNNN-slug.md` in
the working folder. Sections:

- **Context**: what was decided and why it came up; the facts that mattered, with where each came from.
- **Options**: those on the table, which were ruled out and by which answer.
- **Decision**: what the person chose, as they answered it, and what they do first.
- **Consequences**: what it makes easier, harder, or closes off.
- **Revisit when**: the observable thing that would reopen it (for a trial: the date and what to look for).
- **Evidence**: the questions and the answers, verbatim; the facts looked up; whether a recommendation was asked for and
  given.

Show the path and the Decision line in your reply, so the person can change it. Commit nothing unless asked.
