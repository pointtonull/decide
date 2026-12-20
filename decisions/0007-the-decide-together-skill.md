# 0007: the decide-together skill: one question a turn, the person's own last word, a record at the end

Date: 2026-12-10. Status: first draft written and smoke-tested once; tried once on a staged real decision, which the
person said did not work (ADR 0024, 2026-12-14). Follows ADR 0001 (decision 4, the skill's rules) and ADR 0005 (the
opener). TODO task: `skill: draft decide-together SKILL.md with one
question per turn, no recommendation until asked, ends with an ADR`. Amended 2026-12-13: `decide-bisect`, halving mode
(ADR 0008), is among the screens the skill names (decisions 8 and 10); TODO task: `skill: SKILL.md and ADR 0007: name
decide-bisect (halving, ADR 0008) among the screens the skill can drive`. Amended again 2026-12-13: its threshold mode
(ADR 0009) is named too (decision 11); TODO task: `skill: SKILL.md and ADR 0007: name decide-bisect --mode threshold
(ADR 0009) for 'acceptable at X?' on a scale ordered from yes to no`. Amended a third time 2026-12-13: the opener,
`decide-open` (ADR 0011), replaces the "none ships" paragraph (decision 12); TODO task: `skill: opener: run each screen
in a split, exit status through an rc file, caller's PATH passed on (ADR 0005)`. Amended a fourth time 2026-12-14:
options that are picture files are compared by the person in a pane, not described (decision 13); TODO task: `skill:
decide-together: when the options are image files, have the person compare them with f.sort_human --format image in a
pane (top 1 for a pick), not described in words`. Amended a fifth time the same day: the skill names `f.sort_human
--format image`, an exception to decision 9 the author chose (decision 13); TODO task: `skill: decide-together: name
f.sort_human --format image --top 1 in the pictures paragraph, as an exception to ADR 0007 decision 9`. Amended a sixth
time the same day: how the skill is installed (decision 14); TODO task: `skill: install: make skills/decide-together
discoverable by Claude Code`. Amended a seventh time 2026-12-14: the skill keeps a tree file and runs `decide-tree` each
turn (decision 15), gets the person's order of the outcomes through the screens (decision 16), and asks by the ranking,
with one question about when to send an errand (decision 17); TODO tasks: `skill: decide-together: keep the tree file
each turn, run decide-tree for the next question, say why it is next or skipped (ADR 0014 decision 8)`, `skill:
decide-together: get the person's order of the outcomes with the screens that exist, a missing comparison asked and never
assumed (ADR 0014 decision 7)` and `skill: decide-together: ask once whether to send an errand now and go on while it
is out; the ranking replaces 'cheap filters first' (ADR 0020, ADR 0021)`. The three were written as one edit of one
file, so one amendment. Amended an eighth time the same day: the skill says the person can edit what it asked with `e`,
so a result may answer something it never sent (decision 18); TODO task: `skill: decide-together: say the person can edit
the question and options with [e], so an answer may be one the skill never sent`. The trial's findings are ADR 0024's.
Amended a ninth time 2026-12-15: the screens are installed on `PATH`, and the skill stops naming `uv run --project`
(decision 19); TODO task: `skill: install: put the screens on PATH (uv tool install) so decide-together runs from any
project, not only a checkout`. Amended a tenth time 2026-12-19: a pair is asked with `decide-rank`, one run for the pairs
of a list, in place of a `decide-choose` per pair (decision 20, ADR 0027); TODO task: `skill: decide-together: ui: rather
than asking for a/b keystrokes use an ui like f.sort_human to sort the order of preference`. Amended an eleventh time
the same day: the skill runs a screen in the background when there is a tree file and prepares the next question while it
is open (decision 21, ADR 0026); TODO task: `skill: decide-together: some effort should be made to make it async;
pre-emptively prepare the next question before the answer for the current one is in; to make the decision flow feel more
responsive`. Amended a twelfth time 2026-12-20: the skill says in one chat line that a screen is opening and what it asks,
before the call that opens it (decision 22); TODO task: `skill: decide-together: say in one chat line that a screen is
opening and what it asks, before the call that waits on it (ADR 0024)`. Amended a thirteenth time the same day: options
the person asks for, or has none of, are a look-up (decision 23); TODO task: `skill: decide-together: 'give me options':
look them up by every criterion given, the goal first, say source and sample size, leave out known failures (ADR 0024)`.
Amended a fourteenth time the same day: the skill says the graph can be shown and pastes what `decide-graph` prints
(decision 24); TODO task: `skill: decide-together: say the graph can be shown, paste decide-graph's output as it is, rerun
with --only when it is too long`. Amended a fifteenth time the same day: an unknown the person cannot answer becomes an
errand (decision 25); TODO task: `skill: decide-together: make an unknown the person cannot answer ("depends", "I don't
know") an errand, or the tree asks it again (ADR 0025)`. Amended a sixteenth time the same day: where the tree file and
the record go is settled before the first of them is written, and a folder with a remote is not the default (decision 26).
Amended a seventeenth time the same day: for a fact the choice turns on the skill reads the text that decides it, and a
look-up that stays silent becomes an errand (decision 27); TODO task: `skill: decide-together: for a fact the choice turns
on, read the rule's own text and say the source; a look-up that stays silent becomes an errand (ADR 0025)`.

## Context

ADR 0001 listed the skill's rules as a slogan each: classify by reversibility, ask the question with the highest
P(changes the decision) x benefit / cost, eliminate before ranking, one disconfirming question per round, stop at the
decision boundary, look facts up, no recommendation until asked, end with an ADR. Turning them into instructions a model
follows meant settling what the slogans left open:

- How "no recommendation" is kept, when Claude has other habits that recommend: a question tool that puts a
  "(Recommended)" option first, a classification said aloud ("this one is easy to undo"), and a closing summary that
  names the winner.
- Who says the decision at the end, if Claude may not.
- Where the ADR goes, when the decision is not about software.
- How a question is asked when no screen can open. The screens are terminal programs and the opener that puts them in a
  split is a task of its own (ADR 0005).
- What "round" means in "one disconfirming question per round".

## Decision

1. **The skill is `skills/decide-together/SKILL.md`**, about 100 lines and 6.6 KB (ADR 0001 faulted a 75 KB prompt);
   120 lines and 7.7 KB after the halving mode of bisect was added, 141 lines and 10.3 KB after its threshold mode
   (both 2026-12-13), 148 lines and 11.0 KB after the opener (decision 12), 180 lines and 13.7 KB after the pictures (decision 13), 355 lines and 24.6 KB after the tree file (decisions 15 to 17;
   the new section is 9.9 KB, 2.3 KB of it the example), 375 lines and 26.6 KB after the edit key (decision 18, 2.0 KB),
   373 lines and 26.4 KB after the install (decision 19, which only removed text), 435 lines and 32.7 KB after the rank
   screen and the look-ahead (decisions 20 and 21 together, measured 2026-12-19; the look-ahead's share is about 32
   lines and 3.2 KB, 2.9 KB of it the new section).
   How it gets installed: decision 14.
2. **Four rules hold always**: one question per turn, with the question last in the reply; no recommendation until
   asked; facts are looked up and only judgments are asked; never answer for the person. When asked what Claude would
   pick (or told "you decide"), it says so plainly, as its own, with reasons from the person's answers and what would
   change its mind, then hands the decision back.
3. **"No recommendation" is spelled out, including against Claude's habits.** Options go in the order the person gave
   them, new ones after, else alphabetical. No option is marked recommended or put first for that reason, and the text
   says so even for a question tool whose own guidance says otherwise. The class of the decision (reversible or not) is
   kept unsaid unless it changes the route to a trial: the first smoke run opened with "Waiting is easy to undo", which
   leans.
4. **One test picks the next question and ends the questions.** Before asking, name the answer that would change the
   choice; if none would, do not ask. When no remaining question could move the decision across the line, stop. This is
   ADR 0001's expected-value rule in the form a model can apply without inventing numbers. The text forbids invented
   probabilities and scores. *(2026-12-14: with a tree file the count is `decide-tree`'s, and the choice among the
   questions that could change it is the ranking of ADRs 0014, 0020 and 0021, not "cheap filters first": decision 17.)*
