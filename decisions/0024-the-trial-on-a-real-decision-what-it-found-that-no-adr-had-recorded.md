# 0024: the trial on a real decision: what it found that no ADR had recorded

Date: 2026-12-14. Status: proposed; records one trial and what each of its findings asks of the skill; no skill text, code
or test changed here. Follows ADR 0007 (the skill), ADR 0005 (the opener's wait) and ADR 0017 (the trial's decision
replayed as a tree, which says "No ADR records the trial itself yet"). TODO task: `skill: decide-together: record the
trial's own findings in an ADR (no rule for a private decision, 'give me options', 'should I?' as a request for a view,
the 10-minute Bash cap on a screen)`.

## Context

The skill was tried once on a real decision, on 2026-12-14 (the task `skill: try it on one real decision and record how
it went in an ADR`). **As in ADR 0017 the decision is the person's own and private, and this repo is public, so only its
shape is given**: a running cost of something the person owns went up, and they asked whether to replace it with
something cheaper to run, or keep it and wait for the cost to fall as it ages. Its record is a scratch log outside the
repo (in `/tmp`, so it may not outlive a reboot) and the session's transcript. Neither is copied here.

How the trial was run:

- **The skill was followed by reading `SKILL.md`**: it was not installed (decision 14 of ADR 0007 came later that day), so
  nothing triggered it. The person was asked to name a decision to run it on, which makes this a staged use, not the
  skill's own trigger ("help me decide").
