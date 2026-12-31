# 0029: superpowers' brainstorming skill interviews for what to build and ends in a recommendation; it is not a way to decide together, and it taught one thing about our own skill

Date: 2026-12-31. Status: proposed; a desk evaluation from the skill's text, and one measurement of our own skill's size
in tokens (Evidence). The skill was not run. No skill text, code or test changed here. Follows ADR 0007 (the skill) and ADR 0024 and 0025 (the trials). TODO task: `evaluate: superpowers'
brainstorming skill`.

## Context

`brainstorming` is one of the 15 skills of `obra/superpowers` (MIT, a Claude Code plugin): "You MUST use this before any
creative work - creating features, building components, adding functionality, modifying behavior, or planning anything
new, in software or out of it". Read at upstream's `main` on 2026-12-31, where the last commit to touch it is the v7.1.0 release (`522986dabe`,
2026-12-12): `SKILL.md`
(355 lines, 17,707 bytes), `visual-companion.md` (14,188 bytes), `builder-check-prompt.md` (881 bytes) and five files in
`scripts/` for a local server.

The task text names no criterion. It is read here as two questions: **could decide-together use it, or be replaced by it**,
and **does it teach the skill anything**. Its job is to find out what a person wants built, and why, before Claude builds
it: a first message that plays the request back, one question at a time, two or three approaches with a recommendation, a
written design that the person approves (a hard gate: nothing is built before), then a plan. Decide-together's job is
the reverse: the person makes a choice, and Claude never states it.

## Decision

1. **Do not adopt it for deciding together, and do not wrap or copy it.** The two skills agree on how to ask and differ on
   who owns the answer, and every conflict below follows from that: in brainstorming Claude's judgment is the product (it
   builds what is agreed), in decide-together the person's is.

   | Brainstorming | Decide-together | Verdict |
   |---|---|---|
   | One question at a time, each built on the last answer | Rule 1 | same |
   | Dig into the project and the person's files first: "Never ask what the project or their context already answers" | Rule 3 | same; ours adds first-hand against commentary and the look-up that stays silent |
   | Ask only when the answer would change what gets built | "Name the answer that would change the choice; if none would, do not ask" | same test; where upstream then says "state your call and your reason as a proposal they can correct", rule 4 forbids it for an answer: a call carried forward unasked is answering for the person |
   | Open questions about why, with no example answers: "Options steer." | Closed screens; nothing asks why first | the reasoning is rule 2's; ours has no open first question (Revisit when) |
   | "Recommend one and say why"; "which you'd pick"; when the person did not ask for brainstorming it ends with "If I were designing this myself, I would..." | Rule 2: no recommendation until asked | **conflict, the core of it** |
   | "Process steps are always your calls": writing up, "where files go" | The place of the record is asked, since it may be published (ADR 0024 finding 1) | **conflict**: for a decision the place can be the whole privacy question |
   | Writes `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` and commits it by path | A record in the person's own decision log; "Commit nothing unless asked" | **conflict** on the default path and on the commit; the skill adds "Your human partner's preferences override both", so a line of instructions could redirect it |
   | Hard gate: nothing built until the person approves the design | Stopping: the person's last answer is the Decision; a cancel is not one | same shape; ours is stricter, Claude never says the decision |
   | A throwaway spike "to feel things out" | "Reversible and cheap to try": the smallest trial | same idea |
   | A browser tab with mockups (a local server, clicks recorded to a file) | Screens in a pane (ADR 0005), pictures through `f.sort_human` | not adoptable as is: a server and a tab where the contract is a terminal program and a JSON file |
   | Play back what was said in about 200-300 words: "Only what they said goes in as theirs" | One line after each answer: what it settled, in the person's terms | absent as a chunk; not needed so far (Revisit when) |
   | A fresh subagent reads the written design cold and returns the questions it would still need answered | None | no record has ever been written in a trial, so nothing to test it on (Revisit when) |

