# decide

![decide-yesno answering "Is a week enough to try it?", then decide-choose picking where to meet, each followed by its JSON answer](docs/demo.gif)

A Claude Code skill and a few terminal tools for making a decision *together* with an AI: it asks one question at a
time, you answer in a small TUI, and it does not know the answer in advance.

Status: early. The yes/no, choose, rank and bisect (halving and threshold) screens run, and the skill is a draft
(`skills/decide-together/SKILL.md`). A decision tree in the SilverDecisions sense (decision, chance and terminal nodes,
probabilities and payoffs, a roll-back, sensitivity analysis) is the next piece and is mostly not built: only a Node
helper that rolls a tree file back exists (`rollback/`), and `decide.rollback` calls it from Python; the skill uses
neither yet. See `decisions/0028-*.md`, `decisions/0032-*.md` and `decisions/0033-*.md`. Design in `decisions/`,
starting with `0001-decide-together-skill-and-tuis.md`.

## Try it

```sh
uv sync
echo "Is a week enough to try it?" | uv run decide-yesno --output answer.json   # press y, n or d
cat answer.json
printf 'Where do we meet?\n- the office\n- the park\n- online\n' | uv run decide-choose --output choice.json   # a, b or c
cat choice.json
printf 'Which name?\n- Aurora\n- Borealis\n- Cirrus\n- Drift\n' | uv run decide-bisect --output narrowed.json   # a, b, u or s
cat narrowed.json
printf 'Is the wait acceptable?\n- 1 day\n- 3 days\n- 1 week\n- 2 weeks\n- 1 month\n' | uv run decide-bisect --mode threshold --output turn.json   # y, n, u or s
cat turn.json
printf 'Which ending is better?\n- painted by me\n- old colour stays\n- hired out\n' | uv run decide-rank --output order.json   # h, l, s or u
cat order.json
```

The scale for `--mode threshold` runs from where the answer is yes (the first line) to where it is no (the last). The
result is a JSON file; exit code 0 means answered, 1 cancelled (nothing written). See `decisions/0003-*.md`,
`decisions/0006-*.md`, `decisions/0008-*.md` and `decisions/0009-*.md`.

The skill runs each screen in a split pane next to the session with `decide-open`, which waits for the pane and exits
with the screen's own status:

```sh
export DECIDE_SPLIT='my-split-helper --wait'   # runs its last argument in a second pane, returns when the pane closes
decide-open -- decide-yesno question.txt --output answer.json   # not installed yet: prefix with `uv run`
```

No split helper ships with it (`decisions/0011-*.md`); without `DECIDE_SPLIT`, or when you have been away from the
keyboard for five minutes, it opens nothing and exits 3.

## Install

Two steps, both from the root of this checkout, so the skill runs from any project and not only from here (a third,
below, is only for the decision tree).

The commands, on `PATH` (`~/.local/bin` for uv's tools):

```sh
uv tool install --editable .
```

It is editable, so an edit to the code is the installed command with nothing to rebuild. After adding an entry point to
`pyproject.toml`, run the same command again to make its executable.

The skill: Claude Code lists a skill kept in `~/.claude/skills/<name>/`, in every project. Link the skill's folder
there, so an edit to `SKILL.md` is the installed skill with nothing to copy:

```sh
ln -s "$PWD/skills/decide-together" ~/.claude/skills/decide-together
```

A running session picks the skill up with no restart; ask for it with `/decide-together` or "help me decide ...". The
skill finds the screens on `PATH` and asks in chat where they are not (`decisions/0007-*.md`, decisions 14 and 19).

The roll-back of a decision tree (a third step, only for the tree, which the skill does not use yet) runs
SilverDecisions' engine in Node. It needs **Node.js with npm** on `PATH`, and a bundle built on your machine, because
the engine is LGPL-3.0 and this repo is MIT, so the bundle is never committed:

```sh
cd rollback
npm ci --ignore-scripts    # installs the pinned engine and esbuild; runs none of their install scripts
npm run build              # writes rollback/dist/rollback.cjs (2 MB)
```

`decide.rollback` finds the bundle beside the package, so this needs the editable install above. When Node is missing,
does not start, or the bundle is not built, `decide.rollback.roll_back` raises an error that says so and what to run
(`decisions/0033-*.md`); `rollback/README.md` has the helper's own notes.

## Why

Existing options each miss a piece. A batch interviewer asks many questions per round and brings its own recommended
answer. A thinking-partner skill asks one question at a time but works through a catalogue of mental models and writes
nothing down. The built-in multiple-choice prompt has no ranking, no bisection and no way to edit the options.

## The idea

- **One question per turn**, chosen for how likely it is to change the decision, divided by what it costs to answer.
- **No recommendation until you ask for one.**
- **Eliminate before ranking:** cheap yes/no filters first, expensive comparisons only for the finalists.
- **Stop at the decision boundary**, not when every uncertainty is gone.
- **The outcome is written down** as a short decision record.

## Planned tools

| Tool | You do | Result |
|---|---|---|
| rank | say which of two is better (left, right or the same), until every item has its place | the items in tiers, best first, ties together (`decide-rank`, built) |
| yes/no | answer y, n or "depends" (and say on what) | one answer (`decide-yesno`, built) |
| choose | pick one of up to 24 options with one letter | one option (`decide-choose`, built) |
| bisect | halve the options (keep the first or the second half, any number of options), or narrow an ordered scale ("acceptable at X?": yes or no at the middle point, until it turns) | a shortlist or one option, or a threshold (`decide-bisect`, `--mode halving` or `--mode threshold`, built) |

Every screen has an `[e]` key that opens the options in `$EDITOR` and reloads them.

## Licence

MIT, see `LICENSE`.