- **`DECIDE_SPLIT` was unset.** The skill says never to guess one. The model said that the author's split helper fitted the
  opener's contract and asked; the person said to use it. So the split was supplied, not discovered, and passed on each
  call, since the shell keeps no variable between calls. The screens are not on `PATH` (ADR 0007's consequences), so each
  ran as `uv run --project . decide-open -- decide-<screen> ...`.
- **Six screens, one chat question, four web searches.** Four yes/no and two choose screens ran in a pane, and each
  exited 0 with the pane returning on the answer. One question (which replacements look right?) was asked in chat. The
  questions in order are ADR 0017's table, Q1 to Q7.
- **How it ended.** The last screen's pick was to replace the thing. The model then asked where the record of the
  decision should go, which was its one question of that turn. The person did not answer it: they said "this didn't
  work", and asked whether they had asked the wrong type of question. The model said no, and named five faults of its
  own run (below). The person's next message asked for the decision-tree tasks (ADR 0013 onward). **No Decision was
  written down, and the pick of the last screen is not taken as one**: the person disowned the run.

The five faults are the model's reading in its reply to that question. The person has not confirmed them. Where each went
since:

| Fault the model named | Where it went |
|---|---|
| The missing piece was a fact (a quote), not a preference | ADR 0017 decision 5 (a fact the person can fetch is a question, not a reason to stop); ADR 0021 and SKILL.md's "An errand" |
| The cheap, reversible step (get quotes) was passed over | The same errand; for a decision kept without a tree file, the skill's "smallest trial" is unchanged |
| The filter that could end the decision came after the questions about the replacement | ADR 0017 decision 6 found a yes to it would not have ended the decision on its own; ADR 0020, ADR 0021 and SKILL.md's "No cheap filters first" |
| "Looks" cannot be judged from a list of names | **Not covered**: ADR 0007 decision 13 is for options that are picture files, and these were names |
| "Should I?" asked for a view and got none | **Not covered**: finding 3 below |

## Decision

1. **The trial is recorded as unsuccessful**, and its pick as no Decision (Context). Nothing in the skill is taken to have
   passed or failed beyond what the findings below say.
2. **Four findings are not covered by any ADR or by the skill's text.** Each says what happened, the reading, and what the
   skill would say; the text is the follow-up task's, not this ADR's.

### Finding 1: a private decision has no home

**What happened.** The model saw that the working folder was this public repo and that the skill's Ending says "With no
log, ask once where it goes, suggesting `decisions/NNNN-slug.md` in the working folder", which would have published the
decision. It deviated from the text and suggested a personal notes folder instead. That deviation is the model's, not the
skill's.

**It is worse now than at the trial.** Since ADR 0007 decision 15 the skill starts a tree file "before the first
question", in the decision log's folder or `decisions/` of the working folder, and says so as a step with no question
before it. For a decision that needs a tree file, the person's own words reach the working folder on the first turn,
before the Ending's question could be asked. Decision 15 chose that place because "the file holds the person's words, so
it sits where the record does", which assumed the place is fit for them.

**Reading.** The skill never asks whether the decision may be written in the folder it is in, and the model had to infer
that this one was private (a personal matter, not a statement of the person's). Whether a decision is private is a
judgment, so it is asked (rule 3); whether the folder is a repository with a remote is a fact, so it is looked up.

**Proposed text.** Before the first file of a decision is written (the tree file included), and when the person has no
decision log of their own, ask once, in chat, where the tree file and the record go. Suggest the working folder only when
it is not a repository with a remote. The question is the first one of the interview, so the turn after it asks as usual.
*(2026-12-20: in the skill, ADR 0007 decision 26, which also asks when the log found is in a folder with a remote.)*

### Finding 2: "give me options" has no rule

**What happened.** Q2 asked, in chat, which replacements looked right. The person answered "I don't know, give me
options." The skill says new options come from the person (rule 2) and is silent on a person who hands the generating back.
The model looked options up (rule 3): one web search for what review sites name as rivals, nine of them, in alphabetical
order, with "none of these" last, and said the list was unranked and unchecked against the running cost. Rules 1 to 4
held, and it did not work:

- **The sample decided what was on offer.** Rule 2 says not to lean, and which nine appear is a lean the skill cannot avoid
  while it picks the sample. Two of them cost more to run than the thing being replaced.
- **The person's stated goal was not on the screen.** The decision began with a cost that went up, and the screen asked
  about how the replacements look, which was the person's note on Q1. The pick was not shown by the next look-up to
  be cheaper to run, and to Q6 ("would you still swap if its running cost were the same?") the answer was no.
- **A name stands for how a thing looks**, which is ADR 0007 decision 13's reason for pictures, and the rule there is
  for files.

**Proposed text.** When the person asks for options, they are a look-up: search by every criterion the person has given,
the one that started the decision first; say which criteria and which source; say it is a sample and its size; rule 2's
order, with "none of these" last. A candidate the look-up shows failing a criterion the person gave is left out and said
so ("left out: X, whose running cost is higher than now"), since an option known to fail a stated goal costs a turn and
buys nothing. A candidate the look-up cannot judge stays.

### Finding 3: "should I?" as a request for a view

**What happened.** The person's opening words were "should I ...? Or will it ...?" The skill withholds a view until asked
(rule 2) and runs the interview. The model's reading afterwards: "Should I?" asks what the model would do, and the skill
turned it into a quiz. The person did not say that; they said it didn't work.

**Three readings, none settled here.**

- **Every "should I?" asks for a view.** Then rule 2 is broken on turn 1 of most decisions, which are worded "should I".
  The view rule asks for reasons "that come from their own answers", and on turn 1 there are none. It also defeats what
  ADR 0001 built the skill for: the person making the call.
- **None does** (the text as it is). A person who wants a view says so ("what would you pick?"), and the skill answers
  then. The trial's person did not say it.
- **Ask once, at the start**, whether they want a view first or the questions first. It costs a turn on every decision,
  and the wording of the question can lean.

The trial itself weighs on the first two: it was staged (the person was asked for a decision to run the skill on), and
"should I?" is not among the words that trigger the skill, which are "help me decide", "I can't choose between ...".
A person who asks "should I?" in a session without the skill gets an answer from the model as usual. So the finding may
say as much about the staging as about the text. **This one is the author's to decide**, and no task is added until they
do.

### Finding 4: a screen outlives the Bash cap, and the chat does not say it is open

**What happened.** The skill says to use the longest Bash timeout, and if the call moves to the background, to wait for
its notice. The trial did exactly that. Q1 opened at about 01:56; the Bash call hit its 10-minute cap at 02:06 and moved
to the background; the model's first chat text saying that a pane was waiting came then; the person answered at 02:09, the
notice came, and the model read `answer.json` and opened no second pane. Every later screen was answered in 20 seconds to
2 minutes. ADR 0005 saw the same cap on a form, on 2026-12-07 (a form left open past it, the answer arriving later as a
notification), so the wait itself works as the skill says.

**Reading.** The first screen took about 13 minutes to answer and the rest about a minute each. **The cause is not known.**
The facts, from the transcript and the code:
- The person typed at 01:55:06 and the pane opened about a minute later. `decide-open` opens no pane when the keyboard has
  been idle 300 s or more (exit 3), and Q1 exited 0, so they were at the keyboard when it opened.
- The pane opened beside the session, in view, and Claude Code shows a running Bash call with its description while it
  waits. Neither is a reason to think they did not see it.
- The transcript holds no chat text between opening the pane and the cap, so nothing in the chat said what the screen
  asked or that it waited. That does not say what the person saw on screen.
- A first question about what they value may simply take longer than a later one.

So the delay may be the question and not the wait. The one line in chat is kept as a cheap habit, like the picture
paragraph's "say the criterion in one neutral line just before it", not as the fix for a cause shown here.

**Proposed text.** One line in chat before a screen opens, saying a screen is opening in a pane and what it asks, then the
call. It costs a line and the trial gives no proof that it changes anything. An alternative is not tried here: run the screen as a background call from the start, so the reply ends with the
screen open and the notice brings the answer, which would never meet the cap. It changes how the skill waits, which
needs its own check.

3. **Follow-up tasks are added for findings 1, 2 and 4**, one `s.todo add --sorted` call; finding 3 waits for the author.
4. **Four other things the trial showed are noted and left**, since nothing yet shows them repeating (plan iteratively):
   - Q3 put a threshold and a pick in one question ("which look right to you? if more than one, the one you like most"),
     the second half as context text, where the skill allows facts only.
   - The last pick names no replacement and no first step, so the Decision's "what they do first" was never asked: the
     turn went to where the record goes, and the skill allows one question per turn.
   - "Looks" judged from names (the table above): picture options are covered only when they are files.
   - Collisions with the author's own setup, which are not the skill's and so not findings: a footer that comes after the
     question (rule 1 puts the question last), opening words that end in "?" (which the author's global rules read as a
     question to answer), and a hook that sends a question tool's call to a form.

## Alternatives

- **Write the skill text now.** Rejected: ADR 0017 handled its own gaps as tasks, and finding 3 is not mine to settle. The
  skill's text changes go through ADR 0007's amendments, one task each.
- **Put the findings in ADR 0007's Evidence.** Rejected: that ADR is the skill's design, and these are what a use showed.
  ADR 0007 gets a pointer where a finding changes a revisit line (below).
- **Record the trial with the decision's details.** Rejected, as in ADR 0017: the repo is public.

## Consequences

- The skill is now known to fail a person who hands back the generating of options, and to put a private decision's words in
  a public folder by default, once a tree file is kept. Until the tasks are done, a session using it on a private decision
  should be told so.
- The trial answers part of ADR 0007's revisit line "the first real decision is run through `decide-open`": the model
  used it when told the split, passed the folder to `uv run --project` right and got exit 0 six times. **Not answered:**
  whether it reaches for `decide-open` unprompted (it was told) and the fall back to chat on exit 3 (never reached).
- A person's first-turn "should I?" has no settled reading, so the same words can get a quiz or a view depending on who
  reads the skill. That stays until the author decides.
- The trial's decision never got a record. The task `skill: try it on one real decision and record how it went in an
  ADR` is marked done in the list; this ADR is what it asked for, late.

## Revisit when

- The author decides finding 3: a task for the skill's text, and ADR 0007 gets a decision for it.
- The three tasks are done: run a second real decision, private, with the options handed back, and read whether the
  tree file and the record stayed out of the public folder and whether the list matched the person's goal.
- A person is seen to miss an open pane, or a long first answer is traced to the wait and not to the question: run the
  screen as a background call from the start.
- A second trial: whether "should I?" comes up again, and whether the person wanted a view each time.
- The skill is triggered by the person's own words, not staged: whether the findings that hang on the staging (3 and the
  first ten minutes of 4) stand.

## Evidence

- The trial's scratch log (the turns, each question, answer and exit code verbatim, the look-ups with their sources) and
  the session's transcript were read. Neither is in the repo. The table of questions is ADR 0017's, which read the same
  log.
- The times in finding 4 are the transcript's: the tool call that opened Q1 at 01:56, the result of the capped call and
  the first chat text at 02:06, the notice at 02:09, and the five later screens' answers 20 seconds to 2 minutes after
  each opened. The count of six screens, four web searches and six exits of 0 is the log's.
- Checked against the skill: rule 2 and the paragraph on a request for a pick; "Ending: write the decision down" (the
  suggestion of the working folder); "The tree file" (where it is kept, started before the first question); the pictures
  paragraph (its own one-line criterion); the screens paragraph (the longest Bash timeout, the notice).
- Not done, and what limits the result: **one decision, one person, staged.** The model's post-mortem was read before
  this was written, so the findings lean on it where the person said less. The reading of finding 4 is from timestamps,
  not asked of the person. No finding was tried: the three proposed texts were not written into the skill or run. A
  search of this ADR for the decision's own details (the thing, its maker, the supplier, the figures) found none.
