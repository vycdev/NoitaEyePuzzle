// W698 independent check (Node, no shared code with w698.py).
// Usage, from a folder holding messages.json, trigrams.csv and out/check_inputs.json:
//   node check.cjs            -> out/check.json
// Rebuilds the data and the decks, recomputes every cost by physical deletion from a card list, and gets every
// global-pool score by enumerating all 9! serial orders (depth-first, no pruning). Tiny instances: brute force over
// all orders vs a literal buffer simulation vs the Python DP values.
'use strict';
const fs = require('fs');

const ORDER = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5'];
const NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5'];

// ---- data, rebuilt from the CSV and compared with the JSON
const msgs = JSON.parse(fs.readFileSync('messages.json', 'utf8')).messages;
const csv = fs.readFileSync('trigrams.csv', 'utf8').trim().split(/\r?\n/);
const head = csv[0].split(',');
const iM = head.indexOf('message'), iI = head.indexOf('index'), iV = head.indexOf('value');
const fromCsv = {};
for (const line of csv.slice(1)) {
  const f = line.split(',');
  (fromCsv[f[iM]] = fromCsv[f[iM]] || [])[+f[iI]] = +f[iV];
}
const wire = ORDER.map(k => {
  const a = msgs[k].values.map(Number), b = fromCsv[k];
  if (a.length !== b.length || a.some((v, i) => v !== b[i])) throw new Error('csv/json mismatch ' + k);
  return a;
});
const dealt = wire.map(w => w[0]);

// ---- decks (Number arithmetic is exact: 16807 * (2^31 - 1) < 2^53)
const P = 2147483647;
function makeDecks() {
  let s = 234899046;
  const d = Array.from({ length: 83 }, (_, i) => i);
  let d9 = null;
  for (let i = 82; i >= 1; i--) {
    s = (16807 * s) % P;
    const j = Math.floor((i * s + Math.floor(P / 2)) / P);
    const t = d[i]; d[i] = d[j]; d[j] = t;
    if (i === 74) d9 = d.slice();
  }
  return { d9, d, s };
}
const { d9, d, s: sEnd } = makeDecks();
if (sEnd !== 278659395) throw new Error('end state');
if (d.slice(74).join() !== dealt.join() || d9.slice(74).join() !== dealt.join()) throw new Error('tail');

function frameOf(start, dl) {
  const ds = new Set(dl);
  return wire.map(w => w.slice(start).filter(x => !ds.has(x)));
}
const FR = { F1: frameOf(1, dealt), F3: frameOf(3, dealt) };

// ---- physical-deletion cost of one panel given remaining list + used flags (mutates both)
function runPanel(seq, remaining, used) {
  let mx = 0;
  for (const x of seq) {
    if (used[x]) continue;
    const idx = remaining.indexOf(x);
    if (idx < 0) throw new Error('card not in pack ' + x);
    if (idx + 1 > mx) mx = idx + 1;
    remaining.splice(idx, 1);
    used[x] = 1;
  }
  return mx;
}

// all serial orders, depth first, every leaf visited
function bruteG(panels, pack) {
  const n = panels.length;
  let best = Infinity, nbest = 0, leaves = 0, bestOrder = null;
  const order = [];
  function rec(mask, remaining, used, cur) {
    if (mask === (1 << n) - 1) {
      leaves++;
      if (cur < best) { best = cur; nbest = 1; bestOrder = order.slice(); } else if (cur === best) nbest++;
      return;
    }
    for (let p = 0; p < n; p++) {
      if (mask >> p & 1) continue;
      const r2 = remaining.slice(), u2 = used.slice();
      const c = runPanel(panels[p], r2, u2);
      order.push(p);
      rec(mask | (1 << p), r2, u2, Math.max(cur, c));
      order.pop();
    }
  }
  rec(0, pack.slice(), new Uint8Array(256), 0);
  return { best, nbest, leaves, bestOrder };
}
function physP(panels, pack) {
  let mx = 0;
  const per = [];
  for (const seq of panels) {
    const c = runPanel(seq, pack.slice(), new Uint8Array(256));
    per.push(c);
    if (c > mx) mx = c;
  }
  return { mx, per };
}
function replayOrder(panels, pack, order) {
  const rem = pack.slice(), used = new Uint8Array(256);
  let mx = 0;
  for (const p of order) mx = Math.max(mx, runPanel(panels[p], rem, used));
  return mx;
}
// literal buffer simulation: is every request among the first b remaining cards?
function literalOK(panels, order, pack, b, fresh) {
  let rem = pack.slice(), used = new Set();
  for (const p of order) {
    if (fresh) { rem = pack.slice(); used = new Set(); }
    for (const x of panels[p]) {
      if (used.has(x)) continue;
      const k = rem.indexOf(x);
      if (k < 0 || k >= b) return false;
      rem.splice(k, 1); used.add(x);
    }
  }
  return true;
}
function perms(n) {
  if (n === 0) return [[]];
  const out = [];
  for (const q of perms(n - 1)) for (let i = 0; i <= q.length; i++) out.push([...q.slice(0, i), n - 1, ...q.slice(i)]);
  return out;
}

const inp = JSON.parse(fs.readFileSync('out/check_inputs.json', 'utf8'));
const out = { eye: [], null: [], tiny: {} };
const t0 = Date.now();
let mismatches = 0;

