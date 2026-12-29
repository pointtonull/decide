# 0001: a "decide together" skill driving small TUIs

Date: 2026-12-03. Status: direction accepted, details proposed. TODO task: "project: scaffold repo, CLAUDE.md, first
ADR, first push to GitHub".

## Context

The goal is a skill for making a decision with an AI that does not know the answer: it asks questions one at a time and
the person decides. Candidates checked on 2026-12-03, from their published source:

- `grill-me` (Matt Pocock's skills): asks the whole frontier of open questions in one numbered round and gives its own
  recommended answer to each. The decisions stay the user's, but it is not one question at a time and it is not blind.
- `thinking-partner` (mattnowdev): explicitly one question at a time and leaves the conclusion to the user, but it
  front-loads a choice of mental models, writes nothing down, and is about 75 KB of prompt. Only partly read.
- Claude Code's `AskUserQuestion`: choose one or several, yes/no. No ranking, no bisection, no way to edit the options.
- Council and devil's-advocate plugins end in a verdict; they do not decide with you.

The author already has `f.sort_human`, a pairwise ranking tool with a browser UI and a Textual TUI, a verdict cache and
a local HTTP server between them. It lives outside this repo.

## Decision

Build a skill, `decide-together`, that drives a small set of TUIs, and publish the repo early and often.

1. **Tools are plain CLIs**: options in (file or stdin), JSON out (`--output`). The skill opens each one in a terminal
   split and blocks until it exits, then reads the file. The tools never know about the split.
2. **Four screens**: rank (existing `f.sort_human`), yes/no (y, n, "depends"), choose (keys 1-9), bisect.
   Bisect has two modes, both built: *threshold* (narrow an ordered scale, "acceptable at X?", to find the point where
   the answer flips) and *halving* (successive elimination, "keep this half?").
3. **Every screen has an `[e]` key** that opens the options in `$EDITOR` and reloads them. For rank this restarts the
   sort on the edited list and relies on the verdict cache to replay unchanged pairs. Built and tested for the ranker
   on 2026-12-06: see ADR 0002. The other screens do not exist yet.
4. **The skill's rules** follow decision theory, applied qualitatively (no invented numbers). *(Amended 2026-12-29, ADR
   0028: "invented" does not mean "not exact". Numbers come progressively, from the person and from look-ups with their
   source, and are confirmed by the person, never made up by Claude. "Decision tree" here means SilverDecisions'
   model, with probabilities, payoffs and a roll-back.)*
   - classify the decision by reversibility first: a reversible one is tested, not researched;
   - ask the question with the highest P(changes the decision) x benefit / cost of answering;
   - eliminate with cheap questions before ranking;
   - ask one disconfirming question per round: "what would have to be true for this to be terrible?";
   - stop when the answer is on one side of the decision boundary;
   - look facts up instead of asking for them; the decisions are the person's;
   - no recommendation until asked; end by writing the decision as an ADR.
5. **Stack**: Python and Textual (already used by `f.sort_human_tui`), `pyproject.toml` with entry points, a test per
   screen using Textual's pilot.
6. **Publishing**: a private GitHub repo `pointtonull/decide`, pushed after each working step. The repo holds nothing
   personal; examples are made up.

## Consequences

- The simple screens overlap with `AskUserQuestion`; they earn their place through `[e]`, bisect and a look shared with
  the ranker.
- `f.sort_human` stays in `~/bin` for now. It carries task-list specifics (issue-tracker ids as the cache identity), so
  publishing it needs a scrub or an extracted engine. Both are separate decisions.
- Editing `~/bin/f.sort_human` has no git history behind it: back it up first.
- Blocking on a TUI means a tool call can wait on a person for minutes; long ones run as background calls.

## Revisit when

- `AskUserQuestion` gains editable options or ranking: drop the duplicate screens.
- The first real decision made with the skill shows that one question per turn is too slow: allow a short batch for
  independent filters.
- The `[e]` restart with cached verdicts re-asks pairs it should have replayed.

## Evidence

- `grill-me` and its `grilling` skill: https://github.com/mattpocock/skills (`skills/productivity/`), read 2026-12-03.
- `thinking-partner`: https://github.com/mattnowdev/thinking-partner, `skills/thinking-partner/SKILL.md`, read
  2026-12-03 through a subagent; the model catalogue was truncated, so its "150+ models" claim is unverified.
- Strategy notes behind the skill rules: value of information, decision boundaries, progressive elimination, reversibility
  (two-by-two of impact against reversibility), disconfirming evidence and rational metareasoning.
