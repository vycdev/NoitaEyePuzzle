// Standalone replay from the canonical CSV and the compact Python receipts.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { performance } from "node:perf_hooks";

const utc = () => execFileSync("date", ["-u", "+%Y-%m-%dT%H:%M:%SZ"], { encoding: "utf8" }).trim();
const started = utc();
const elapsed = performance.now();
const path = name => new URL(`../../../${name}`, import.meta.url);
const work = name => path(`results/work/W226/${name}.json`);
const receipt = name => JSON.parse(readFileSync(work(name), "utf8"));
const rows = new Map();
const [header, ...csv] = readFileSync(path("data/derived/trigrams.csv"), "utf8").trimEnd().split(/\r?\n/);
assert.equal(header, "message,index,row_pair,type,digits_base5,value");
for (const line of csv) {
    const [tag, index, , , digits, value] = line.split(",");
    if (!rows.has(tag)) rows.set(tag, []);
    assert.equal(rows.get(tag).length, Number(index));
    assert.equal(Number.parseInt(digits, 5), Number(value));
    rows.get(tag).push(Number(value));
}
const names = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"];
const raw = names.map(name => rows.get((name[0] === "E" ? "east" : "west") + name[1]));
const body = raw.map(row => row.slice(1));
const without66 = raw.map(row => row.slice(2));
assert(body.every(row => row[0] === 66));
const first = (a, b) => a.findIndex((value, i) => value !== b[i]);
const equal = (a, b) => a.length === b.length && a.every((value, i) => value === b[i]);
const forkRecords = packet => packet.flatMap((a, i) =>
    packet.slice(i + 1).map((b, j) => [i, i + 1 + j, first(a, b)]));
const forks = forkRecords(body);
const anchors = forks.filter(([, , d]) => [9, 20, 24].includes(d));
assert.equal(forks.filter(([, , d]) => [8, 19, 23].includes(d)).length, 0);
assert.deepEqual(forkRecords(without66), forks.map(([a, b, d]) => [a, b, d - 1]));
const published = receipt("screen").arms.published;
assert.deepEqual(receipt("screen").first_inequalities, forks.map(([a, b, d]) => [names[a], names[b], d]));

const terms = ["BITIG", "SOZ", "OTUG"];
const held = { BITIG: [[7, 9], [4, 10]], SOZ: [[1, 6]], OTUG: [[5, 8], [4, 9]] };
const compatible = (tokens, symbols) => {
    for (let i = 0; i < tokens.length; ++i) {
        for (let j = 0; j < i; ++j) {
            if ((tokens[i] === tokens[j]) !== (symbols[i] === symbols[j])) return false;
        }
    }
    return true;
};
const matches = (a, b, p, q) => {
    let result = 0;
    for (let i = 0; i < 6; ++i) result += Number(a[p + i] === b[q + i]);
    return result;
};
const primary = [];
const shifts = [];
const same = new Map();
for (const [a, b, d] of anchors) {
    for (const [long, short] of [[a, b], [b, a]]) {
        for (const term of terms) {
            const k = term.length;
            const stop = d + k;
            const symbols = body[long].slice(d - 6, stop);
            assert(equal(symbols, raw[long].slice(d - 5, stop + 1)));
            assert(equal(symbols, without66[long].slice(d - 7, stop - 1)));
            assert(equal(body[long].slice(stop, stop + 6), without66[long].slice(stop - 1, stop + 5)));
            assert(equal(body[short].slice(d, d + 6), without66[short].slice(d - 1, d + 5)));
            const spell = "ASANGU" + term;
            primary.push([
                names[long], names[short], d, term, matches(body[long], body[short], stop, d),
                compatible("ASANGU", symbols.slice(0, 6)),
                held[term].filter(([i, j]) => symbols[i] === symbols[j]).length,
                compatible(spell, symbols),
            ]);
            for (let lag = 0; lag <= 12; ++lag) {
                const p = stop + lag;
                const q = d + lag;
                shifts.push([names[long], names[short], d, p, q, matches(body[long], body[short], p, q)]);
                same.set(`${a},${b},${p}`, [names[a], names[b], d, p, p, matches(body[a], body[b], p, p)]);
            }
        }
    }
}
assert.deepEqual(primary, published.trials);
const histogram = counts => {
    const result = {};
    for (const n of counts) result[n] = (result[n] ?? 0) + 1;
    return result;
};
const extended = receipt("delayed").eye;
for (const [arm, replay] of [["shifted", shifts], ["same_clock", [...same.values()]]]) {
    const reference = extended[arm];
    assert.equal(reference.menu_size, replay.length);
    assert.deepEqual(reference.histogram, histogram(replay.map(row => row[5])));
    assert.deepEqual(reference.exact_windows.map(row => JSON.stringify(row)).sort(),
        replay.filter(row => row[5] === 6).map(row => JSON.stringify(row)).sort());
}

