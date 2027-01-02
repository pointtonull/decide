---
Project: Decide
---

# Current

- [x] tree: roll-back: Python call: run rollback/dist/rollback.cjs from decide, return its result as Fractions, tell the failures apart by exit code (ADR 0032)
- [x] tree: roll-back: Node missing, not starting or bundle not built: say so and what to run, and put the build step in the install docs (ADR 0030)
- [x] run experiment with the decide-together skill on one real decision: "best course of action for me to stay legally in UK now that I am not longer employed by TripAdvisor" +

# Backlog

- [ ] skill: try: run decide-together on a real private decision from scratch, via /decide-together, DECIDE_SPLIT set, to the stop, the final question and a record kept outside this repo (ADR 0025)
- [ ] skill: try: record how that run went in an ADR, the decision's shape only, against the open revisit lines of ADRs 0007, 0024, 0025 (silent look-up, pane wait, record place, compaction)

# Sat 02 Jan 2027

- [x] tree: silverdecisions: fetch a real example JSON file from the repo and note how payoffs and probabilities are nested (ADR 0028)
- [x] evaluate: superpowers' brainstorming skill
- [x] tree: decide whether our own roll-back engine or SilverDecisions' JSON file is the starting point (ADR 0028)
- [x] skill: decide-together: reorder or split SKILL.md so Stopping and Ending fall inside the first 5,000 tokens a compaction keeps (ADR 0029)
- [x] tree: roll-back: Node helper that rolls a SilverDecisions JSON file back with sd-computations, bundle built locally with esbuild, JSON out (ADR 0030)

# Thu 31 Dec 2026

- [x] tree: ruff format: reformat src/decide/tree.py and tests/test_tree.py so 'ruff format --check' passes
- [w] tree: resume: when the trial decision's errands return, run it to the stop test, the final question and the record, in a new session (ADR 0025)
- [w] skill: decide-together: add a task to the person's own task list for each errand sent, one per party, not only a step in the tree file (ADR 0025)
- [x] almost all is wrong: Check https://github.com/SilverDecisions/SilverDecisions/wiki , this is what I mean when I say decision trees, my bad if I didn't explain myself. We need to remove a lot of what we have done, maybe start from scratch.

# Sat 26 Dec 2026

- [x] skill: decide-together: say in one chat line that a screen is opening and what it asks, before the call that waits on it (ADR 0024)
- [x] skill: decide-together: 'give me options': look them up by every criterion given, the goal first, say source and sample size, leave out known failures (ADR 0024)
- [x] skill: decide-together: say the graph can be shown, paste decide-graph's output as it is, rerun with --only when it is too long
- [x] skill: decide-together: private decision: before the first file, ask where the tree file and the record go; the working folder only when it has no remote (ADR 0024)
- [x] skill: decide-together: make an unknown the person cannot answer ("depends", "I don't know") an errand, or the tree asks it again (ADR 0025)
- [x] skill: decide-together: for a fact the choice turns on, read the rule's own text and say the source; a look-up that stays silent becomes an errand (ADR 0025)

# Sun 20 Dec 2026

- [x] tui: bisect: --help (module docstring) says the screen cannot tell a yes after a no above it, which cannot occur: say what it cannot see (ADR 0009)
- [x] skill: install: put the screens on PATH (uv tool install) so decide-together runs from any project, not only a checkout
- [x] tree: try: use it on one real decision and record how it went in an ADR
- [x] skill: decide-together: some effort should be made to make it async; pre-emptively prepare the next question before the answer for the current one is in; to make the decision flow feel more responsive
- [x] skill: decide-together: ui: rather than asking for a/b keystrokes use an ui like f.sort_human to sort the order of preference

# Tue 15 Dec 2026

- [x] tree: decide-tree: add a plain CLI (ADR 0003 contract, no screen) that reads the tree file and writes the stop test, each open unknown's verdict and the next one by ADR 0014's ranking, as JSON
- [x] tree: decide-tree: list the order questions (placement, pair) as candidates in the next-question ranking, one key with the unknowns (ADR 0020)
- [x] tree: file: add an optional cost on [[unknown]] (lookup ... errand) that breaks ties, amending ADR 0019 d10 (ADR 0021)
- [x] skill: decide-together: keep the tree file each turn, run decide-tree for the next question, say why it is next or skipped (ADR 0014 decision 8)
- [x] skill: decide-together: get the person's order of the outcomes with the screens that exist, a missing comparison asked and never assumed (ADR 0014 decision 7)
- [x] skill: decide-together: ask once whether to send an errand now and go on while it is out; the ranking replaces 'cheap filters first' (ADR 0020, ADR 0021)
- [x] tree: graph: draw the tree and each open unknown's verdict for the person, in the format the graphs ADR picks
- [x] skill: decide-together: record the trial's own findings in an ADR (no rule for a private decision, 'give me options', 'should I?' as a request for a view, the 10-minute Bash cap on a screen)
- [x] skill: decide-together: say the person can edit the question and options with [e], so an answer may be one the skill never sent

