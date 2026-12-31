// Rolls a SilverDecisions tree file back with SilverDecisions' own engine (ADR 0030, ADR 0032).
//
// This is the entry of the esbuild bundle (`npm run build` -> dist/rollback.cjs), so `sd-computations` and `sd-model`
// are bundled together and share one copy of the model: the shipped bundles do not (ADR 0030, Evidence).
//
// A plain CLI (ADR 0003): a tree file in (a path or `-` for stdin), the result as JSON out (stdout, or `--output`).
//   0  rolled back: the result is written
//   2  the input is unusable: unreadable, not JSON, not a tree file, or the engine finds the tree invalid
//   3  the output is unusable: nothing was written
// The reasons for a 2 go to stderr, one per line, each with the path of the node in the file.

import fs from 'node:fs';
import path from 'node:path';
import {parseArgs} from 'node:util';
import {ComputationsManager} from 'sd-computations';
import {DataModel} from 'sd-model';

const EXIT_INPUT = 2;
const EXIT_OUTPUT = 3;

const USAGE = `usage: node rollback.cjs [FILE | -] [--output PATH]

Rolls a SilverDecisions tree file back (the rule in the file's "rule", else expected-value-maximization, first
criterion) and writes JSON: {"rule": ..., "trees": [node, ...]}, shaped like the file.

  node = {"type", "name", "value", "childEdges": [edge, ...]}   decision and chance nodes
         {"type", "name", "value", "aggregatedPayoff", "probabilityToEnter"}   terminal nodes (value is "0")
  edge = {"name", "payoff", "probability" (chance edges only), "value", "optimal", "childNode": node}

  value             the payoff from this point on: a node's own, an edge's own payoff plus its node's value
  aggregatedPayoff  the payoffs along the path from the root to a terminal node
  probabilityToEnter  the chance of reaching a terminal node when the optimal choices are followed
  optimal           the edge is on a path the rule follows (a tie marks every tied edge)

Every number is an exact string: "68", "-8/3", never a mixed number. Python's fractions.Fraction reads them.
"code" in the file is evaluated again on each run, so a random() in it gives a new draw each time.`;

class Unusable extends Error {
    constructor(code, message) {
        super(message);
        this.code = code;
    }
}

/** A number of the engine as an exact string: a Fraction ({s, n, d}) as "n/d", or "n" when d is 1. */
function exact(x) {
    if (x === null || x === undefined) {
        return null;
    }
    if (typeof x === 'number') {
        return String(x);
    }
    if (typeof x === 'object' && 'n' in x && 'd' in x) {
        const n = (x.s ?? 1) * x.n;
        return x.d === 1 ? `${n}` : `${n}/${x.d}`;
    }
    throw new Error(`a number the helper cannot write: ${JSON.stringify(x)}`);
}

/** Where each node sits in the file: `trees[0].childEdges[1].childNode`, keyed by the engine's id (a random guid). */
function nodePaths(roots) {
    const paths = new Map();
    const walk = (node, here) => {
        paths.set(node.id, here);
        node.childEdges.forEach((edge, i) => walk(edge.childNode, `${here}.childEdges[${i}].childNode`));
    };
    roots.forEach((root, i) => walk(root, `trees[${i}]`));
    return paths;
}

/** The reasons the engine gives for refusing the tree, each with the path of its node. */
function problems(dm, paths) {
    const found = [];
    if (dm.$codeError) {
        found.push(`code: ${dm.$codeError.message ?? dm.$codeError}`);
    }
    for (const node of dm.nodes) {
        if (node.$codeError) {
            found.push(`${paths.get(node.id)}: code: ${node.$codeError.message ?? node.$codeError}`);
        }
    }
    for (const result of dm.validationResults) {
        for (const [id, errors] of Object.entries(result.objectIdToError)) {
            for (const error of errors) {
                const data = error.data ? ` ${JSON.stringify(error.data)}` : '';
                found.push(`${paths.get(id)}: ${error.name}${data}`);
            }
        }
    }
    return found;
}

