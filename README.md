# decide

A Claude Code skill and a few terminal tools for making a decision *together* with an AI: it asks one question at a
time, you answer in a small TUI, and it does not know the answer in advance.

Status: design stage. Nothing here runs yet. See `decisions/0001-decide-together-skill-and-tuis.md`.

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
| rank | compare two options at a time | an ordered list |
| yes/no | answer y, n or "depends" | one answer |
| choose | pick one of N options | one option |
| bisect | narrow an ordered scale ("acceptable at X?"), or halve the options ("keep this half?") | a threshold, or a shortlist |

Every screen has an `[e]` key that opens the options in `$EDITOR` and reloads them.

## Licence

MIT, see `LICENSE`.
