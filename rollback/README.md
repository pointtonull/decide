# rollback

Rolls a [SilverDecisions](https://github.com/SilverDecisions/SilverDecisions) tree file back with SilverDecisions' own
engine (`sd-computations` with `sd-model`), headless in Node. A tree file in, the rolled-back tree as JSON out. Design:
`decisions/0030-*.md` and `decisions/0032-*.md`.

## Build

The engine is LGPL-3.0 and this repo is MIT, so the bundle is built on the machine that runs it and is never committed
(`dist/` and `node_modules/` are git-ignored). What is committed is the recipe: `rollback.js` (the entry), the pinned
versions in `package.json` and `package-lock.json`.

```sh
cd rollback
npm ci --ignore-scripts    # installs the pinned engine and esbuild; runs none of their install scripts
npm run build              # esbuild: rollback.js and both engine packages into dist/rollback.cjs (2 MB)
```

Built and tested with Node 26. It needs a `node` that starts and nothing else: no network once installed.

## Run

```sh
node dist/rollback.cjs tree.json                # a file, or `-` (the default) for stdin
node dist/rollback.cjs tree.json --output out.json
node dist/rollback.cjs --help                   # the shape of the result
```

Exit codes follow ADR 0003: 0 rolled back, 2 the input is unusable (the reasons go to stderr, one per line, each with the
node's path in the file), 3 the output cannot be written. Every number in the result is an exact string (`"68"`,
`"-8/3"`), which Python's `fractions.Fraction` reads.

An input file needs only what the skill writes: the trees, and `code` for the variables (no `location`, `computed` or
ids). Only one-criterion rules are rolled back; a file whose `rule` is one of the four two-criteria rules is refused.

## Call it from Python

`decide.rollback.roll_back(tree)` (`src/decide/rollback.py`, ADR 0033) runs the bundle on a tree file (a dict, or a path)
and returns `RollBack(rule, trees)` with every number a `Fraction`. It tells the failures apart, each with what to run:
`NodeMissing`, `BundleNotBuilt` and `NodeBroken` (all `Unavailable`), `InvalidTree` (exit 2, with the helper's lines in
`.reasons`) and `RollbackFailed` (anything else). It finds this folder beside the package, so it needs the editable
install of the top-level README.

## Test

`uv run pytest tests/test_rollback.py` from the repo root. It skips, and says why, when `node` is missing or does not
start, or the bundle is not built.