function describe(node, rule) {
    const out = {type: node.type, name: node.name};
    if (node.type === 'terminal') {
        out.value = '0';
        out.aggregatedPayoff = exact(node.computedValue(rule, 'aggregatedPayoff[0]'));
        out.probabilityToEnter = exact(node.computedValue(rule, 'probabilityToEnter'));
        return out;
    }
    out.value = exact(node.computedValue(rule, 'childrenPayoff[0]'));
    out.childEdges = node.childEdges.map((edge) => {
        const described = {name: edge.name, payoff: exact(edge.computedBasePayoff(undefined, 0))};
        if (node.type === 'chance') {
            described.probability = exact(edge.computedBaseProbability());
        }
        described.value = exact(edge.childNode.computedValue(rule, 'payoff[0]'));
        described.optimal = edge.computedValue(rule, 'optimal') === true;
        described.childNode = describe(edge.childNode, rule);
        return described;
    });
    return out;
}

async function rollBack(text) {
    let file;
    try {
        file = JSON.parse(text);
    } catch (error) {
        throw new Unusable(EXIT_INPUT, `not JSON: ${error.message}`);
    }
    // From 0.7.0 the trees are under `data`; before, they are at the top level (the app rewraps them).
    const data = file !== null && typeof file === 'object' ? (file.data ?? file) : null;
    if (!data || !Array.isArray(data.trees) || data.trees.length === 0) {
        throw new Unusable(EXIT_INPUT, 'not a SilverDecisions tree file: no data.trees');
    }

    const dm = new DataModel();
    try {
        dm.load(data);
    } catch (error) {
        throw new Unusable(EXIT_INPUT, `cannot load the tree: ${error.message}`);
    }

    const cm = new ComputationsManager({jobRepositoryType: 'simple'}, dm);
    if (file.rule !== undefined) {
        if (!cm.isRuleName(file.rule)) {
            throw new Unusable(EXIT_INPUT, `unknown rule ${JSON.stringify(file.rule)}`);
        }
        cm.setCurrentRuleByName(file.rule);
    }
    const rule = cm.getCurrentRule();
    if (rule.multiCriteria) {
        throw new Unusable(EXIT_INPUT, `rule ${rule.name} uses two criteria, which the helper does not roll back yet`);
    }

    await cm.recompute(false, true);

    const paths = nodePaths(dm.getRoots());
    const found = problems(dm, paths);
    if (found.length > 0) {
        throw new Unusable(EXIT_INPUT, found.join('\n'));
    }
    return {rule: rule.name, trees: dm.getRoots().map((root) => describe(root, rule.name))};
}

/** Writes `text` whole to a temp file in the same folder, then renames it over `target`. */
function writeAtomic(target, text) {
    const temp = path.join(path.dirname(target), `.${path.basename(target)}.${process.pid}.tmp`);
    try {
        fs.writeFileSync(temp, text);
        fs.renameSync(temp, target);
    } catch (error) {
        fs.rmSync(temp, {force: true});
        throw new Unusable(EXIT_OUTPUT, `cannot write ${target}: ${error.message}`);
    }
}

async function main() {
    let args;
    try {
        args = parseArgs({
            allowPositionals: true,
            options: {output: {type: 'string', short: 'o'}, help: {type: 'boolean', short: 'h'}},
        });
    } catch (error) {
        console.error(`rollback: ${error.message}\n${USAGE}`);
        return EXIT_INPUT;
    }
    if (args.values.help) {
        console.log(USAGE);
        return 0;
    }
    if (args.positionals.length > 1) {
        console.error(`rollback: one file at most\n${USAGE}`);
        return EXIT_INPUT;
    }

    try {
        const source = args.positionals[0] ?? '-';
        let text;
        try {
            text = fs.readFileSync(source === '-' ? 0 : source, 'utf8');
        } catch (error) {
            throw new Unusable(EXIT_INPUT, `cannot read ${source === '-' ? 'stdin' : source}: ${error.message}`);
        }
        const json = JSON.stringify(await rollBack(text), null, 2) + '\n';
        if (args.values.output) {
            writeAtomic(args.values.output, json);
        } else {
            process.stdout.write(json);
        }
        return 0;
    } catch (error) {
        if (!(error instanceof Unusable)) {
            throw error;
        }
        console.error(`rollback: ${error.message}`);
        return error.code;
    }
}

main().then((code) => {
    process.exitCode = code;
});
