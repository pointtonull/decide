# 0007: the decide-together skill: one question a turn, the person's own last word, a record at the end

Date: 2026-12-10. Status: first draft written and smoke-tested once; not yet tried on a real decision. Follows ADR 0001
(decision 4, the skill's rules) and ADR 0005 (the opener). TODO task: `skill: draft decide-together SKILL.md with one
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
discoverable by Claude Code`.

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
   (both 2026-12-13), 148 lines and 11.0 KB after the opener (decision 12), 180 lines and 13.7 KB after the pictures (decision 13). How it
   gets installed: decision 14.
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
   probabilities and scores.
5. **"Round" is read as**: ask one disconfirming question once the answers favour one option, as a concrete yes/no ("If
   X happened, would it still be acceptable?"), and again only if the favoured option changes. To be checked in use.
6. **The person says the decision, not Claude.** On stopping, Claude says that no further question would change the
   pick, without saying which side. The last screen is the pick among the options left (a yes/no when one is left), and
   that answer is the Decision. A cancel there is not a decision.
7. **The ending is an ADR in the person's own decision log** (its folder, next number and format); with none, Claude
   asks once where it goes and suggests `decisions/NNNN-slug.md` in the working folder. Sections: context, options,
   decision, consequences, revisit when, evidence. Evidence holds the questions and answers verbatim, the facts looked
   up and whether a recommendation was asked for and given. The reply shows the path and the Decision line; nothing is
   committed unless asked.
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
      installed, `uv run --project <checkout> decide-open -- ...` finds the screen in the pane too.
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

## Consequences

- The skill could not drive a screen on its own until the opener existed (it does since 2026-12-13, decision 12, once
  `DECIDE_SPLIT` is set). Without it, it asks in chat, or the person opens the pane. The trial on a real decision (its own task) runs in that state.
- A line between questions about what an answer settled is allowed, and it is a place where a lean can get in.
- No cap on the number of questions: the stopping test is the only brake.
- `decide-yesno`, `decide-choose` and `decide-bisect` are not on `PATH` on the author's machine (`command -v` finds
  nothing); the skill says they run through `uv run` in a checkout or installed.
- The link (decision 14) lives in the home folder, not in the repo: a new machine needs the one `ln -s` again. Linked
  from another project, the skill says `uv run --project <checkout>` and nothing in it says where the checkout is, so
  the screens run from there only if they are on `PATH` (Evidence: the run from `/tmp` found none and asked in chat).
  Putting them there is a task of its own.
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
- A recap line, a framing sentence or the order of options is seen to lean: tighten the rule or drop the line.
- ~~The opener exists: replace the "no opener ships with this skill" paragraph with its use.~~ Done 2026-12-13 (decision 12).
- The first real decision is run through `decide-open`: whether Claude reaches for it unprompted, uses `uv run --project`
  right, and falls back to chat on exit 3 as the text says. Not checked yet: no smoke run drove the new paragraph.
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
