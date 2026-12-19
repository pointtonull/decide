# Decide

## Purpose

A Claude Code skill plus small terminal tools (TUIs) for deciding together: Claude asks one question at a time, the
person answers in a TUI, and neither side knows the answer up front. Started 2026-12-03. Design in `decisions/`.

## Layout

- `decisions/`: the decision log (ADRs: context, decision, consequences, revisit when, evidence). Read the latest
  first.
- `TODO.md`: the task list, managed with `s.todo`.
- `pyproject.toml`, `uv.lock`: the package (Textual; one `decide-<screen>` entry point per screen). It is installed on
  `PATH` with `uv tool install --editable .` (ADR 0007 decision 19): code edits are live, but a new or renamed entry
  point needs that command run again.
- `src/decide/`: `common.py` (the contract every screen shares: ADR 0003) and one module per screen (`yesno.py`,
  `choose.py`, `bisect.py`, `rank.py`). `treefile.py` reads the tree file (ADR 0019) and `tree.py` is `decide-tree`, a plain CLI
  with no screen: the stop test, the verdicts and the next question, as JSON (ADRs 0014, 0020, 0021, 0022; `--ahead`
  reads one answer ahead, ADR 0026). `graph.py`
  is `decide-graph`, also a plain CLI: it draws the tree file as text for the person, the outline or the outcomes
  (ADRs 0015, 0023).
- `tests/`: one test file per screen, Textual pilot plus a few runs on a pty; `test_treefile.py`, `test_tree.py` and
  `test_graph.py` for the tree reader, `decide-tree` and `decide-graph`, with `data/painters.toml` (ADR 0019's
  example); `test_skill.py` and `test_skill_rank.py` check the rows the skill's text tells it to write. `uv run pytest`.
- `skills/decide-together/SKILL.md`: the skill (a draft, ADR 0007). `~/.claude/skills/decide-together` is a symlink to
  its folder (ADR 0007 decision 14), so an edit to it is live in every project at once.

## Ground rules

- This repo is published, early and often, to the public GitHub repo `pointtonull/decide` (MIT, since 2026-12-03; it was
  private for its first commit). Everything pushed is world-readable and cached. Keep it free of anything
  personal: no job-search, employer, ticket or contact details, in files or in commit messages. Use made-up examples.
- Push from this folder over `https://pointtonull@github.com/pointtonull/decide.git`, with the repo-local noreply author
  and `credential.helper '!gh auth git-credential'` (both already set). The SSH key (`id_ed25519`, commented
  `corporate-mac`) belongs to the old work account, so never push over SSH. Since 2026-12-16 the global git email is
  the same noreply address, so a commit made outside this folder no longer carries the work one.
- Commit with `-m` or `-F <file>`, never a plain `git commit`: the global `prepare-commit-msg` hook would replace the
  message with a generated one. No AI attribution lines in commit messages.
- `f.sort_human` lives in `~/bin` (no git history, task-list specifics inside), not in this repo. Back it up before
  editing it; extract its engine here only after a decision in `decisions/`.
- Tools are plain CLIs: options in (file or stdin), JSON result out (`--output`). Opening a split pane is the skill's
  business, never the tool's.
- Python with Textual (the dependency `f.sort_human_tui` already uses), a `pyproject.toml` with entry points and a test
  per screen. Use a library before writing a helper.