# Mon 14 Dec 2026

- [-] f.sort_human_tui: a missing editor or player raises inside self.suspend(), skipping its resume: check the pane survives (ADR 0010)
- [-] tui: bisect: fix ADR 0009, a yes below a no is never asked (each point lies between the bounds), so its contradiction example and 'check the answers' revisit line are wrong
- [-] skill: decide-together: when the options are image files, have the person compare them with f.sort_human --format image in a pane (top 1 for a pick), not described in words
- [x] skill: opener: run each screen in a split, exit status through an rc file, caller's PATH passed on (ADR 0005)
- [x] tui: choose: [e] key edits the options in the editor and reloads the screen
- [x] tui: yes/no: the question and context are read as Textual markup, so [b] or [e] in them vanishes (ADR 0006)
- [x] tui: bisect: add the [e] key that edits the options in the editor and reloads the screen
- [x] skill: try it on one real decision and record how it went in an ADR
- [x] skill: decide-together: when the options are image files, have the person compare them with f.sort_human --format image in a pane (top 1 for a pick), not described in words
- [x] tui: bisect: fix ADR 0009, a yes below a no is never asked (each point lies between the bounds), so its contradiction example and 'check the answers' revisit line are wrong
- [x] f.sort_human_tui: a missing editor or player raises inside self.suspend(), skipping its resume: check the pane survives (ADR 0010)
- [x] tree: evaluate: how a decision tree fits Decide when the person gives no probabilities or payoffs (en.wikipedia.org/wiki/Decision_tree), as an ADR
- [x] skill: decide-together: name f.sort_human --format image --top 1 in the pictures paragraph, as an exception to ADR 0007 decision 9
- [x] tree: evaluate: value of information (EVPI, EVSI) as the rule that picks the node to expand next, with only ordinal answers, as an ADR
- [x] tree: implement: first iteration, a tree file the skill reads and writes, the next question picked by value of information, a graph for the person, as the ADRs decide +
- [x] tree: evaluate: graphs that help the person read the tree (answers so far, value of information per open node), pick the format in an ADR
- [x] tree: evaluate: libraries for the tree, the value of information and the drawing (graphviz, networkx, treelib, pgmpy) before any code is written
- [x] tree: evaluate: replay the skill's trial decision as a tree by hand and note which question value of information would have asked first
- [x] tree: is there mature software we can use as starting point?
- [x] skill: install: make skills/decide-together discoverable by Claude Code
- [x] tree: file: decide the tree file's contents (unknowns and answers, outcome per option per state, the person's order of outcomes, what was asked), as an ADR
- [x] tree: evaluate: where an order question such as 'is keeping the status quo acceptable?' ranks among the unknowns, since ADR 0014 d4 ranks only unknowns (ADR 0017)
- [x] tree: evaluate: a place for an errand (a fact only the person can fetch, taking days) in ADR 0014 d5's cost order, and cost against classes when they disagree (ADR 0017)

# Sun 13 Dec 2026

- [-] tui: bisect screen, threshold mode on an ordered scale
- [-] tui: draw_bar: NoMatches '#bar' at app teardown, flakes test_one_answer_per_question
- [-] tui: yes/no: [e] key edits the question in the editor and reloads the screen
- [x] tui: TodoNauta made some progress on answer form, is it relevant here?
- [x] tui: choose screen with keys a-z, JSON result file
- [x] skill: draft decide-together SKILL.md with one question per turn, no recommendation until asked, ends with an ADR
- [x] tui: bisect screen, halving mode over the options
- [x] skill: SKILL.md and ADR 0007: name decide-bisect (halving, ADR 0008) among the screens the skill can drive
- [x] skill: SKILL.md and ADR 0007: name decide-bisect --mode threshold (ADR 0009) for 'acceptable at X?' on a scale ordered from yes to no
- [x] tui: yes/no: [e] key edits the question in the editor and reloads the screen
- [x] tui: bisect screen, threshold mode on an ordered scale
- [x] tui: draw_bar: NoMatches '#bar' at app teardown, flakes test_one_answer_per_question

# Mon 07 Dec 2026

- [x] tui: set up pyproject.toml with Textual, entry points and a pilot test harness
- [x] tui: yes/no screen with y, n and depends keys, JSON result file
- [x] s.todo: sort: accept the options edited with [e] in f.sort_human

# Sun 06 Dec 2026

- [x] project: scaffold repo, CLAUDE.md, first ADR, first push to GitHub
- [x] publish: pick a licence and decide public or private before any public push
- [x] f.sort_human: back up ~/bin/f.sort_human, then add the [e] key that edits options in nvim
- [x] tui: [e] key opens the options in the editor and reloads the screen
- [x] f.sort_human: check that a restart after [e] replays cached verdicts instead of re-asking
