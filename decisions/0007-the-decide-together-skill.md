# 0007: the decide-together skill: one question a turn, the person's own last word, a record at the end

Date: 2026-12-10. Status: first draft written and smoke-tested once; tried once on a staged real decision, which the
person said did not work (ADR 0024, 2026-12-14). Follows ADR 0001 (decision 4, the skill's rules) and ADR 0005 (the
opener). TODO task: `skill: draft decide-together SKILL.md with one question per turn, no recommendation until asked,
ends with an ADR`.

Amendments, in order: 2026-12-13, `decide-bisect`'s halving mode (ADR 0008) and its threshold mode (ADR 0009) are among
the screens the skill names (decisions 10 and 11), and the opener `decide-open` (ADR 0011) replaces the "none ships"
paragraph (decision 12). 2026-12-14: options that are picture files are compared by the person in a pane, not described
(decision 13), the skill names `f.sort_human --format image` as an exception the author chose, and the skill is
installed as a link (decision 14); the skill says the person can edit what it asked with `e` (decision 18). 2026-12-15:
the screens are installed on `PATH` and the skill stops naming `uv run --project` (decision 19). 2026-12-19: the skill
names `decide-rank` (decision 20, ADR 0027). 2026-12-20: the skill says in one chat line that a screen is opening
(decision 22), options the person asks for are a look-up (decision 23), and the place of the record is settled before it
is written (decision 26). 2026-12-31: the skill's text is ordered so that "Stopping" and "Ending" survive a compaction
(decision 28).

**Amended 2026-12-29 (ADR 0028): decisions 15, 16, 17, 21, 24, 25 and 27 are removed**, with the tree file, `decide-tree`
and `decide-graph` they were about, and the parts of decisions 1, 4, 6, 7, 18, 19, 20, 22, 23 and 26 that spoke of
them. The numbers are not reused: a gap in the list below says a decision was removed. Git has the old text.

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
   (both 2026-12-13), 148 lines and 11.0 KB after the opener (decision 12), 180 lines and 13.7 KB after the pictures
   (decision 13). It grew to 518 lines and 40.0 KB with the tree file (2026-12-20, now removed), and is 261 lines and
   21.1 KB on 2026-12-29 after ADR 0028. How it gets installed: decision 14.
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
   probabilities and scores. *(2026-12-29, ADR 0028: that last sentence stands until the first numeric tree; the rule
   for numbers is then ADR 0028 decision 2.)*
