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
  `choose.py`, `bisect.py`, `rank.py`), `opener.py` (`decide-open`, ADR 0011) and `rollback.py` (`roll_back()`: runs
  the Node helper and returns its result as `Fraction`s, ADR 0033; no screen, no entry point, and it imports neither
  Textual nor `common.py`). There is no other tree code in Python: "decision tree" here means SilverDecisions' model,
  with probabilities, payoffs and a roll-back (ADR 0028), and the tree is not built yet beyond `rollback/` and that call.
- `rollback/`: Node, not Python. The helper that rolls a SilverDecisions tree file back with SilverDecisions' own engine
  (ADR 0030, ADR 0032). The repo holds its recipe (`rollback.js`, `package.json`, `package-lock.json`, `README.md`), never
  the bundle: the engine is LGPL-3.0 and this repo is MIT, so `dist/` and `node_modules/` stay git-ignored and the bundle
  is built on the machine (`cd rollback && npm ci --ignore-scripts && npm run build`). Only `decide.rollback` calls it;
  the skill does not yet.
- `tests/`: one test file per screen, one for the opener (Textual pilot plus a few runs on a pty), `test_rollback.py`
  (the helper's bundle run in Node; it skips, saying why, when `node` does not start or the bundle is not built),
  `test_rollback_call.py` (`decide.rollback`: a fake `node` script for every failure, so that half never skips, and the
  real bundle for the results) and `test_skill.py`, which keeps `SKILL.md`'s "Stopping" and "Ending" inside the 5,000 tokens a compaction keeps (ADR 0007
  decision 28). `uv run pytest`.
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