// ---- eye cells
const packs = {
  'D9 fwd': d9.slice(0, 74), 'D9 bwd': d9.slice(0, 74).reverse(),
  'D fwd': d.slice(0, 74), 'D bwd': d.slice(0, 74).reverse(),
};
for (const c of inp.eye_cells) {
  const pack = packs[c.deck + ' ' + c.dir];
  const panels = FR[c.frame];
  let mine, extra = {};
  if (c.policy === 'G') {
    const r = bruteG(panels, pack);
    mine = r.best;
    const orderIdx = c.optimal_order.map(nm => NAMES.indexOf(nm));
    extra = { leaves: r.leaves, optimal_orders: r.nbest, python_order_replay: replayOrder(panels, pack, orderIdx),
              brute_first_optimal: r.bestOrder.map(i => NAMES[i]) };
    if (extra.python_order_replay !== c.score) mismatches++;
  } else {
    const r = physP(panels, pack);
    mine = r.mx; extra = { per_panel: r.per };
  }
  if (mine !== c.score) mismatches++;
  out.eye.push({ ...c, node_score: mine, ...extra });
  console.log(c.deck, c.dir, c.frame, c.policy, 'py', c.score, 'node', mine, ((Date.now() - t0) / 1000).toFixed(1) + 's');
}

// ---- null packs (first 40 per frame), all 9! orders
for (const f of ['F1', 'F3']) {
  for (let k = 0; k < inp.null_packs.length; k++) {
    const pack = inp.null_packs[k];
    const g = bruteG(FR[f], pack).best;
    const p = physP(FR[f], pack).mx;
    if (g !== inp.null_G[f][k]) mismatches++;
    if (p !== inp.null_P[f][k]) mismatches++;
    out.null.push({ frame: f, k, G_py: inp.null_G[f][k], G_node: g, P_py: inp.null_P[f][k], P_node: p });
  }
  console.log('null', f, 'done', ((Date.now() - t0) / 1000).toFixed(1) + 's');
}

// ---- tiny instances
let tinyBad = 0;
for (const t of inp.tiny) {
  const ds = new Set(t.dealt);
  const panels = t.panels.map(p => p.filter(x => !ds.has(x)));
  const n = panels.length;
  const g = Math.max(bruteG(panels, t.pack).best, 1);
  const p = Math.max(physP(panels, t.pack).mx, 1);
  // literal: smallest b that works for some order (G) / natural order with fresh packs (P)
  let litG = null, litP = null;
  const allOrders = perms(n);
  for (let b = 1; b <= t.pack.length && litG === null; b++) if (allOrders.some(o => literalOK(panels, o, t.pack, b, false))) litG = b;
  for (let b = 1; b <= t.pack.length && litP === null; b++) if (literalOK(panels, [...Array(n).keys()], t.pack, b, true)) litP = b;
  if (g !== t.G || p !== t.P || litG !== g || litP !== p) tinyBad++;
}
out.tiny = { instances: inp.tiny.length, disagreements: tinyBad };

// ---- follow-up 1: total depth (sum of ranks), all 9! orders on the eight G eye cells, physical P sums
function runPanelSum(seq, remaining, used) {
  let tot = 0;
  for (const x of seq) {
    if (used[x]) continue;
    const idx = remaining.indexOf(x);
    tot += idx + 1;
    remaining.splice(idx, 1);
    used[x] = 1;
  }
  return tot;
}
function bruteGsum(panels, pack) {
  const n = panels.length;
  let best = Infinity, leaves = 0;
  function rec(mask, remaining, used, cur) {
    if (mask === (1 << n) - 1) { leaves++; if (cur < best) best = cur; return; }
    for (let p = 0; p < n; p++) {
      if (mask >> p & 1) continue;
      const r2 = remaining.slice(), u2 = used.slice();
      rec(mask | (1 << p), r2, u2, cur + runPanelSum(panels[p], r2, u2));
    }
  }
  rec(0, pack.slice(), new Uint8Array(256), 0);
  return { best, leaves };
}
out.fu1 = [];
if (fs.existsSync('out/fu1.json')) {
  const fu = JSON.parse(fs.readFileSync('out/fu1.json', 'utf8'));
  for (const c of fu.cells) {
    const pack = packs[c.deck + ' ' + c.dir];
    const panels = FR[c.frame];
    let mine, leaves = null;
    if (c.policy === 'G') { const r = bruteGsum(panels, pack); mine = r.best; leaves = r.leaves; }
    else mine = panels.reduce((a, seq) => a + runPanelSum(seq, pack.slice(), new Uint8Array(256)), 0);
    if (mine !== c.score) mismatches++;
    out.fu1.push({ deck: c.deck, dir: c.dir, frame: c.frame, policy: c.policy, py: c.score, node: mine, leaves });
    console.log('fu1', c.deck, c.dir, c.frame, c.policy, 'py', c.score, 'node', mine);
  }
}
out.mismatches = mismatches + tinyBad;
out.seconds = (Date.now() - t0) / 1000;
fs.writeFileSync('out/check.json', JSON.stringify(out, null, 1));
console.log('mismatches', out.mismatches, 'tiny', JSON.stringify(out.tiny), 'seconds', out.seconds);