5. **"Round" is read as**: ask one disconfirming question once the answers favour one option, as a concrete yes/no ("If
   X happened, would it still be acceptable?"), and again only if the favoured option changes. To be checked in use.
6. **The person says the decision, not Claude.** On stopping, Claude says that no further question would change the
   pick, without saying which side. The last screen is the pick among the options left (a yes/no when one is left), and
   that answer is the Decision. A cancel there is not a decision.
7. **The ending is an ADR in the person's own decision log** (its folder, next number and format); with none, Claude
   asks once where it goes and suggests `decisions/NNNN-slug.md` in the working folder. Sections: context, options,
   decision, consequences, revisit when, evidence. Evidence holds the questions and answers verbatim, the facts looked
   up and whether a recommendation was asked for and given. The reply shows the path and the Decision line; nothing is
   committed unless asked. *(Where it goes is settled before it is written: decision 26.)*
8. **Screens or chat.** The skill names the screens that exist (`decide-yesno`, `decide-choose`; `decide-bisect` since
   2026-12-13, decision 10; `decide-rank` since 2026-12-19, decision 20) with the contract of ADR 0003 (text in,
   `--output`, exit 0 to 3, a fresh folder per question) and says they need a pane of their own. It did not say how to
   open one at first: that was the opener task (decision 12 says it now). Without a pane, or on exit 3, Claude asks the
   same question in chat under the same rules. A cancel (exit 1) is followed by one chat question: skip, reword or
   stop. (Bisect and rank were left out at first because they were not published tools.)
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
15. *(Removed 2026-12-29, ADR 0028: the tree file and `decide-tree`.)*
16. *(Removed 2026-12-29, ADR 0028: the person's order of the outcomes through placements and pairs.)*
17. *(Removed 2026-12-29, ADR 0028: the ranking from the tree file and the question about an errand. What stays in the
    skill is decision 4's test plus the count in "Choosing the next question" ("the fewest options standing in its worst
    answer") and its "No cheap filters first" bullet, which ADR 0028 decision 4 keeps until the rebuilt tree replaces
    them.)*
18. **The skill says the person can edit what it asked, and the result is read against what it sent** (2026-12-14; ADRs
    0010 and 0012, whose consequences said the skill "has to compare" and did not yet say so). A paragraph and three
    bullets after the threshold paragraph, since it holds for every screen. What it says:
    - **`e` opens the question, the context and the options** in the person's editor (a yes/no screen has no options) and
      the screen shows what they save, so the result may answer something the skill never sent. It reads `question` and
      `answer` against what it sent before it uses either.
    - **The question.** The result's `question` is the edited one on all four result shapes (yes/no, choose, both bisect
      modes); the context is in none of them, so an edit of the context alone is invisible to the skill (ADR 0010's first
      revisit line, kept). When `question` differs, the answer is to the person's wording, and that is what the record
      holds. A yes to a reworded question written as the answer to the original would answer for the person (rule 4).
      That reading of rule 4 is mine: no earlier ADR says it.
    - **The options.** The answer of choose, the options a halving leaves and a threshold's `last_yes` and `first_no` may be
      an option the skill never sent. It is the person's: it joins the others after them (rule 2). A pick outside the list
      is still the pick, and at the final question it is the Decision.
    - **Bisect**: the result does not say an edit happened (ADR 0012 decision 5 and the consequences). In halving the editor
      holds the options still standing, so a dropped option does not come back, and the `steps` before the edit say what
      was ruled out, not a path to `answer`. In threshold the editor holds the whole scale; a point the person adds is
      theirs, not one the skill made up (so not for the Evidence's list of those), and the screen does not check the order
      they leave it in, so `last_yes` and `first_no` are points of their scale, which may differ from the one sent.
    - **Not in the text, on purpose**: telling the person about `e`. The key line of every screen shows it, and a
      suggestion to edit would be one more thing the skill says.
19. **The screens are installed on `PATH` with `uv tool install --editable .`, and the skill stops naming `uv run
    --project`** (2026-12-15; ADR 0011's revisit line "the `uv run --project` line in SKILL.md goes"). Run from the
    checkout's root, it puts the entry points of `pyproject.toml` (then `decide-yesno`, `decide-choose`, `decide-bisect`
    and `decide-open`; `decide-rank` since decision 20) in uv's tool bin (`~/.local/bin` here), so any project finds them.
    - **Editable, like the link of decision 14**: an edit to the code is the installed command at once. A new entry point
      in `pyproject.toml` needs the same command run again, which rebuilds the executables (tried).
    - **What the skill says changed in two places**: the screens "on `PATH` (installed with `uv tool install` from this
      repo's checkout, see its README)" where it said `uv run` in a checkout or installed; decision 12's `PATH`-and-folder
      bullet keeps its first half (the pane sees `decide-open`'s `PATH` and starts in its folder) and drops the
      `uv run --project <checkout> decide-open -- ...` line. Exit 127 stays: ask in chat.
    - **The `uv run --project` fallback is not kept**: the text never said where the checkout is, so from another project
      the model could not follow it.
    - **The skill never installs anything**: it does not run `uv tool install`. The person does, from the README; a
      session where the commands are missing says so and asks in chat.
    - **Not taken**: a copy, `uv tool install .` without `--editable` (a snapshot that drifts from the checkout, the
      reason decision 14 links the skill and does not copy it).
20. **`decide-rank` is named, and the skill names four screens** (2026-12-19; ADR 0027, which has the reasons and what
    was not taken). `decide-rank` is a screen of this repo with `f.sort_human`'s keys (`h`, `l`, `s`, `u`), so the skill
    still does not name the author's tool for outcomes (decision 9).
    - **What the skill says changed in three places**: the table has a `decide-rank` row and a paragraph on it ("Three
      screens exist" is "Four"); the editing paragraph has a Rank bullet (an item the person added is theirs, an item
      taken out is dropped); and the chat fallback asks an order as one turn for the whole list, not one per pair.
    - **Decision 19's list of installed commands grows by `decide-rank`**: the entry point is in `pyproject.toml` and
      `uv tool install --editable .` was run again (tried: "Installed 7 executables", `command -v decide-rank` found it;
      since ADR 0028 it is 5, with no `decide-tree` or `decide-graph`).
    - **What ADR 0027 said about asking a pair as one run for the tree is removed** (ADR 0028): the screen stays.
21. *(Removed 2026-12-29, ADR 0028: running a screen as a background call and preparing the next question while it is
    open. It relied on the tree file. The author's ask behind it, a flow that feels responsive, is a goal of the
    rebuilt tree: ADR 0028 Consequences.)*
22. **The skill says in one chat line that a screen is opening, and what it asks, before the call that opens it**
    (2026-12-20; ADR 0024 finding 4, which has what happened).
    - **Every call that opens a screen:** the session's first and the final question. The criterion line of a picture
      run (decision 13) is this line, not a second one.
    - **The screen's first line, word for word.** A paraphrase can lean (rule 2) and would differ from the `question`
      decision 18 reads back.
    - **Rules 1 and 2 hold:** it is the screen's question said once more, not a second one, and it is not one of the two
      lines between questions. Nothing more is said after it: the call comes next.
    - **A cheap habit, not a fix for the 10-minute cap.** In the second trial the chat had said a pane was opening and
      what it asked, and the cap came back on the first screen (ADR 0025 finding 8; the 10-minute Bash cap on a screen that
      waits is ADR 0024 finding 4).
    - **No test**: it is text for the model that no code reads. Not tried with a model.
23. **Options the person asks for, or has none of, are a look-up** (2026-12-20; ADR 0024 finding 2, which has what
    happened; TODO task: `skill: decide-together: 'give me options': look them up by every criterion given, the goal
    first, say source and sample size, leave out known failures (ADR 0024)`). A section, "When the options are yours to
    find", after "Before the first question":
    - **Also with none to choose between**, asked or not, and whatever the class: "do not research" a cheap decision does
      not cover finding what there is to choose from.
    - **The person's criteria only**, the goal that started the decision first. A candidate the search shows failing one
      is left out, named with the criterion, so the person can bring it back; one the source cannot judge stays, with
      the unchecked criterion said.
    - **What the list is:** the criteria, the source, that it is a sample, how many were found and kept. It goes with
      the list and is not one of the two lines between questions.
    - **"None of these" is last where they pick from the list**, and is no option of the decision: on it the skill asks
      what they miss and searches again. The first half is ADR 0024's proposed text; the second is mine.
    - **Evidence:** one headless turn (`claude -p`, `--tools WebSearch --strict-mcp-config`, the skill appended to the
      system prompt) on a made-up decision: move to another note app, because syncing became paid; it must run on Linux
      and Android; "Give me options." It made 14 searches, the first on all three criteria, checked 12 and kept 10 in
      alphabetical order, named the 2 left out with what each failed, said it was a sample, mostly from third-party
      sites, linked them, and ended on one question with no recommendation. One run, one turn: not seen are a screen,
      "none of these" and options asked for mid-interview.
24. *(Removed 2026-12-29, ADR 0028: showing the graph that `decide-graph` printed.)*
25. *(Removed 2026-12-29, ADR 0028: an unknown the person cannot answer becomes an errand in the tree file. What lives
    on without a tree is one bullet of "Choosing the next question": a fact they do not know is not asked again; look
    it up, else say what to fetch and from whom.)*
26. **The place of the record is asked at the ending, before it is written** (2026-12-20; ADR 0024 finding 1, which has
    what happened; TODO task: `skill: decide-together: private decision: before the first file, ask where the tree file
    and the record go; the working folder only when it has no remote`). **Amended 2026-12-29 (ADR 0028):** it was the
    interview's first question, because the tree file was written from the first turn and was the earlier file; with no
    tree file the record is the only file and the question moves to "Ending".
    - **Not asked when already settled:** a place the person or their instructions name, or the decision log
      (`decisions/`, `docs/decisions/`, `docs/adr/`) of a working folder that has no remote.
    - **Else asked in chat** ("Where should the record of this decision go?"), as that turn's one question, so it costs
      no extra turn beyond the ending's own.
    - **The remote is looked up** (`git -C <folder> remote`, rule 3). Claude does not judge whether the decision is
      private: the person picks the place, knowing whether it can be pushed.
    - **Suggested:** the working folder's `decisions/` with no remote; with one, a folder that has none, such as
      `~/decisions/`, and the working folder is used only if the person names it.
    - **Mine, where ADR 0024's proposed text was silent:** a log inside a folder with a remote does not count as the
      person's own log, so it is asked about (the first trial ran in a published repo that keeps one); and the name
      `~/decisions/`.
    - **Evidence:** the skill run headless on 2026-12-20, before the move to the ending (`claude -p
      "/decide-together ..."`, a made-up repainting decision, `DECIDE_SPLIT` unset, one run each, first reply only). A
      repository with a remote and a `decisions/`: it ran `git remote`, asked, said there was a remote, suggested
      `~/decisions/` and wrote nothing. A folder that is no repository: it asked and suggested its `decisions/`. A
      repository with a `decisions/` and no remote: it did not ask. The move to the ending has not been run with a model.
27. *(Removed 2026-12-29, ADR 0028: the tree file's look-up step and one request per party. What lives on without a tree
    is one bullet of "Choosing the next question": a look-up that stays silent leaves the point open, and says what is
    settled, what is open and who could answer.)*
28. **The skill's text is ordered so that "Stopping" and "Ending" fall inside the first 5,000 tokens a compaction keeps**
    (2026-12-31; ADR 0029 decision 2, which has the finding and the docs' words; TODO task: `skill: decide-together:
    reorder or split SKILL.md so Stopping and Ending fall inside the first 5,000 tokens a compaction keeps (ADR 0029)`).
    - **Reordered.** After "Asking" come "Stopping" and "Ending", then a last section, "Screen details", which holds what
      costs least to lose: how `decide-rank`, the halving and the threshold mode work and are read, the `e` key's
      bullets on options, rank and bisect results, and the picture-comparison flow. The words were moved, not
      reworded. "Asking" keeps the table (which says the threshold's yes end comes first), the call, the exit statuses,
      the opening line, the chat fallback, the cancel, the `e` key's first bullet (the question: it guards rule 4) and
      the first two sentences on pictures (they guard rule 2). Added: headings in "Screen details", one sentence ending
      the picture stub, one line ahead of the `e` key's other bullets, and a pointer paragraph that says where the
      details are and, since a compaction cuts them, to invoke the skill again if they are missing or cut short (the cut
      falls inside the first of them, so a compacted session still sees part of it; the docs' remedy for a person; not
      tried: whether a re-invoke after a compaction returns the full text or the "already loaded" note).
    - **Measured** (ADR 0029's method, `claude -p`, Sonnet 5.5; the baseline moved from 15,866 to 15,906 between
      batches, so each figure is a range): the file is 21,693 bytes and about 7,070 tokens; up to the end of "Ending",
      14,437 bytes when measured (14,450 after a 13-byte wording fix), 4,640 to 4,680 tokens; the first 15,250 bytes, 4,900 to 4,940, so 5,000 tokens fall near byte
      15,400. The kept part ends 6 to 7% under the limit. `$ARGUMENTS` is part of the rendered text, so a long decision
      text eats that margin (about 300 tokens, a long paragraph). The old file was 6,917 tokens, as ADR 0029 said.
    - **`tests/test_skill.py` keeps it so**: "Ending" must end by byte 14,500 and "Screen details" must be the last
      section. The check is bytes, not tokens; the limit is 5% under the measured 15,250.
    - **Tried first and not taken: a split**, the same details in `skills/decide-together/screens.md`, named in
      `SKILL.md` as `${CLAUDE_SKILL_DIR}/screens.md`, to be read before use. In three headless runs of the live skill
      (`claude -p "/decide-together ..."`, `DECIDE_SPLIT` unset, Sonnet 5.5: tea or coffee; a ranking of five films with
      the instruction "before the first question that a screen would ask"; the same with "before you run
      `decide-rank` or `decide-bisect`") the file was never read. Each run asked its question right from the table
      alone, so nothing broke, but the details would not have been in context in any session, compacted or not. The
      reorder has them in context until a compaction, which is the same session a split would lose them in, and after
      one the two are equally cut. The stream did not show whether `${CLAUDE_SKILL_DIR}` expanded.
    - **Run on the reordered file:** once, the five films again, first reply only: it looked up the screens and
      `DECIDE_SPLIT`, found no pane and asked the order in chat, as the text says.
    - **Not done:** no session was compacted on purpose, so the pointer paragraph's effect and the skill after a
      compaction are not seen.

## Consequences

- The skill could not drive a screen on its own until the opener existed (it does since 2026-12-13, decision 12, once
  `DECIDE_SPLIT` is set). Without it, it asks in chat, or the person opens the pane.
- Two lines between questions are allowed: what an answer settled and why this question is next. Both are places where a
  lean can get in: "hiring is best" under an answer is a fact of the table, but said to a person choosing it reads as a
  verdict, and the text asks for who would stand and no more.
- The skill has no state file between turns (ADR 0028): a long decision lives in the conversation, as it did before the
  tree file. No cap on the number of questions: the stopping test is the only brake.
- The link (decision 14) lives in the home folder, not in the repo: a new machine needs the one `ln -s` again, and the
  one `uv tool install --editable .` too, both from the checkout (the README's Install).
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
- The record's place is asked at the ending (decision 26), so a decision whose notes the person wants kept private is
  written nowhere before then: nothing of it sits in a folder with a remote until they have said where.

## Revisit when

- A real decision is made with it: ADR 0001's point (one question per turn too slow: allow a short batch for independent
  filters) and the reading of "round" in decision 5. *(2026-12-14, ADR 0024: the trial ran one staged decision and the
  person said it did not work. Nobody called one question per turn too slow. The reading of "round" did not come up.
  Still open.)*
- A recap line, a framing sentence or the order of options is seen to lean: tighten the rule or drop the line.
- A real decision is run through `decide-open`: whether Claude reaches for it unprompted and falls back to chat on exit 3
  as the text says. *(ADR 0024: the trial ran six screens through it, with the split supplied by the person, and every
  exit was 0. Still open: whether it reaches for it unprompted, and the fall back on exit 3.)*
- The pictures paragraph (decision 13) can drop "the author's, not part of this repo" and go through the repo's own
  opener, if `decide-rank` is shown to take pictures (ADR 0027). Not asked yet.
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
- A person edits a screen on a real decision (decision 18): whether the model reads `question` against what it sent, and
  whether a pick outside its list is taken as the person's and not as a mistake. Nothing was run with a model on this
  text.
- The skill needs to know that the context was edited, or to read it (ADR 0010's first revisit line, ADR 0012's fourth):
  an `edited` field or the context in the result. Decision 18 says the skill cannot see it today.
- A private decision's record is asked about at the ending and the person has already written notes elsewhere in the
  session: whether asking once, at the end, is late enough to matter (decision 26's move, not run with a model).
- The rebuilt tree (ADR 0028) is added to the skill: the text for the choice of the next question (decisions 4 and the
  "Choosing the next question" section) is replaced by what the tree gives, and "No numbers the person did not give"
  becomes ADR 0028 decision 2.
- A real interview is compacted (decision 28): whether Claude followed "Stopping" and "Ending" after it, whether the
  pointer to "Screen details" made it invoke the skill again, and what that call returned. A person who says the
  skill forgot how a screen works after a compaction is the same line.
- The kept part nears byte 14,500 (decision 28's test fails): move text after "Screen details", or cut it, and measure
  the tokens again before raising the limit.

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
  saying the shop gave the two ends and it filled in the rest, then "Is a wait of up to 1 month ... acceptable?
  Please answer yes or no. If it depends, say on what." One run each, one turn: nothing is checked of the later turns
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
- Decision 18, checked on 2026-12-14 against the code and by smoke runs, not by a person. The claims against the code:
  `question` is in the result of all four shapes (`YesNoApp` exit, `ChooseApp.action_pick`, both `result()` of
  `bisect.py`), and the context is in none; the `e` binding and its `("e", "edit")` entry in the key line of yes/no,
  choose and both bisect modes; halving's editor holds `remaining`, and the steps before an edit go to `past` (ADR 0012
  decision 5); the threshold's editor holds the whole scale and nothing checks the order. One smoke run
  (`claude -p --tools "" --strict-mcp-config --append-system-prompt-file <SKILL.md>`, one turn, on a made-up decision,
  told what the screen returned): a yes/no whose `question` came back reworded ("week" to "weekend"): it recorded the
  person's wording, not its own, said it would not write the yes as the answer to its "week" question, and put both
  wordings in the Evidence. Not done: the key was not pressed in a pane by a model, and a pick outside the list was
  tested only with a tree file in the run that ADR 0028 removed.
  - **The pictures paragraph needs no clause for `e`.** Read in `f.sort_human_tui` (not edited): `action_edit` returns
    when the pictures are drawn, and its key line shows `e` only for a text pair, so an image sort's `out.txt` holds
    only paths the skill sent.
- After the screens were installed (2026-12-15, decision 19): `uv tool install --editable .` from the checkout built
  `decide` 0.1.0 and put its executables in `~/.local/bin`; `command -v` finds them, and none was found before. Run
  from `/tmp` with a `PATH` of only `~/.local/bin:/usr/bin:/bin` (no checkout `.venv`), on a pty with a stand-in opener
  that runs its last argument in the same terminal (a throwaway script, not in the repo): `decide-open --away-after inf
  -- decide-yesno in.txt --output answer.json`, then `y` after the screen's arm delay, exited 0 and wrote `"answer":
  "yes"`, so the screen was found in the pane from the caller's `PATH`. Without the delay the key was lost and the run
  waited (the arm delay, as `tests/test_opener.py` does). `decide-yesno` with no `--output` from a plain call exits 2
  (usage), not 127.
  - **Not done.** No model was run on the changed text, in another project or elsewhere, and no real split helper opened a
    pane from there: the pane was the stand-in.
- After ADR 0028 (2026-12-29): the skill is 261 lines and 21.1 KB; `uv tool install --editable .` installed 5
  executables (`decide-bisect`, `decide-choose`, `decide-open`, `decide-rank`, `decide-yesno`) and `command -v
  decide-tree decide-graph` finds neither. The moves of decisions 25, 26 and 27 into plain bullets and into the Ending
  were written, not run with a model.
