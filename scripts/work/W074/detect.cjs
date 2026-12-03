'use strict';

// Pipe-only adapter for the existing detector. Its CLI replay is never invoked.
const readline = require('node:readline');
const { detect } = require('../../isomorph_selection_matched_20261028.cjs');

const input = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
input.on('line', line => {
    const result = detect(JSON.parse(line));
    const endpoints = result.canonical.map(window => [
        window.i, window.j, window.start, window.end, window.other_start, window.other_end,
    ]);
    process.stdout.write(JSON.stringify({ cuts: result.cuts, endpoints }) + '\n');
});