const counts = row => {
    const map = Array(83).fill(0);
    for (const glyph of row) ++map[glyph];
    return map;
};
const fullCounts = body.map(counts);
const freeCounts = body.map(row => counts(row.slice(2)));
const bound = (sites, capacity) => {
    const possibilities = [];
    for (let g = 0; g < 83; ++g) {
        const deficit = sites.reduce((sum, positions, i) => sum + Math.max(0, positions.size - capacity[i][g]), 0);
        possibilities.push([g, deficit]);
    }
    return {
        candidates: possibilities.filter(([, loss]) => loss === 0).map(([g]) => g),
        minimum_deficit: Math.min(...possibilities.map(([, loss]) => loss)),
    };
};
const obstruction = {};
for (const [i, firstAnchor] of anchors.entries()) {
    for (const secondAnchor of anchors.slice(i + 1)) {
        if (new Set([...firstAnchor.slice(0, 2), ...secondAnchor.slice(0, 2)]).size < 4) continue;
        const sites = body.map(() => new Set());
        for (const [a, , d] of [firstAnchor, secondAnchor]) {
            for (const p of [d - 6, d - 4]) {
                for (const [b, row] of body.entries()) {
                    if (equal(body[a].slice(0, p + 1), row.slice(0, p + 1))) sites[b].add(p);
                }
            }
        }
        const key = [firstAnchor[2], secondAnchor[2]].sort((a, b) => a - b).join("+");
        const result = { full: bound(sites, fullCounts), reserved: bound(sites, freeCounts) };
        assert.deepEqual(result, obstruction[key] ?? result);
        obstruction[key] = result;
    }
}
const parentReplay = receipt("repeat_count").summary;
for (const [key, result] of Object.entries(obstruction)) {
    assert.equal(result.full.candidates.length, parentReplay[key].all_shared_cells.labels_meeting_counts);
    assert.equal(result.full.minimum_deficit, parentReplay[key].all_shared_cells.minimum_deficit);
    assert.equal(result.reserved.candidates.length, 0);
}

const paths = receipt("pooled_support").fork_pairs;
const pooled = counts(body.flat());
const pathReplay = [];
for (const { forks: forkPair, witness, attempted_layouts: layouts } of paths) {
    if (!witness) continue;
    const changed = body.map(row => [...row]);
    const step = ([p, members, donors, old, target], reverse) => {
        if (reverse) [old, target] = [target, old];
        const panel = members.map(name => names.indexOf(name));
        if (p <= 24) {
            const a = changed[panel[0]].slice(0, p);
            const parent = changed.map((row, i) => equal(row.slice(0, p), a) ? i : -1).filter(i => i >= 0);
            assert.deepEqual(panel, parent.filter(i => changed[i][p] === old));
            assert(parent.every(i => changed[i][p] !== target));
        } else {
            assert.equal(panel.length, 1);
        }
        assert.equal(new Set(donors.map(pair => String(pair))).size, panel.length);
        for (const [i, [donor, q]] of donors.entries()) {
            const a = panel[i];
            const b = names.indexOf(donor);
            assert(q >= 35);
            assert.equal(changed[a][p], old);
            assert.equal(changed[b][q], target);
            changed[a][p] = target;
            changed[b][q] = old;
        }
        assert.deepEqual(forkRecords(changed), forks);
        assert.deepEqual(counts(changed.flat()), pooled);
        assert(changed.every((row, i) => equal(row.slice(0, 2), body[i].slice(0, 2))
            && row.slice(1).every((g, j) => g !== row[j])));
    };
    witness.path.forEach(move => step(move, false));
    const planted = layouts.at(-1).trials;
    assert.equal(new Set(planted.flatMap(trial => trial.slice(0, 2))).size, 4);
    let tokens = "";
    const glyphs = [];
    for (const [long, short, d, term] of planted) {
        const a = changed[names.indexOf(long)];
        const b = changed[names.indexOf(short)];
        assert.equal(matches(a, b, d + term.length, d), 6);
        tokens += "ASANGU" + term;
        glyphs.push(...a.slice(d - 6, d + term.length));
    }
    assert(compatible(tokens, glyphs));
    [...witness.path].reverse().forEach(move => step(move, true));
    assert.deepEqual(changed, body);
    pathReplay.push({ forks: forkPair, replayed_moves: 2 * witness.moves });
}
const result = {
    start: started,
    end: utc(),
    seconds: (performance.now() - elapsed) / 1000,
    raw_cells: raw.flat().length,
    local_trials: primary.length,
    delayed_trials: [shifts.length, same.size],
    obstruction,
    pooled_path_replay: pathReplay,
};
writeFileSync(work("verify"), JSON.stringify(result, null, 2) + "\n");
process.stdout.write(JSON.stringify(result) + "\n");
