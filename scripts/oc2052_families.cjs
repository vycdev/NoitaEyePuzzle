'use strict';

// Call committed forward/inverse codecs with supplied practice plaintext.
const fs = require('fs');
const {createHash} = require('crypto');
const historical = require('./family_discrimination_20261027.cjs');
const anomaly = require('./anomaly_scan_20261025.cjs');
const m7 = require('./marathon7_encoders_20261029.cjs');
const m8 = require('./marathon8b_encoders_20261029.cjs');
const m8context = require('./marathon8b_context_20261029.cjs');
const m30dir = '../results/marathon30_nondeck_machines_20261030/';
const register = require(m30dir + 'encoders.cjs');
const voices = require(m30dir + 'machines523.cjs');
const prototypes = require(m30dir + 'PROTOTYPES.json').prototypes;
const twoClass = require(m30dir + 'tc109.cjs');
const core = require(m30dir + 'core.cjs');
const tape = require(m30dir + 'k0.cjs');

const m7Names = require('../results/marathon7_20261029/ENCODERS.json').rows;
const integerRange = n => Array.from({length:n}, (_, i) => i);
const menu = [
    ...historical.FAMS.map(id => ['historical/' + id, id]),
    ['historical/cycle83', 'One common 83-cycle with the reader bank nonadjacent in cycle coordinates'],
    ...m7Names.map(row => ['M7/' + row.id, row.name]),
    ...'B01 B02 T01 T02 G01 G02 J01 J02 S01 S02 C01 C02'.split(' ').map(id => ['M8B/' + id, id]),
    ...integerRange(18).map(i => 'M' + String(i + 1).padStart(2, '0')).map(id => ['M8CTX/' + id, id]),
    ...'SUM83 AFF83 HASH8 TAB83 LCG82'.split(' ').map(id => ['register/' + id, id]),
    ...'DICE24 HARP83 LOCK18 DUET83'.split(' ').map(id => ['voices/' + id, id]),
    ...'TB3 RA12 RP16 FA16 SR12 K0 LF4 TC4 IP8 NT8 DP8'.split(' ').map(id => ['twoClass/' + id, id]),
];
const hash = x => createHash('sha256').update(JSON.stringify(x)).digest('hex');

function codec(family, id, seed, frequencies) {
    const A = 27;
    const r = anomaly.rng(seed);
    if (family === 'historical') {
        const key = historical.key(id === 'cycle83' ? 'cycle83_swap1_0' : id, A, r,
                                   {letterCounts:frequencies});
        if (id === 'cycle83') {
            let at = 0;
            for (let t = 1; t <= 83; t++) {
                at = key.S[at];
                if ((at === 0) !== (t === 83)) throw Error('wrong cycle');
            }
            if (key.enabled.some(Boolean)) throw Error('active perturbation');
        }
        return [key, body => historical.encode(key, body), body => historical.decode(key, body)];
    }
    if (family === 'M7') {
        const key = m7.makeKey(id, A, seed);
        return [key, body => m7.codec(key, body), body => m7.codec(key, body, true)];
    }
    if (family === 'M8B') {
        const key = m8.key(id, A, seed);
        return [key, body => m8.codec(key, body), body => m8.codec(key, body, true)];
    }
    if (family === 'M8CTX') {
        const key = m8context.key(id, A, seed);
        return [key, body => m8context.codec(key, body), body => m8context.codec(key, body, true)];
    }
    if (family === 'register') {
        const key = register.key(id, A, seed);
        return [key, body => register.codec(key, body).out, body => register.codec(key, body, true).out];
    }
    if (family === 'voices') {
        const prior = prototypes.find(item => item.id === id && item.A === A);
        const permutation = register.shuffle(integerRange(83), register.prng(seed));
        const key = {...prior, D:permutation};
        return [key, body => voices.codec(key, body).out, body => voices.codec(key, body, true).out];
    }
    if (family === 'twoClass') {
        const base = twoClass.makeKey({m:16, level:3, c:0.015673386, trial:seed}, A);
        if (['TB3', 'RA12', 'RP16', 'FA16', 'SR12'].includes(id)) {
            const key = core.key(id, base, seed);
            const engine = core.engine(key);
            return [key, body => engine.codec(body).out, body => engine.codec(body, true).out];
        }
        const key = tape.key(id, core.key('RA12', base, seed), seed);
        return [key, body => tape.codec(key, body).out, body => tape.codec(key, body, true).out];
    }
    throw Error('Unknown family ' + family);
}

function generate(job) {
    const [family, id] = job.arm.split('/');
    const plain = job.plaintext;
    for (let attempt = 0; attempt < 128; attempt++) {
        const namespace = ['oc2052-v1', job.label, 'codec', attempt].join('/');
        const seed = createHash('sha256').update(namespace).digest().readUInt32BE(0);
        const [key, encode, decode] = codec(family, id, seed, job.frequencies);
        const glyphs = plain.map(encode);
        if (!glyphs.every((row, i) => row && row.length === plain[i].length &&
                row.every((g, t) => Number.isInteger(g) && g >= 0 && g < 83 && (t === 0 || g !== row[t-1])))) continue;
        if (!job.openings.every(([i, j, depth]) =>
                glyphs[i].slice(0, depth).every((g, t) => g === glyphs[j][t]) &&
                glyphs[i][depth] !== glyphs[j][depth])) continue;
        if (plain.some((row, i) => JSON.stringify(row) !== JSON.stringify(decode(glyphs[i])))) continue;
        return {status:'READY', glyphs, key_sha256:hash(key), seed, attempt};
    }
    return {status:'INELIGIBLE', reason:'128 keys failed zero doubles, exact forks or supplied-key roundtrip'};
}

if (process.argv[2] === 'menu') {
    console.log(JSON.stringify(Object.fromEntries(menu)));
} else {
    const jobs = JSON.parse(fs.readFileSync(0, 'utf8'));
    const rows = jobs.map(job => {
        try {
            return {label:job.label, ...generate(job)};
        } catch (error) {
            return {label:job.label, status:'ERROR', reason:String(error)};
        }
    });
    console.log(JSON.stringify(rows));
}
