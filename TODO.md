# Current

- [ ] tui: choose screen with keys a-z, JSON result file
- [ ] tui: bisect screen, halving mode over the options
- [ ] tui: bisect screen, threshold mode on an ordered scale
- [ ] tui: draw_bar: NoMatches '#bar' at app teardown, flakes test_one_answer_per_question
- [ ] skill: draft decide-together SKILL.md with one question per turn, no recommendation until asked, ends with an ADR
- [ ] skill: try it on one real decision and record how it went in an ADR
- [x] tui: set up pyproject.toml with Textual, entry points and a pilot test harness
- [x] tui: yes/no screen with y, n and depends keys, JSON result file
- [x] s.todo: sort: accept the options edited with [e] in f.sort_human

# Backlog

- [ ] tui: yes/no: [e] key edits the question in the editor and reloads the screen
- [ ] nvim: ,mtt: show the [e] edit report of s.todo sort (tasks removed or added there; only 'Backlog sorted' is notified)
- [ ] nvim: ,mtt: unsaved buffer edits made while Backlog sorts overwrite the [e] edit (keep_edits puts the buffer back over the sorted file)

# Sun 06 Dec 2026

- [x] project: scaffold repo, CLAUDE.md, first ADR, first push to GitHub
- [x] publish: pick a licence and decide public or private before any public push
- [x] f.sort_human: back up ~/bin/f.sort_human, then add the [e] key that edits options in nvim
- [x] tui: [e] key opens the options in the editor and reloads the screen
- [x] f.sort_human: check that a restart after [e] replays cached verdicts instead of re-asking