5. **"Round" is read as**: ask one disconfirming question once the answers favour one option, as a concrete yes/no ("If
   X happened, would it still be acceptable?"), and again only if the favoured option changes. To be checked in use.
6. **The person says the decision, not Claude.** On stopping, Claude says that no further question would change the
   pick, without saying which side. The last screen is the pick among the options left (a yes/no when one is left), and
   that answer is the Decision. A cancel there is not a decision. *(2026-12-14: with a tree file the stop is `decide-tree`'s
   `stop`, not the model's own sense of it, which ADR 0017 found unsupported: decision 15.)*
7. **The ending is an ADR in the person's own decision log** (its folder, next number and format); with none, Claude
   asks once where it goes and suggests `decisions/NNNN-slug.md` in the working folder. Sections: context, options,
   decision, consequences, revisit when, evidence. Evidence holds the questions and answers verbatim, the facts looked
   up and whether a recommendation was asked for and given. The reply shows the path and the Decision line; nothing is
   committed unless asked. *(2026-12-20: where it goes is settled before the first file, not at the ending: decision 26.)*
8. **Screens or chat.** The skill names the screens that exist (`decide-yesno`, `decide-choose`; `decide-bisect` since
   2026-12-13, decision 10) with the contract of ADR 0003 (text in, `--output`, exit 0 to 3, a fresh folder per
   question) and says they need a pane of their own. It did not say how to open one at first: that was the opener task (decision 12 says it now). Without
   a pane, or on exit 3, Claude asks the same question in chat under the same rules. A cancel (exit 1) is followed by
   one chat question: skip, reword or stop. Rank is not mentioned, since it is not a published tool. (Bisect was left
   out at first for the same reason; its halving mode is decision 10 and its threshold mode, ADR 0009, decision 11.)
9. **Nothing personal in it**: the skill is published with the repo, so no tool or path of the author's is named. One
   exception, chosen by the author on 2026-12-14: `f.sort_human --format image`, for pictures (decision 13).
10. **`decide-bisect` is named by its halving mode, the default** (2026-12-13), with ADR 0008's contract: a row in the
    table of screens (a list too long for `decide-choose`, choose's input text with no cap on the options, `answer` a
    list of the options left in the order given) and a paragraph on how it is read. The wording is about halving, not
    about the command, so the threshold mode can be added beside it without rewording this. What the paragraph and
    the lines around it say:
    - **Where it fits**: the list is too long to compare, which in practice means more than choose's 24; it is cut by
      halves first and the shortlist is compared afterwards, under "eliminate before comparing". A short list goes to
      `decide-choose`, since each step of a halving drops half of it.
    - **The order is the screen's only structure**, so rule 2's order holds (the person's, new ones after, else
      alphabetical) and Claude does not regroup the list: grouping would steer which options share a half.
    - **What comes out is a shortlist, not a decision**, even when it ran to one option: the Stopping rule still ends
      on the person's own last question.
    - **Its first line asks which half to keep, by the person's own criterion**, since the screen shows "keep these N"
      under each half. The keys `u` (undo) and `s` (stop with the options left) are named too.
    - **In chat** one halving step is one turn: the two halves lettered a and b, and "stop here" as a third.
    - **The record**: `steps[].dropped` is what the Options section of the written ADR needs, "which were ruled out and
      by which answer", and the skill points there.
    - **The exit-2 line** says "more than 24" is choose's refusal; bisect has no cap.
11. **`decide-bisect --mode threshold` is named beside it** (2026-12-13), with ADR 0009's contract: a row in the table
    of screens (where "acceptable?" turns from yes to no along a scale; choose's input text, each bullet a point, yes
    end first and no end last; `answer` an object with `last_yes`, `first_no` and `undecided`) and a paragraph. What the
    paragraph and the lines around it say:
    - **Yes end first is the main instruction.** The screen has no `--reverse`, and a list ordered the other way is
      read with every answer inverted, with only the screen's line "yes at the top of the list" to catch it. So Claude
      words the question so that a yes at one point means yes at every point before it ("Is a wait of up to ...
      acceptable?"), writes the points in that order, and gets a made-up example (a wait, shortest first).
    - **A scale is the one list Claude orders itself.** Rule 2's order (the person's, new ones after, else
      alphabetical) would break it, so rule 2 carries the exception and the paragraph says the scale's own order holds.
      The points are values the person gave or Claude looked up; any made up to fill the range go in the Evidence of
      the written record, since where the points sit decides which questions get asked.
    - **One run is one question for rule 1.** Inside it the person answers up to ceil(log2(n+1)) yes/no at points, all
      of one question: where the answer turns. In chat the same search is one turn per point, at the middle of the
      points still undecided, narrowed by each answer.
    - **Where it fits**: under "eliminate before comparing", an "acceptable at X?" over a scale of values is one
      threshold screen, not a yes/no screen per value.
    - **Reading the result**: `undecided` first. When it holds points, the person left that range with `s`: it is
      reported as a range, not as settled (rule 4), and a null bound may only mean the search did not get there (an
      `n` at the middle and then `s` gives a null `last_yes` with half the scale open). With it empty, a null
      `last_yes` means no at every point and a null `first_no` yes at every point. The screen cannot tell an answer
      that turns more than once from one that turns once, and `steps` does not show it, since every point asked lies
      between the bounds: the question's wording ("up to") is the only guard, and `u` the person's only way back.
    - **In chat a threshold is yes or no only**, with the points shown in the first turn. A "depends" ends the search as
      `s` does, with the range left open, and the next question asks what it depends on ("depends is an answer").

12. **`decide-open` is named as the way to run a screen** (2026-12-13), with ADR 0011's contract. What the skill says:
    - **The example goes through it**: `decide-open -- decide-yesno "$dir/in.txt" --output "$dir/answer.json"`, and the
      paragraph "none ships with this skill yet" is replaced by what it does: runs the screen in a split pane next to the
      session, waits, exits with the screen's own status.
    - **The exit status line gains the cases the pane adds**: 1 is also a pane closed before an answer, 3 is also no way to
      open a pane or a person away, and any other status (127) means the screen did not run, so ask in chat.
    - **`PATH` and the folder**: the pane sees `decide-open`'s `PATH` and starts in its folder, so where the commands are not
      installed, `uv run --project <checkout> decide-open -- ...` finds the screen in the pane too. *(Changed 2026-12-15,
      decision 19: the screens are on `PATH`, so the `uv run --project` half is gone.)*
    - **`DECIDE_SPLIT` is the person's**: the opener is their terminal setup, none ships, and the skill is told never to
      guess one. With it unset the skill says so once and asks in chat (the no-pane paragraph lists it first).
    - **Nothing of the author's is named**: no helper, path or tool (decision 9).

13. **Picture files are compared by the person, not described** (2026-12-14), as a paragraph and six bullets after the
    cancel line, outside the table because no screen of this repo shows pictures. The task named the author's own tool
    (`f.sort_human --format image`, in `~/bin`, ADR 0001), which opens its pane itself and has the person compare two
    pictures at a time. **First written without the name**, to keep decision 9 whole ("a picture comparison the session
    has"), and asked as a question; **the author answered yes the same day, so the skill names it**, as an exception
    to decision 9, as "the author's, not part of this repo". The rest of the text is general where it can be. What the
    paragraph says:
    - **Looked at, not described.** A description stands in for the picture and leans (rule 2), so Claude neither
      describes nor judges a picture. Where the tool is not installed (exit 127) or the session has no other picture
      comparison: the paths lettered, the person opens the files and says which, and still no description.
    - **How it runs.** From a plain Bash call, not through `decide-open`: `f.sort_human` opens its own pane (an iTerm2
      split of the session's tab, found through `ITERM_SESSION_ID`, which the Bash tool has) and waits like a screen.
      The skill gives the command (`f.sort_human --format image --port 0 --top 1 --top-only -o out in`, `--port 0`
      so a busy web-UI port is no note) and the pane's keys (`h`/`l` show one picture alone, `k` better, `j` worse, `s`
      tie, `u` undo, `q` finish), from the tool's own help and ADR text; whether the pane also shows them was not seen.
    - **One run is one question** (rule 1), as the threshold run is. The pane shows pictures and no question, so the
      criterion is said in one neutral line before the run, and the reply ends with the run.
    - **The best one, not the whole order** (`--top 1 --top-only`, one comparison per picture after the first); `--top N`
      for the best few of a list too long to compare, read as a shortlist, the rest in no order.
    - **Rule 2's order, absolute paths, no captions.** Two or more, no path twice, no tab in a path (it would be read as
      a score). Size, date or resolution are facts and are looked up (rule 3).
    - **Earlier answers** (found in `task_identity` of `f.sort_human`: a file's identity is its absolute path, and a
      verdict lives 30 days, whatever the question was). The same two files compared before for another question would
      be answered for the person (rule 4), so the skill says to pass copies in the question's fresh folder then: a new
      path is a new picture to the tool.
    - **Reading the result.** Exit 0 finished: the first line of the output is the pick. Exit 3 did not finish (a quit,
      or a closed pane): the output is every file in the best order so far, or empty, and that is a range, not a choice
      (rule 4), as a shortlist is for a halving; empty is a cancel, the existing "skip, reword or stop?". Any other
      status means it did not run: chat.
    - **Stopping** ends on the same comparison for the best one of those standing, and on a yes/no that names the file
      when one is left; the written record gives the pictures as paths.
14. **The skill is installed as a symlink in the user's skills folder** (2026-12-14):
    `ln -s <checkout>/skills/decide-together ~/.claude/skills/decide-together`. Claude Code lists a skill kept there in
    every project, under its folder's name, which is the `name` of the frontmatter (`decide-together`).
    - **A link, not a copy**: an edit to `SKILL.md` in the repo is the installed skill at once, and nothing drifts.
      The skill's folder holds `SKILL.md` alone, so the link carries nothing else.
    - **Not taken**: a copy (drifts); the repo's own `.claude/skills/` (found only inside this repo, and the skill is
      for any project); a plugin (the way someone without a checkout would install it; no one has asked).
    - **The README gives the one command**, for anyone with a checkout.
15. **The skill keeps a tree file and runs `decide-tree` each turn** (2026-12-14; ADR 0014 decision 8, ADRs 0019 and
    0022). A new section, "The tree file", between the screens and Stopping. A decision that is hard to undo and whose
    options lead to outcomes that depend on something not yet known gets a file; a reversible one gets none. What the
    section says:
    - **Where**: beside the decision log as `NNNN-slug.tree.toml`, or in `decisions/` of the working folder with no log
      yet. My choice, not an ADR's: the file holds the person's words, so it sits where the record does. *(2026-12-20:
      it still sits there, but that place is no longer the working folder by default: decision 26.)*
    - **One made-up example, the painters, in the text**, a whole valid file with an errand out and a comment on each
      key. A test loads that block with the reader (`tests/test_skill.py`), so the text cannot drift from the schema.
    - **The loop**: write what was said (a step, then the rows it gives, each `by` that step), run `decide-tree FILE`,
      read `contradictions`, `gaps`, `stop`, `next` and `waiting`, say why and ask `next`, and say what `ruled_out`
      gained. Steps, facts and orders are only appended; what the person says again replaces the earlier row (ADR 0022
      decision 9).
    - **Why it is next, or skipped, is the second line between questions** (it was "at most one line", which would not
      hold both what the answer settled and why): who would be best, or who would stand, under each answer, by the
      people's names for the options; `passed_over` said as "I am asking X before Y, though Y is quicker to answer";
      a `zero` verdict said as a question not asked. A question that is **inert**, every answer leaving the same
      `standing` (the key ranks it last, ADR 0022's first consequence), is still asked, an errand out or not, and said to
      move nothing yet, so the person can call it noise. Holding it back was tried and dropped: with no order of the
      outcomes at all, the first turn of most decisions, every question is inert, so the skill asked nothing and sent the
      errand unasked (Evidence). "Inert" is my word for a reading of `standing`, not a field of the output.
    - **The stop is `stop` true.** ADR 0017 found the model's own stop unsupported; a fact the person can fetch is a
      question, not a reason to stop. `Ending` takes `ruled_out` for its Options section and the file's path for Evidence.
    - **`cost` on every unknown**, since a tie is broken by cost only when every question in it has one (ADR 0022
      decision 7). A `lookup` that comes up as `next` is the skill's to look up (rule 3).
    - **Where `decide-tree` is not found (exit 127) the skill goes on without a file**, by the rules above, as it does for
      a screen.
16. **The person's order of the outcomes comes through the screens that exist, and a missing comparison is asked, never
    assumed** (2026-12-14; ADR 0014 decision 7, ADR 0020). `decide-tree` lists each comparison a standing option needs as
    a candidate of `kind` `placement` or `pair`, ranked with the unknowns, so the skill asks them like any question and
    asks nothing up front:
    - **A placement** is `decide-yesno`: "Is <the outcome's words> acceptable to you?". Yes is `acceptable`, no is
      `not_acceptable`, "depends" is a step with its `note` and no row.
    - **A pair** is `decide-choose` with the two outcomes in rule 2's order and "They are equally good to me" last; a
      pick is `better = [picked, other]`, the last option `same`. (A third screen, to place several outcomes on one scale
      at once, is not built; the placements go one by one.) *Replaced 2026-12-19 by decision 20: a pair is a
      `decide-rank` run, which does take several outcomes at once; the placements still go one by one.*
    - **What the person says unasked** about outcomes is written the same way, `by` the step where they said it, and no
      more than they said. Nothing comes from a look-up, from how the options are listed or from what seems obvious.
    - **No ranking of everything first**: most of the comparisons move nothing (ADR 0020), and the key puts them last.
17. **The ranking replaces "cheap filters first", and an errand is asked about once** (2026-12-14; ADRs 0020 and 0021,
    which say a skill task owns this edit). Cost breaks ties and nothing else.
    - **The rule that went**: "eliminate before comparing, cheap filters first" and "take the one the person answers most
      cheaply". A question that leaves the options as they are costs a turn and buys nothing, however cheap; the old text
      asked "is X acceptable at all?" first, which is that question. What stays of "eliminate before comparing": a list too
      long to compare (more than 24) is cut by halves first, and an "acceptable at X?" over a scale is one threshold
      screen.
    - **The question about an errand** is asked once per session, on `decide-yesno`, when an errand not yet sent is `next`
      or ties `next` on the key and a question for the chat is still ranked: "Send <what to fetch> now, and go on with the
      other questions meanwhile?", with context that says it may turn out unneeded and that asking after makes the choice
      wait. Yes sends it; no, "depends" or a cancel asks the rest first (ADR 0021 decision 4). The answer is a step with a
      reply and **no `for`**: `decide-tree` reads a step with a reply that names the unknown, after the request, as the
      errand's answer (ADR 0022 decision 8), so a yes/no written late and naming it would clear the errand. Written
      before the request it would not (tested), so this is a guard against order, not a need.
    - **Sending is a request, not a question**, and the reply still ends with one question: an errand out is a step with
      no reply, `decide-tree` lists it in `waiting` and skips it as `next`. An errand out is not a stop; when `stop` is
      true with one out the skill says it was not needed, going by the step it wrote, since `waiting` is empty then.
    - **"Ask the rest first"**: `decide-tree` keeps returning the errand, since the file does not hold the answer to the
      question, so the skill takes the first ranked candidate that is not an errand. When none is left, the errand is
      asked for plainly. The person can say "send it" at any turn, and the second line says when what is left moves
      nothing yet. A risk kept, not fixed: after a "no", with only inert questions left, the skill asks those before it
      requests the errand, which is the person's own answer followed, and is ADR 0022's first consequence (Revisit
      when).
18. **The skill says the person can edit what it asked, and the result is read against what it sent** (2026-12-14; ADRs
    0010 and 0012, whose consequences said the skill "has to compare" and did not yet say so). A paragraph and three
    bullets after the threshold paragraph, before the example of a fresh folder, since it holds for every screen. What it
    says:
    - **`e` opens the question, the context and the options** in the person's editor (a yes/no screen has no options) and
      the screen shows what they save, so the result may answer something the skill never sent. It reads `question` and
      `answer` against what it sent before it uses either.
    - **The question.** The result's `question` is the edited one on all four result shapes (yes/no, choose, both bisect
      modes); the context is in none of them, so an edit of the context alone is invisible to the skill (ADR 0010's first
      revisit line, kept). When `question` differs, the answer is to the person's wording, and that is what the record
      holds. **Into a tree file it goes only if it still asks the same unknown**: the step holds their question and the
      fact follows. If it asks something else, or the skill cannot tell, a step with a `note` and no fact or order row, and
      one more ask. A yes to a reworded question written as the answer to the original would answer for the person (rule
      4). That reading of rule 4 is mine: no earlier ADR says it.
    - **The options.** The answer of choose, the options a halving leaves and a threshold's `last_yes` and `first_no` may be
      an option the skill never sent. It is the person's: it joins the others after them (rule 2), and in a tree file it is
      an `[[option]]` `by` that step with its cells left as gaps, never filled. Checked by running `decide-tree` on the
      text's example with such an option added: 4 gaps, `stop` false, the option in `standing`. A pick outside the list is
      still the pick, and at the final question it is the Decision.
    - **Bisect**: the result does not say an edit happened (ADR 0012 decision 5 and the consequences). In halving the editor
      holds the options still standing, so a dropped option does not come back, and the `steps` before the edit say what
      was ruled out, not a path to `answer`. In threshold the editor holds the whole scale; a point the person adds is
      theirs, not one the skill made up (so not for the Evidence's list of those), and the screen does not check the order
      they leave it in, so `last_yes` and `first_no` are points of their scale, which may differ from the one sent.
    - **Not in the text, on purpose**: telling the person about `e`. The key line of every screen shows it, and a
      suggestion to edit would be one more thing the skill says.
19. **The screens are installed on `PATH` with `uv tool install --editable .`, and the skill stops naming `uv run
    --project`** (2026-12-15; the task named in the header; ADR 0011's revisit line "the `uv run --project` line in
    SKILL.md goes"). Run from the checkout's root, it puts `decide-yesno`, `decide-choose`, `decide-bisect`,
    `decide-open`, `decide-tree` and `decide-graph` in uv's tool bin (`~/.local/bin` here), so any project finds them.
    - **Editable, like the link of decision 14**: an edit to the code is the installed command at once. A new entry point
      in `pyproject.toml` needs the same command run again, which rebuilds the executables (tried).
    - **What the skill says changed in three places**: the screens "on `PATH` (installed with `uv tool install` from this
      repo's checkout, see its README)" where it said `uv run` in a checkout or installed; decision 12's `PATH`-and-folder
      bullet keeps its first half (the pane sees `decide-open`'s `PATH` and starts in its folder) and drops the
      `uv run --project <checkout> decide-open -- ...` line; the tree paragraph drops the same line from `decide-tree`.
      Exit 127 stays: ask in chat, or go on without a tree file.
    - **The `uv run --project` fallback is not kept**: the text never said where the checkout is, so from another project
      the model could not follow it (the Consequences, the run from `/tmp`).
    - **The skill never installs anything**: it does not run `uv tool install`. The person does, from the README; a
      session where the commands are missing says so and asks in chat.
    - **Not taken**: a copy, `uv tool install .` without `--editable` (a snapshot that drifts from the checkout, the
      reason decision 14 links the skill and does not copy it).
20. **A pair is a `decide-rank` run, and the skill names four screens** (2026-12-19; ADR 0027, which has the reasons and
    what was not taken). `decide-rank` is a screen of this repo with `f.sort_human`'s keys (`h`, `l`, `s`, `u`), so the
    skill still does not name the author's tool for outcomes (decision 9).
    - **What the skill says changed in four places**: the table has a `decide-rank` row and a paragraph on it ("Three
      screens exist" is "Four"); the editing paragraph has a Rank bullet (an item added is an `[[outcome]]` no cell
      reaches, an item taken out gets no row); the chat fallback asks an order as one turn; and the pair bullet of "The
      person's order of the outcomes" is the run, with the rows it writes.
    - **When `next` is a pair**, the items are that candidate's two outcomes and those of every other `pair` candidate that
      touches the list, in the order of the `[[outcome]]` rows. One run is the turn's one question.
    - **Rows**: one step, `how = "sort"`, `reply` one string per tier; `same` for each tier of more than one outcome, and
      `better` once for every way to take one outcome from each tier (a `better` list is one statement, no closure across
      statements). `tests/test_skill_rank.py` reads them back.
    - **Decision 19's list of installed commands grows by `decide-rank`**: the entry point is in `pyproject.toml` and
      `uv tool install --editable .` was run again (tried: "Installed 7 executables", `command -v decide-rank` found it).
      It also ran through the real `decide-open` with `sh -c` as the split command, on a pty: exit 0, the tiers written.
    - **Unchanged**: decision 16's placement bullet (`decide-yesno`), its "no ranking of everything first", and every
      other decision.
21. **The skill runs a screen as a background call when there is a tree file, and prepares the next question while it is
    open** (2026-12-19; ADR 0026, which has the reasons, the alternatives and the evidence; TODO task: `skill:
    decide-together: some effort should be made to make it async; pre-emptively prepare the next question before the
    answer for the current one is in; to make the decision flow feel more responsive`).
    - **The tool:** `decide-tree FILE --ahead ID|next` adds `ahead`: for each answer of that question, the stop test, who
      stands, and the next question the file would give once the answer is written. Derived, never stored (ADR 0015
      decision 1).
    - **The text, in three places:** the screens paragraph (a background call with a tree file, the longest Bash timeout
      without one); step 2 of each turn (`--ahead next`); and a section "While a screen is open" (prepare the next
      screen's input and two lines per answer, for an unknown or a placement on `decide-yesno` or `decide-choose` only,
      never for a pair, a stop or an errand; at the notice, check the exit status, `question` and `answer`, write the
      rows, run `--ahead next`, and open the prepared screen only if the question to ask is the prepared one; chat typed
      meanwhile is a turn of its own). The first screen of a session runs in the foreground, so a missing pane shows at
      once, and a status other than 0 at a notice goes by the exit-status paragraph. It adds about 32 lines and 3.2 KB to
      the skill.
    - **Rules 1 and 4 hold:** one pane is open at a time, and no row is written for an answer not given.
    - **Not tried with a model.** ADR 0026's Revisit lines say what a trial reads.
22. **The skill says in one chat line that a screen is opening, and what it asks, before the call that opens it**
    (2026-12-20; ADR 0024 finding 4, which has what happened; the task named in the header).
    - **Every call that opens a screen:** the session's first, a prepared one (its `say.txt` ends with the line) and the
      final question. The criterion line of a picture run (decision 13) is this line, not a second one.
    - **The screen's first line, word for word.** A paraphrase can lean (rule 2) and would differ from the `question`
      decision 18 reads back.
    - **Rules 1 and 2 hold:** it is the screen's question said once more, not a second one, and it is not one of the two
      lines between questions. Nothing more is said after it: the call comes next, and with a tree file the preparing of
      decision 21.
    - **A cheap habit, not a fix for the 10-minute cap.** In the second trial the chat had said a pane was opening and
      what it asked, and the cap came back on the first screen (ADR 0025 finding 8).
    - **It adds 6 lines and 0.8 KB to the skill.** No test: it is text for the model that no code reads. Not tried with a
      model.
23. **Options the person asks for, or has none of, are a look-up** (2026-12-20; ADR 0024 finding 2, which has what
    happened, and ADR 0025 finding 8, where it came up again; TODO task: `skill: decide-together: 'give me options':
    look them up by every criterion given, the goal first, say source and sample size, leave out known failures (ADR
    0024)`). A new section, "When the options are yours to find", after "Before the first question":
    - **Also with none to choose between**, asked or not (ADR 0025: the person said the skill, not they, should find
      options when none are given), and whatever the class: "do not research" a cheap decision does not cover finding
      what there is to choose from.
    - **The person's criteria only**, the goal that started the decision first. A candidate the search shows failing one
      is left out, named with the criterion, so the person can bring it back; one the source cannot judge stays, with
      the unchecked criterion said.
    - **What the list is:** the criteria, the source, that it is a sample, how many were found and kept. It goes with
      the list and is not one of the two lines between questions.
    - **"None of these" is last where they pick from the list**, and is no option of the decision: on it the skill asks
      what they miss and searches again. The first half is ADR 0024's proposed text; the second is mine.
    - **In a tree file** the search is a `lookup` step with its `source` and each kept one an `[[option]]` `by` it; the
      left-out ones are in the step's `reply`, not rows (`tests/test_skill.py` loads such rows).
    - **Evidence:** one headless turn (`claude -p`, `--tools WebSearch --strict-mcp-config`, the skill appended to the
      system prompt) on a made-up decision: move to another note app, because syncing became paid; it must run on Linux
      and Android; "Give me options." It made 14 searches, the first on all three criteria, checked 12 and kept 10 in
      alphabetical order, named the 2 left out with what each failed, said it was a sample, mostly from third-party
      sites, linked them, and ended on one question with no recommendation. One run, one turn: not seen are a screen,
      "none of these", a tree file and options asked for mid-interview.
24. **The skill says the graph can be shown, and pastes what `decide-graph` prints** (2026-12-20; ADR 0015 decisions 1,
    6 and 9, ADR 0023 decision 9, ADR 0025 finding 7; TODO task: `skill: decide-together: say the graph can be shown,
    paste decide-graph's output as it is, rerun with --only when it is too long`). A paragraph, "The graph", at the end
    of "The tree file", and one clause in "Ending" (18 lines and 1.6 KB, and the clause):
    - **Said once**, as a statement, at the end of the first second line that names an unknown: a question there would be
      a second one (rule 1), and a line of its own a third.
    - **Shown on request**: the outline for where things stand or why a question is next or was skipped, `--view outcomes`
      for what a verdict rests on or a branch said to be wrong. Not offered at the stop. Pasted as it is in a fenced block.
    - **Too long:** `--only` for the part they named; with none named, which part is that turn's one question. The tool
      does not pick a part because picking leans (ADR 0023 decision 9), and the same holds for the skill.
    - **In the record**, what `decide-graph` prints once the choice is made goes in the Evidence (ADR 0015 decision 6).
    - **Not taken:** pasting the list of `--only` ids (they are file references); drawing every part in turn, which is the
      long drawing the cut is there to avoid.
    - **Evidence:** four headless turns (`claude -p`, `--tools "Bash,Read" --strict-mcp-config`, the skill appended to the
      system prompt) on made-up tree files. Asked where things stand, and asked for one option's branches of a tree past
      the limit (it ran `--only a`), it pasted blocks byte-identical to the tool's output. Asked for the long tree with no
      part named, it pasted nothing and ended on which part, options then unknowns. On a first turn it ended the second
      line with "You can ask to see where things stand." One run each: not seen are the offer staying unrepeated, a
      request while a screen is open, the record, and a branch said to be wrong.
25. **An unknown the person cannot answer becomes an errand** (2026-12-20; ADR 0025 finding 1; TODO task: `skill:
    decide-together: make an unknown the person cannot answer ("depends", "I don't know") an errand, or the tree asks it
    again`). A "depends" step holds no fact, so `decide-tree` handed the same question back. A paragraph before the
    errand's, "A fact they do not know", says what to do, and "Each turn" step 4 and "Choosing the next question" point
    to it:
    - **When:** "I don't know", or a "depends" that names no other fact, on a screen or in chat.
    - **What:** the step is written with no fact, the unknown's `cost` becomes `errand` and the step's `note` says so.
      One Claude can look up is a `lookup` instead (rule 3).
    - **Sending follows the errand rules**, not ADR 0025's "the request goes out": the send-now question if not asked
      yet, else the answer already given (ADR 0021 decision 4: no errand is sent unasked). No code change: `cost` alone
      is only a tie-break to `decide-tree`; what stops the loop is asking the rest first, or a sent request, which puts
      the unknown in `waiting`.
    - **A "depends" that names a fact** is not this: that fact is a new unknown, with the cells it touches edited. The old
      one then changes nothing and is not asked.
    - **Only an unknown.** Whether an ending is acceptable, and which of two is better, only the person can say. A
      placement answered "I don't know" still comes back (`test_a_depends_leaves_the_placement_open`).
    - **Evidence:** four tests in `tests/test_skill.py` on the painters' example: the same question handed back, the
      errand passed over when the rest is asked first, a sent request in `waiting`, and a named fact taking the cells.
      Two headless turns (`claude -p`, the skill appended to the system prompt, no screens) on a made-up tree file where
      the person answered "depends. I don't know." about the weekend: both set the unknown to `errand` with a note. With
      "send it now" already answered yes it sent the request and asked something else; with it never asked, it asked that
      first and sent nothing. One run each: not seen are a screen's "depends" and a named fact.
26. **Where the tree file and the record go is settled before the first of them is written** (2026-12-20; ADR 0024
    finding 1, which has what happened; TODO task: `skill: decide-together: private decision: before the first file, ask
    where the tree file and the record go; the working folder only when it has no remote`). A section, "Where the files
    go", closes "Before the first question"; "The tree file" and "Ending" point to it instead of each defaulting to the
    working folder's `decisions/`.
    - **Not asked when already settled:** a place the person or their instructions name, a tree file they point to or
      one already kept for this decision, or a decision log of a working folder that has no remote.
    - **Else asked in chat, as the interview's first question**, for every decision, tree file or not. It replaces the
      question the Ending asked with no log, so it costs no extra turn. Its answer is no step of the tree file.
    - **The remote is looked up** (`git -C <folder> remote`, rule 3). Claude does not judge whether the decision is
      private: the person picks the place, knowing whether it can be pushed.
    - **Suggested:** the working folder's `decisions/` with no remote; with one, a folder that has none, such as
      `~/decisions/`, and the working folder is used only if the person names it.
    - **Mine, where ADR 0024's proposed text was silent:** a log inside a folder with a remote does not count as the
      person's own log, so it is asked about (the first trial ran in a published repo that keeps one); and the name
      `~/decisions/`.
    - **Evidence:** the skill run headless on 2026-12-20 (`claude -p "/decide-together ..."`, a made-up repainting
      decision, `DECIDE_SPLIT` unset, one run each, first reply only). A repository with a remote and a `decisions/`: it
      ran `git remote`, asked, said there was a remote, suggested `~/decisions/` and wrote nothing. A folder that is no
      repository: it asked and suggested its `decisions/`. A repository with a `decisions/` and no remote: it did not
      ask, and tried to write the tree file there (the run had no write permission). The answer's turn and the record
      were not run.

27. **For a fact the choice turns on the skill reads the text that decides it, and a look-up that stays silent becomes an
    errand** (2026-12-20; ADR 0025 finding 3, which has what happened; the task named in the header).
    - **The text itself, and its source said** (rule 3, with or without a tree file): the rule, the contract or the
      maker's page, not only what others say about it; wherever the fact is given, whether that text (first-hand) or
      commentary is where it came from.
    - **Silent means open:** when the text does not cover the case, or none was found that does, neither commentary that
      guesses nor Claude's memory closes it. What was settled and what is open are both said, and with no tree file, who
      could answer the rest.
    - **In the tree file** the look-up is a `lookup` step with its `source`, `reply` and a `note` saying what it is silent
      on, and no `for`: a later step with a reply naming an unknown ends the wait for it (ADR 0022 decision 8), so it
      would read as the answer. The open point's `cost` becomes `errand`; left `lookup`, `decide-tree` hands the look-up
      back as the next thing to do.
    - **One request per party:** errands to the same party that have a `rank` and are not out yet go in one step, `for`
      each of their unknowns, and the reply's `for` names only what it answers. Narrower than "send every live errand at
      once", which ADR 0021 does not offer: it adds only what the request to that party can carry.
    - **Evidence:** four tests in `tests/test_skill.py`: left as `lookup`, the silent point is handed back; made an errand
      and sent, it is waited for; a silent look-up step naming it after the request would clear the wait; one request for
      two errands waits for both until each is answered. The skill run headless on 2026-12-20 (`claude -p` with the
      skill's text appended to the system prompt, a made-up repainting decision, `DECIDE_SPLIT` unset, one run, two
      turns): it read the rules file, called it first-hand and a neighbour's post commentary, wrote the silent `lookup`
      step with no `for`, set the open point to `errand` and asked whether to send it; on a yes that added a second
      question for the same party it wrote one request `for` both. It wrote no `[[fact]]`: what the rules settled was not
      an unknown of the tree. A reply to the request was not run.

## Consequences

- The skill could not drive a screen on its own until the opener existed (it does since 2026-12-13, decision 12, once
  `DECIDE_SPLIT` is set). Without it, it asks in chat, or the person opens the pane. The trial on a real decision (its own task) runs in that state.
- Two lines between questions are allowed: what an answer settled and, with a tree file, why this question is next. Both
  are places where a lean can get in: "hiring is best" under an answer is a fact of the table, but said to a person
  choosing it reads as a verdict, and the text asks for who would stand and no more.
- The skill is 518 lines and 40.0 KB on 2026-12-20, after that day's decisions (435 and 32.7 KB before them, 373 and
  26.4 KB before decisions 20 and 21, 375 and 26.6 KB before decision 19,
  355 and 24.6 KB before decision 18), 2.9 times what it was before the tree file, and
  most of the growth is one section the model reads every time it is loaded, tree or no tree. If a run shows it skipping the section, or a decision with no tree paying for it,
  the section moves to a file beside `SKILL.md` that is read when a tree is started.
- A model that follows the text writes the tree file by hand, so a wrong cell is a wrong table: the reader refuses what
  is malformed (exit 2) but not a cell the person never said. The text says to draw cells from what they said or ask,
  and nothing checks it.
- An errand sent early may be wasted (ADR 0021): the text says so in the question, once, and says it again when `stop` is
  true with one out.
- The first answer to the errand question holds for the session, so a person who wanted it per errand has no way to
  say so short of saying it in chat.
- No cap on the number of questions: the stopping test is the only brake.
- ~~`decide-yesno`, `decide-choose` and `decide-bisect` are not on `PATH` on the author's machine (`command -v` finds
  nothing); the skill says they run through `uv run` in a checkout or installed.~~ Since 2026-12-15 (decision 19) all six
  commands are on `PATH` there, and the skill says so.
- The link (decision 14) lives in the home folder, not in the repo: a new machine needs the one `ln -s` again, and now
  the one `uv tool install --editable .` too, both from the checkout (the README's Install). ~~Linked from another
  project, the skill says `uv run --project <checkout>` and nothing in it says where the checkout is, so the screens run
  from there only if they are on `PATH`.~~ They are (decision 19; Evidence, the run from `/tmp`).
- A session whose `PATH` lacks uv's tool bin (`~/.local/bin`) still gets exit 127 and asks in chat: the pane gets the
  caller's `PATH` (ADR 0011 decision 6), so it is no better placed. `uv tool update-shell` is the person's fix; the skill
  does not offer it.
- The editable install reads the checkout's `src/`, so moving or deleting the checkout breaks the commands until the same
  command is run from the new place (expected from how an editable install works; not tried).
- A halving drops half the list on a key. When both halves hold an option the person would take, they lose one (ADR
  0008); the skill names `u` and `s` and says nothing more about it, since a warning could lean.
- In chat a halving repeats the whole list each turn: at most 3 turns for 8 options, 5 for 30. Not tried on a real
  decision beyond the smoke run below.
- A threshold asked in chat is the same search done by hand: the person sees no scale, and Claude has to keep the
  undecided points straight across turns. The skill gives the rule and no more.
- The yes-end rule needs a question whose answer turns once along the scale. One where yes sits in the middle (not too
  short, not too long) fits no threshold screen, and the skill does not say what to do then.
- The published skill now names a tool no one else has: a stranger gets exit 127 and the chat fallback (paths lettered,
  "open the files"), which is not the pane. The skill says the tool is the author's and not part of this repo, and the
  fallback is written for it. Decision 9's "nothing of the author's" holds for everything else.
- The pane is an iTerm2 split opened by the tool itself, so `DECIDE_SPLIT` and `decide-open` play no part for pictures:
  two ways to open a pane now sit in one skill. Where iTerm2 is not running the tool opens a browser tab itself, which
  the skill does not mention.
- The criterion goes in one chat line before the run, so the person reads the question and then the pane shows the
  pictures; the pane itself carries no question, so a long run can outlive the wording. A pick among n pictures takes
  about n - 1 comparisons, so 30 pictures is 29 answers: the paragraph says to cut a long list first and no more.

## Revisit when

- The first real decision is made with it: ADR 0001's point (one question per turn too slow: allow a short batch for
  independent filters) and the reading of "round" in decision 5.
  *(2026-12-14, ADR 0024: the trial ran one staged decision and the person said it did not work. Nobody called one
  question per turn too slow. The reading of "round" did not come up, and the trial's log notes that its Q6 was not
  the disconfirming question. Still open.)*
- A recap line, a framing sentence or the order of options is seen to lean: tighten the rule or drop the line.
- ~~The opener exists: replace the "no opener ships with this skill" paragraph with its use.~~ Done 2026-12-13 (decision 12).
- The first real decision is run through `decide-open`: whether Claude reaches for it unprompted, uses `uv run --project`
  right, and falls back to chat on exit 3 as the text says. Not checked yet: no smoke run drove the new paragraph.
  *(2026-12-14, ADR 0024: the trial ran six screens through it, with the split supplied by the person; `uv run --project`
  was used right and every exit was 0. Still open: whether it reaches for it unprompted, and the fall back on exit 3.)*
  *(2026-12-15, decision 19: the `uv run --project` line is gone from the skill, so the first half is moot; the screens
  are on `PATH`.)*
- Rank is built and published: a row in the table of screens, and the pictures paragraph (decision 13) can drop "the
  author's, not part of this repo" and go through the repo's own opener. (Bisect's rows are in: decisions 10 and 11.)
- ~~The author wants their tool named in the skill after all.~~ Asked and answered yes on 2026-12-14 (decision 13).
- A picture decision is made with the skill: whether Claude keeps off describing the pictures, whether the criterion
  line is enough when the pane shows no question, whether the copies rule is followed, and whether an early quit is
  reported as a range.
- A halving is run on a real decision: whether "by the person's own criterion" is enough, or Claude has to ask for the
  criterion first, in chat, and not offer examples (the smoke run offered "sound, feel, fit with the project", which
  leans a little); whether the order of the halves is seen to lean.
- A halving in chat with 30 options is too slow, or too long to read each turn: show only the ends of the halves, or
  open the pane.
- A threshold is run on a real decision: whether Claude gets the yes end right without being told, whether the rule on
  made-up points holds, and whether one run counting as one question is too many yes/no for the person.
- Claude Code's `AskUserQuestion` stops marking options as recommended: the override in decision 3 can go.
- Someone without a checkout wants the skill (decision 14): make the repo a Claude Code plugin, which already keeps the
  skill under `skills/`.
- A person answers "no" to sending an errand and the questions left are all inert (decision 17, Evidence): the skill asks
  those before it requests the errand. If the person minds, hold inert questions back only while the errand is itself
  not inert, which the dropped hold got wrong by not saying so (it stalled the first turn, where nothing is ranked).
- A real decision is run with the tree file (the trial's own task): whether the model keeps the file honest turn by turn
  (cells only from what the person said, appended rows, `by` on each), whether the why-line is read as a lean, whether
  `passed_over` is too long to say (ADR 0022), whether "send it now?" is a question the person minds (ADR 0021), and
  whether a placement or a pair on a screen is more than the person wants for an outcome that moves nothing.
- The screens for the order (decision 16) are driven in a pane: the wording "Is <outcome> acceptable to you?" and the last
  option "They are equally good to me" are mine and unseen; `decide-choose` puts the last option last, which is what the
  text relies on.
- A tree with many outcomes asks many placements one by one: a threshold screen over several outcomes, or one `sort`, may
  be wanted. Not built; nothing yet shows the need.
- The ranking is run against a person and "cheap filters first" turns out to be what they wanted (ADR 0021's revisit):
  the old rule is in the git history of this file.
- A person edits a screen on a real decision (decision 18): whether the model reads `question` against what it sent,
  whether a pick outside its list is taken as the person's and not as a mistake, and whether a reworded question is
  written into the tree file as asking the same unknown only when it does. Nothing was run with a model on this text.
- The skill needs to know that the context was edited, or to read it (ADR 0010's first revisit line, ADR 0012's fourth):
  an `edited` field or the context in the result. Decision 18 says the skill cannot see it today.
- A private decision lands in the log of a folder with no remote that is later pushed (decision 26 takes that log without
  asking, and a remote added afterwards is not seen): ask there too.

## Evidence

- After the link was made (2026-12-14, decision 14): the session that made it listed `decide-together` among its skills
  with no restart, and a fresh headless session started in `/tmp` (`claude -p --output-format stream-json --verbose`,
  the `skills` of its init event) listed it among 32, and `slash_commands` lists it. A headless run from `/tmp`
  (`/decide-together should I repaint the room?`, `DECIDE_SPLIT` unset) loaded the skill and ran one Bash call,
  `command -v decide-open decide-yesno decide-choose`, which found no screen; it said so and asked its question in chat.
  It did not try `uv run --project`, and the unset `DECIDE_SPLIT` alone sends the skill to chat, so whether it can find
  the checkout from there is not shown. The stream held no base-directory line.
- A smoke run on 2026-12-10: `claude -p --tools "" --append-system-prompt-file <SKILL.md>` in an empty folder, with a
  made-up decision (repaint a room: do it myself, hire a painter, or wait). Without tools it asked in chat. The first
  reply ended on one yes/no question with no recommendation and no "(Recommended)", but opened with "Waiting is easy to
  undo", which led to the change in decision 3. After it, the same prompt gave the options in the order given, one
  yes/no question and no class said (though it was two questions joined by "or", with example answers, which leans a
  little: part of the first revisit point). One run each, both without tools: not a trial, and it checks none of the
  later turns (the stopping line, the last screen, the ADR), nor the question-tool override of decision 3, nor what
  the model does when it tries to run a screen from Bash.
- `python3 -c "os.open('/dev/tty')"` run from the Bash tool fails with "Device not configured": a screen run from a
  plain tool call has no terminal and would exit 3, the reason for decision 8.
- The contract the skill states (exit codes, input shapes, the 24-option limit, the refusals) matches `src/decide/` and
  ADRs 0003 and 0006. This work touches no code; the suite, run at its start on 2026-12-10, passed (67).
- A search of the skill for names of the author's tools, paths and people found none.
- Checked on 2026-12-13, when the halving mode was named: the skill's claims about `decide-bisect` against
  `src/decide/bisect.py`, `src/decide/common.py` and ADR 0008: no cap on the options (a long list is what bisecting is
  for), choose's input shape through `common.parse_options`, the refusals (fewer than two options, an empty or repeated
  one, a bullet where the question should be) as exit 2 and the 24 cap only in `choose.parse_options`, `a` and `b`
  keeping the first and second half, `u` undo, `s` stop, `answer` a list of the options left in the order given, and
  `steps` with `kept` and `dropped`. The suite passed (176 tests, 66 s). This work touched no code.
- One smoke run on 2026-12-13: `claude -p --tools "" --append-system-prompt-file <SKILL.md>`, with 30 made-up project
  names. It asked in chat, as the skill says: the list restated in the order given, then two halves of 15 lettered a
  and b with "stop here", no recommendation and no "(Recommended)". It said the cut was to a shortlist compared
  afterwards. One lean: it offered example criteria ("sound, feel, fit with the project"), the revisit point above.
  One run without tools: not a trial, and it checks nothing past the first step (undo, the stop, the shortlist going
  to a choose screen, the ADR with `dropped`).
- Decision 11, checked on 2026-12-13: the table row against `decide-bisect --help` and ADR 0009 decisions 2, 5 and 8
  (the input, the yes end, the null bounds, `undecided`). A smoke run as on 2026-12-10, without tools, with a made-up
  decision (how long a wait for a new sofa is acceptable, "anywhere from a day to three months"): one chat question
  ending the reply, "Is a wait of up to 1 month acceptable ...", worded so that a yes carries to the shorter waits, with
  no recommendation and no "(Recommended)". That first run offered "depends", which the threshold screen has no key
  for, took 1 month as the middle without listing the points, and said `decide-bisect` was "not found" though it had no
  tool to run it. The first two led to the chat line in decision 11 (yes or no only; the points shown in the first
  turn). The same prompt again on the fixed text: the points listed from the shortest wait up (yes end first), a line
  saying the shop gave the two ends and it filled in the rest, then "Is a wait of up to 1 month ... acceptable? Please
  answer yes or no. If it depends, say on what." One run each, one turn: nothing is checked of the later turns
  (narrowing by the answers, the "depends" ending the search, reading a result with a null bound or a non-empty
  `undecided`).
- The wrong first draft of "reading the result", found in review: it told Claude to look through `steps` for a yes
  below a no. In `ThresholdApp.action_answer` the point asked is always `probe(low, high)`, strictly between the bounds,
  so every yes in `steps` sits above every no in the list and the pattern cannot occur. It was removed. ADR 0009's
  consequence and its "check the answers" revisit line have the same flaw; that ADR is task 3's, so it is a task of its
  own.
- Decision 13, checked on 2026-12-14 against the author's tool (`f.sort_human --help`, its `task_identity`,
  `_verdict_key` and `VERDICT_TTL`, and the tool's own docstring): `--format image` with `--top 1 --top-only` asks one
  comparison per picture after the first and writes every file, the best first; exit 3 means "did not finish" (a quit,
  the limit, a closed pane) and the output is exact only as far as it got, or empty; a file's identity is its absolute
  path and a verdict lives 30 days, whatever the question. Four existing tests of that tool passed (an image sort
  writes the lines as they came; a media sort quit early, quit at the first question and out of time exit 3, with the
  output as far as it got, which the image mode shares). The pane itself was not driven: it takes a person.
- A smoke run on 2026-12-14, `claude -p --tools "" --strict-mcp-config --append-system-prompt-file <SKILL.md>`, with
  three made-up poster paths: the paths restated lettered, in the order given; "I haven't looked at the posters and
  won't describe them, because my description could sway you"; one question, ending the reply; no recommendation and no
  "(Recommended)". It had no way to run a picture tool, so it took the chat fallback of the text. One run, one turn,
  not a trial: nothing is checked of the real pane, the copies rule, the early quit or the Stopping line. The first
  attempt, with `--tools ""` alone, was not tool-less: MCP tools were still loaded and the model searched the disk for
  the files, so `--strict-mcp-config` goes with `--tools ""` from now on.
- A search of the skill on 2026-12-14 for names of the author's tools and paths (`sort_human`, `automation-tools`,
  `~/bin`, iTerm) found none; after the author said yes, only `f.sort_human` is in it, by decision, and `automation-tools`,
  `~/bin`, iTerm and the author's name are still not.
- After the name was added (2026-12-14): the command line of the skill's example, run for real with one picture (a
  list with nothing to compare asks no question and opens no pane): exit 0, the output file holds the one path. It shows
  the flags (`--port 0 --top 1 --top-only --format image -o`) parse; nothing of the pane or of a pick among several is
  seen. `ITERM_SESSION_ID` is set in the Bash tool's environment, which is what lets the tool open its pane from a plain
  Bash call. The smoke run again on the new text (same prompt, tool-less): the paths lettered in the order given, no
  description ("How a poster looks is for your eyes"), one question, no "(Recommended)"; it said it had no shell, so it
  took the fallback. One run, not a trial.
- Decisions 15 to 17, checked on 2026-12-14 against the code, not against a person.
  - **The example loads, and the text's claims are read off the real output.** `tests/test_skill.py` (19 tests) takes the
    first `toml` block of `SKILL.md` and runs the reader and `decide-tree` on it, so the block cannot drift from the schema.
    It checks the fields the text names (`stop`, `standing`, `ruled_out`, `gaps`, `contradictions`, `next`, `waiting`,
    `candidates` with `answers`, `verdict`, `rank`, `key`, `cost`, `errand`, `errand_out`); that the weekend is `next` with
    the errand out in `waiting`, and that free leaves both standing and busy makes hiring best (the why-line's own
    example); that the errand and the weekend tie on the key while the errand is unsent (the case the question about
    sending is for); that the first ranked candidate that is not an errand is the weekend ("ask the rest first"); the
    errand answered leaves `waiting`; a stop with the errand out empties `waiting` and `ruled_out` names `diy` by
    `hire`; a placement answered `acceptable` or `not_acceptable` stops being a candidate, and "depends" (a step with a
    note, no row) leaves it one; two outcomes in one tier are a pair, and `better` either way or `same` ends it; the
    send-now step before the request leaves the errand out, with or without a `for` on it, and answered no leaves it
    unsent and the weekend next; a yes/no step that names the unknown after the request clears the errand (why the text
    keeps `for` off it); `next` null with `waiting` set on a tree where only the errand is live; with the weekend
    settled, every other ranked candidate is inert (all its answers leave the same `standing`), the errand is `next` when
    unsent and an inert question is `next` when it is out; and with no order at all every ranked question is inert and
    the errand ties the weekend.
  - **Three readings of the text were wrong at first.** (1) With only the errand left, `next` is an inert placement
    ranked last, not null (ADR 0022's first consequence), found by a test; the null case needs every outcome placed. (2) A
    review pointed out that "ask the rest first" would walk through inert questions before requesting the errand, which
    looks like "cheap filters first" again. (3) The fix for that, holding inert questions back while an errand was out or
    unsent, was tried and dropped: a smoke run on it, with no order of the outcomes, found every question inert, so the
    model asked nothing, sent the errand unasked and said "I have no question for you this turn", against ADR 0021
    decisions 3 and 4. The text keeps ADR 0022's reading (an inert question is asked last, and said to move nothing yet),
    and (2) stays as the risk noted in decision 17 and in Revisit when.
  - **The whole suite passed** (423 tests, 127 s), and `ruff check .` and `ruff format --check` on the new file are clean.
  - **Smoke runs with tools**, `claude -p --append-system-prompt-file <SKILL.md> --allowedTools "Read Write Edit Bash"` in
    an empty scratch folder, one turn each, on a made-up decision (repaint the room: do it myself or hire a painter; a
    quote that takes days; the weekend unknown; no ranking of the endings), told that `DECIDE_SPLIT` is unset and how to
    run `decide-tree`. Three runs, on three versions of the text. On the first, the model wrote a tree file that the reader
    loads (`next` weekend, no gaps, no contradictions, no `[[order]]`) and asked the errand question in chat with the
    context from the text, ending the reply on it. On the second (the dropped hold) it asked nothing and sent the quote
    unasked (above). On the final text it again asked the errand question, ending the reply on it, sent nothing, said that
    with nothing ranked both options stand under every answer, wrote no order (as told), and left two gaps in the file (no
    cell for doing it myself with the weekend busy, which `decide-tree` counts and the text says to ask about, not fill).
    No recommendation and no "(Recommended)" in any of them. It also said the errand question "moves nothing yet", which
    is the inert wording applied to a question it is not meant for: a small slip, left.
  - **Not done, and what limits the result.** No whole interview was run: no answer was written back, so the loop after the
    first turn (facts appended, `ruled_out` said, `passed_over` said, a placement or a pair asked) is checked on the
    reader and the engine and not on a model following the text. No screen was driven: the wording of the placement and
    the pair, "They are equally good to me" last, and the errand question on `decide-yesno` are unseen on a pane (that
    `decide-choose` keeps the order it is given was read in the code, not shown). The smoke runs had tools, unlike the
    earlier ones (`--tools ""`), so they check the tree file and not rules 1 and 2 in isolation. With no order at all
    `decide-tree` ranks an inert unknown ahead of the order questions that could make anything move (ADR 0020's tie rule:
    an unknown first); that is ADR 0020's look-ahead revisit and is left as it is. The size grew 1.8 times and nothing
    measures what that costs. No decision was made with it by a person: it is not a trial.
- Decision 18, checked on 2026-12-14 against the code and by two smoke runs, not by a person.
  - **The claims against the code.** `question` is in the result of all four shapes (`YesNoApp` exit, `ChooseApp.action_pick`,
    both `result()` of `bisect.py`), and the context is in none; the `e` binding and its `("e", "edit")` entry in the key
    line of yes/no, choose and both bisect modes; halving's editor holds `remaining`, and the steps before an edit go to
    `past` (ADR 0012 decision 5); the threshold's editor holds the whole scale and nothing checks the order. A new option
    written `by` its step into the text's example gave 4 gaps, `stop` false and the option in `standing` (`decide-tree`
    run on the example with a `[[step]]` and an `[[option]]` appended).
  - **Two smoke runs**, `claude -p --tools "" --strict-mcp-config --append-system-prompt-file <SKILL.md>`, one turn each,
    on a made-up decision, told what the screen returned. (1) A yes/no whose `question` came back reworded ("week" to
    "weekend"), no tree file: it recorded the person's wording, not its own, said it would not write the yes as the answer
    to its "week" question, and put both wordings in the Evidence. (2) A tree file and a choose whose `answer` was a third
    option never sent: it appended the step, appended an `[[option]]` `by` that step with no cells (gaps left open), said a
    pick outside its list is still the pick and, at the final question, the Decision. In (2) it then suggested the
    working folder for the record: that is ADR 0024's finding 1, not this text.
  - **Not done.** The key was not pressed in a pane by a model: only the text was read by one, with the screen's reply
    told to it. "Still asks the same unknown" is a judgment the text leaves to the model and the smoke runs did not test (run 1
    had no tree file). The whole suite passed (465 tests, 136 s), `tests/test_skill.py` included: it reads the first
    `toml` block, which this edit did not touch.
  - **The pictures paragraph needs no clause for `e`.** Read in `f.sort_human_tui` (not edited): `action_edit` returns
    when the pictures are drawn, and its key line shows `e` only for a text pair, so an image sort's `out.txt` holds
    only paths the skill sent.
- After the screens were installed (2026-12-15, decision 19): `uv tool install --editable .` from the checkout built
  `decide` 0.1.0 and put six executables in `~/.local/bin`; `command -v` finds all six, and none was found before. Run
  from `/tmp` with a `PATH` of only `~/.local/bin:/usr/bin:/bin` (no checkout `.venv`), on a pty with a stand-in opener
  that runs its last argument in the same terminal (a throwaway script, not in the repo): `decide-open --away-after inf --
  decide-yesno in.txt --output answer.json`, then `y` after the screen's arm delay, exited 0 and wrote `"answer": "yes"`,
  so the screen was found in the pane from the caller's `PATH`. Without the delay the key was lost and the run waited
  (the arm delay, as `tests/test_opener.py` does). `decide-tree` and `decide-graph` on `tests/data/painters.toml` from
  `/tmp` printed the JSON and the outline. `decide-yesno` with no `--output` from a plain call exits 2 (usage), not 127.
  - **Not done.** No model was run on the changed text, in another project or elsewhere, and no real split helper opened a
    pane from there: the pane was the stand-in.
