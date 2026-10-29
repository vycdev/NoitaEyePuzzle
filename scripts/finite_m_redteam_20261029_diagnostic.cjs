'use strict';
// Optional post-seal component audit. Only the pre-step82 factory/source are imported.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'results/finite_m_redteam_20261029');
const seen = new Set();
const read = fs.readFileSync;
fs.readFileSync = function(p, ...args) {
  const s = path.resolve(String(p));
  if (s.includes('/scratch/') || s.includes('EYE_') || s.endsWith('/data/derived/messages.json'))
    throw Error('Forbidden diagnostic read: ' + s);
  seen.add(s);
  return read.call(this, p, ...args);
};
for (const name of ['writeFileSync', 'appendFileSync', 'mkdirSync']) {
  const original = fs[name];
  fs[name] = function(p, ...args) {
    if (!path.resolve(String(p)).startsWith(out + path.sep)) throw Error('Non-owned write');
    return original.call(this, p, ...args);
  };
}
process.env.NOITA_DATA_ROOT = '/Users/vycdev/code/NoitaEyePuzzle';
const oldSource = require('./mixing_dial_confirmation_20261029.cjs'); // step76
const oldFactory = require('./mixing_dial_flatness_20261029.cjs'); // step75
const books = require('./repetition_structure_20261029.cjs');
const oldEncoder = require('./family_discrimination_20261027.cjs');
const jobs = JSON.parse(fs.readFileSync(path.join(out, 'generated/diagnostic_jobs.json')));
const dest = path.join(out, 'generated/diagnostic_old_components.jsonl');
const fd = fs.openSync(dest, 'w');
for (const trial of jobs) {
  const source = oldSource.totalEye(trial, .6);
  const oldAlphabet = source.alphabet;
  const newAlphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + (trial%9 < 3 ? '' : 'ÅÄÖ') + ' ';
  const pt = source.pt.map(row => row.map(x => newAlphabet.indexOf(oldAlphabet[x])));
  for (const law of ['m8', 'm12', 'm16', 'm20']) {
    const k = oldFactory.makeKey(+law.slice(1), oldAlphabet.length, trial);
    // Relabel letter names only. Physical deck/shuffle/actions are unchanged.
    const index = [...newAlphabet].map(ch => oldAlphabet.indexOf(ch));
    const key = {D:k.deck, S:k.S, R:index.map(x=>k.read[x]), U:index.map(x=>k.actions[x]), law};
    const S = source.pt.map(row=>oldEncoder.encode(k,row));
    fs.writeSync(fd, JSON.stringify({trial, law, plaintext:pt, key, S})+'\n');
  }
}
fs.closeSync(fd);
const bookRows = books.load().map(b => ({book:b.book,
  length:b.text.length,
  normalized_utf8_sha256:crypto.createHash('sha256').update(b.text).digest('hex')}));
fs.writeFileSync(path.join(out, 'DIAGNOSTIC_OLD_IO.json'), JSON.stringify({
  reads:[...seen].sort(),
  loaded_modules:Object.keys(require.cache).filter(p=>p.startsWith(root+'/scripts/')).map(p=>({
    path:path.relative(root,p), sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
  })), books:bookRows, old_component_packets:jobs.length*4,
  no_step82_to97_module:true
}, null, 2)+'\n');
console.log(JSON.stringify({old_component_packets:jobs.length*4}));
