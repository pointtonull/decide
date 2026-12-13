# 0007: the decide-together skill: one question a turn, the person's own last word, a record at the end

Date: 2026-12-10. Status: first draft written and smoke-tested once; not yet tried on a real decision. Follows ADR 0001
(decision 4, the skill's rules) and ADR 0005 (the opener). TODO task: `skill: draft decide-together SKILL.md with one
question per turn, no recommendation until asked, ends with an ADR`. Amended 2026-12-13: `decide-bisect`, halving mode
(ADR 0008), is among the screens the skill names (decisions 8 and 10); TODO task: `skill: SKILL.md and ADR 0007: name
decide-bisect (halving, ADR 0008) among the screens the skill can drive`. Amended again 2026-12-13: its threshold mode
(ADR 0009) is named too (decision 11); TODO task: `skill: SKILL.md and ADR 0007: name decide-bisect --mode threshold
(ADR 0009) for 'acceptable at X?' on a scale ordered from yes to no`.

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
   120 lines and 7.7 KB after the halving mode of bisect was added, 139 lines and 9.9 KB after its threshold mode
   (both 2026-12-13). How it gets installed is not decided here.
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
   question) and says they need a pane of their own. It does not say how to open one: that is the opener task. Without
   a pane, or on exit 3, Claude asks the same question in chat under the same rules. A cancel (exit 1) is followed by
   one chat question: skip, reword or stop. Rank is not mentioned, since it is not a published tool. (Bisect was left
   out at first for the same reason; its halving mode is decision 10 and its threshold mode, ADR 0009, decision 11.)
9. **Nothing personal in it**: the skill is published with the repo, so no tool or path of the author's is named.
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

## Consequences

- The skill cannot drive a screen on its own until the opener exists. Until then it asks in chat, or the person opens
  the pane. The trial on a real decision (its own task) runs in that state.
- A line between questions about what an answer settled is allowed, and it is a place where a lean can get in.
- No cap on the number of questions: the stopping test is the only brake.
- `decide-yesno` and `decide-choose` are not on `PATH` on the author's machine (`command -v` finds nothing); the skill
  says they run through `uv run` in a checkout or installed.

## Revisit when

- The first real decision is made with it: ADR 0001's point (one question per turn too slow: allow a short batch for
  independent filters) and the reading of "round" in decision 5.
- A recap line, a framing sentence or the order of options is seen to lean: tighten the rule or drop the line.
- The opener exists: replace the "no opener ships with this skill" paragraph with its use.
- Rank or bisect is built and published: a row each in the table of screens.
- Claude Code's `AskUserQuestion` stops marking options as recommended: the override in decision 3 can go.

## Evidence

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
