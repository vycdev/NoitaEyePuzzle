// Independent certificate replay (Node.js; no code shared with the C++ search or the Python replay).
// usage: node checkcert.mjs problem.json certs.txt   -> prints JSON {closed, other, kraft_complete}
import fs from 'node:fs';
import readline from 'node:readline';

const [, , probPath, certPath] = process.argv;
const P = JSON.parse(fs.readFileSync(probPath, 'utf8'));
const { ev, d, order, mode, m } = P;
const word = P.word || null;
const symmetric = P.symmetric !== false;
const n = 82;
const nv = 3 * n + (mode === 1 ? m : 0);   // T[0..n), H0[n..2n), H1[2n..3n), W[3n..)
const acc = new Int32Array(nv);
const touched = [];
const sel = new Int8Array(n).fill(-1);
let closed = 0, other = 0;
const paths = [];
let kraft = 0n;
const DEPTH = 100n;

function fail(msg, line) { console.error('FAIL', msg, line.slice(0, 200)); process.exit(3); }

const rl = readline.createInterface({ input: fs.createReadStream(certPath), crlfDelay: Infinity });
for await (const line of rl) {
  if (!line) continue;
  const parts = line.split(' ');
  const kind = parts[0], bits = parts[1] || '';
  paths.push(bits);
  kraft += 1n << (DEPTH - BigInt(bits.length));
  if (kind !== 'C') { other++; continue; }
  sel.fill(-1);
  for (let i = 0; i < bits.length; i++) sel[order[i]] = bits.charCodeAt(i) - 48;
  let c0 = 0;
  for (let k = 2; k < parts.length; k++) {
    const tok = parts[k];
    const ci = tok.indexOf(':');
    const e = +tok.slice(0, ci), c = +tok.slice(ci + 1);
    const [t, a, s, o] = ev[e];
    const b = sel[s];
    if (b < 0) fail('selector undecided', line);
    acc[a] += c; touched.push(a);
    const h = (b ? 2 * n : n) + o;
    acc[h] -= c; touched.push(h);
    let k0 = d[t];
    if (mode === 1) { const wcol = 3 * n + (t % m); acc[wcol] -= c; touched.push(wcol); }
    else k0 += word[t % m];
    c0 += c * k0;
  }
  for (const x of touched) { if (((acc[x] % 3) + 3) % 3 !== 0) fail('unknown does not cancel', line); acc[x] = 0; }
  touched.length = 0;
  if (((c0 % 3) + 3) % 3 === 0) fail('constant cancels', line);
  closed++;
}
paths.sort();
for (let i = 1; i < paths.length; i++) if (paths[i].startsWith(paths[i - 1])) fail('not prefix-free', paths[i]);
if (symmetric) for (const p of paths) if (p[0] !== '0') fail('first bit not 0', p);
const full = symmetric ? (1n << (DEPTH - 1n)) : (1n << DEPTH);
console.log(JSON.stringify({ closed, other, kraft_complete: kraft === full }));