2. **One thing to act on, found by reading how upstream tunes it: our `SKILL.md` is too long to survive a compaction.**
   Upstream's v7.0.1 notes say Claude Code cuts a skill at 20,000 characters when it re-attaches it after a compaction,
   that one skill lost its fix-round limit that way, and that they moved text into `references/` files and added a test
   that fails at 20,000 bytes. The Claude Code docs say the same in tokens: after a compaction "the first 5,000 tokens of
   each" invoked skill are kept, so "put the most important instructions near the top". Ours is 21,106 bytes, and it is
   over on either count:
   - **By tokens (the docs), measured:** the file is 6,921 tokens, 3.05 bytes a token, so the first 5,000 end near byte
     15,250, line 184 of 261, inside "Asking: screens, or chat". Past it are 77 lines: the rest of the chat fallback, the
     cancel rule, the pictures paragraph, and all of "Stopping" (from byte 18,754) and "Ending: write the decision down"
     (from byte 19,362), which holds the check of ADR 0024 finding 1 on where a private record may go.
   - **By characters (upstream):** byte 20,000 falls inside "Ending", in its paragraph on where the record goes.

   **It happens in use:** trial 2's session was compacted twice during its interview (2026-12-19, 01:13 and 01:57 UTC).
   The interview never reached the stop or the record (ADR 0025), so whether the loss would have shown is unknown; the
   skill was longer then (26,408 bytes at the last commit before the trial, `18a2d81`). What no trial has done is
   finish: none has written a record (ADR 0024 and 0025), so the ending's text has not been tested at all, lost or not. One task is added for it: bring the stopping and
   ending rules inside the first 5,000 tokens by reordering the skill, or by moving the screens' detail to a file it
   reads when it needs it; which, and whether a line near the top that tells Claude to invoke the skill again after a
   compaction (the docs' own remedy for a person to apply) helps, is for that task. *Done 2026-12-31 (ADR 0007
   decision 28): the skill was reordered, not split (a split's file was never read in three runs), with a test, and a
   pointer paragraph that says to invoke the skill again if "Screen details" is missing; "Ending" now ends at byte
   14,450, 4,640 to 4,690 tokens.*

3. **An input to ADR 0024 finding 3** ("should I?" as a request for a view), which stays the author's to decide. Upstream
   met the same shape and splits on whether the person asked for the process: asked (by name, or "for a design
   discussion"), it stops at its question; not asked, it adds the design it would build. For decide-together "help me
   decide" is the asked case, which is the second reading of finding 3 (the text as it is). The not-asked branch ends in
   a recommendation, which rule 2 forbids, so only the split transfers and it does not settle the finding.

4. **No task for the other ideas** (an open why question, a playback, a cold read of the record, a red-flags table of
   thought against reality). None answers a fault a trial showed; they wait in Revisit when under "Plan iteratively".

## Alternatives

- **Install it beside decide-together and let the description pick.** Rejected: its description matches "I can't choose
  between two designs" as much as "help me decide", and when it fires it recommends. Which skill wins was not tested.
- **Port its question rules into decide-together.** Rejected: the rules that matter (one at a time, look first, ask when
  the answer would change the outcome) are already rules 1 and 3 and the "Choosing the next question" test.
- **Leave the size out and keep to the comparison.** Rejected: it is the one finding with a measurement and a primary
  source, and the part that can be lost holds the privacy check.

## Consequences

- Decide-together stays as it is; nothing here changes a screen, a test or ADR 0007.
- Upstream's own record is the strongest evidence on over-questioning, and it points where ours already stands. v7.0.1:
  "the new default questions got annoying fast and felt formulaic" (v7.0.0 had opened every session the same way);
  v7.0.2: filler questions 41 to 23 in blind-graded conversations; v7.1.0: asks why in 6 of 35 opening replies, down
  from 15 of 35, by saying what it understood when the request or the project makes the goal clear. All of it is on
  requests to build, not on choices. Ours was cut by use in the same direction: "No cheap filters first" came from the
  first trial (ADR 0024), and nine pair screens that moved nothing went out with the tree layer (ADR 0025, cut).
- Brainstorming was rebuilt in v7.0.0 and re-tuned in each of the next three releases (v7.0.1, 2026-10-21; v7.0.2,
  2026-11-03; v7.1.0, 2026-12-12). This comparison is of v7.1.0 and ages.

## Revisit when

- A trial where the person's reason for the decision never came up and a closed screen's answer was reworded with `e` or
  disowned: then an open first question about why, as upstream 7.0.2 asks it, and asked only when the person's words and
  the look-up leave it out, as 7.1.0 does.
- The first record is written (none has been, ADR 0025): have a fresh reader, with no access to the person, read it and
  say what it still could not answer, as upstream's builder check does with a design.
- A person says they lost track in a long interview: a playback of their own answers, none of Claude's.
- Both skills are installed in one setup: which one fires on a choice between two things to build, from a test and not
  from their descriptions.
- Upstream changes `brainstorming` again: reread `SKILL.md` before leaning on this comparison.

## Evidence

- Read 2026-12-31 through `gh api repos/obra/superpowers/contents/skills/brainstorming/...`: the three files above, the
  list of the other 14 skills, the release notes of v7.0.1, v7.0.2 and v7.1.0, and `git log` of `SKILL.md` for the
  release commits. Scratch copies in `/tmp`, not in the repo.
- The Claude Code docs, `https://code.claude.com/docs/en/skills.md`, section "Skill content lifecycle" and the
  troubleshooting line on a compacted conversation, fetched the same day.
- Our sizes, from `wc -c` and `grep -b '^## '` on `skills/decide-together/SKILL.md` (21,106 bytes, ASCII, so also 21,106
  characters): the headings' byte offsets are in decision 2, and `head -c 20000` ends inside the paragraph that begins
  "The record holds the person's own words", in its sentence on `git -C <folder> remote`.
- Our token count, from a scratch script in `/tmp` that is not kept: `claude -p` with hooks off and nothing saved, the
  file given with `--append-system-prompt-file`, model alias `sonnet` (Sonnet 5.5), the first request's input and cache
  tokens, two runs per variant (both runs of each gave the same total). Baseline (a one-line file) 23,568 tokens. Above
  it: the first 18,754 bytes 6,169; the first 19,362 bytes 6,353; the first 20,000 bytes 6,566; the whole file 6,921
  (3.04 to 3.05 bytes a token throughout). 5,000 tokens at 3.05 is byte 15,250. Another model may count differently, and
  the docs do not say how Claude Code counts.
- Trial 2's compactions: the session store's compaction records for that session, two, at the times in decision 2.
  Trial 1's were not looked up.
- Not done, and what limits the result: **no session ran with brainstorming**, so every claim about how it behaves is
  its text and its release notes; upstream's figures are its own scenario tests on build requests; no run showed what a
  compacted `decide-together` session does without its tail.
