"""W745N: run the W700 -> W724 -> W745 swap-tape pipeline on the eyes or on one null.

Usage (inside WSL, any cwd):  python3 -B run.py <kind> <index>
  kind = eye | relabel | deal
Stages and budgets are those of W745 (rebuild cap 1470 CPU s, rebuild+pair filter
and rebuild+physical confirmation <= 1780 CPU s each, two-reader decision 1400 CPU s,
200,000 splits per interval, stop at the first verified witness).
The eye run additionally asserts every W745/W724/W700 receipt number.
No witness, advance list, count table or reader string is written anywhere:
advances cross an anonymous pipe to verify() exactly as in W745 decision.py.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv, hashlib, json, math, os, random, re, resource, subprocess, sys, time

HOME = Path.home() / 'w745n'
SRC = HOME / 'src'          # extracted origin/main subset (data, receipts)
P_MOD = 2147483647
EYE_SEED = 234899046
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
FAMILY_SEED = {'relabel': 7450001, 'deal': 7450002}   # fixed before any null ran


def deal(seed):
    s = seed; d = list(range(83)); moves = []
    for a in range(82, 0, -1):
        s = (16807 * s) % P_MOD
        b = (a * s + (P_MOD - 1) // 2) // P_MOD
        d[a], d[b] = d[b], d[a]
        moves.append((a, b))
    return d, moves


def turn_order(moves):
    perm = list(range(83))
    for a, b in moves:
        if b: perm[a], perm[b] = perm[b], perm[a]
    seen = [0] * 83; L = 1
    for x in range(83):
        if not seen[x]:
            c = 0; y = x
            while not seen[y]: seen[y] = 1; y = perm[y]; c += 1
            L = L * c // math.gcd(L, c)
    return L


def eye_lines():
    data = json.loads((SRC / 'data/derived/messages.json').read_text())['messages']
    v = {k: [] for k in NAMES}
    with (SRC / 'data/derived/trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            row = v[x['message']]
            assert len(row) == int(x['index'])
            row.append(int(x['digits_base5'], 5))
            assert row[-1] == int(x['value'])
    wires = [v[k] for k in NAMES]
    assert wires == [data[k]['values'] for k in NAMES]
    d, _ = deal(EYE_SEED)
    assert [w[0] for w in wires] == d[74:] and sum(map(len, wires)) == 1036
    assert all(w[1:3] == [66, 5] for w in wires)
    return wires


def deal_seeds(n):
    """Uniform Park-Miller states in 1..p-1 from Random(7450002), in order.
    A state is replaced by the next draw only if its turn period is not
    usable by the unchanged bitset code (turns % 32 == 0, i.e. ticks % 64 == 0,
    or turns < 8). Replacements are recorded."""
    rng = random.Random(FAMILY_SEED['deal'])
    out = []; skipped = []
    while len(out) < n:
        s = rng.randrange(1, P_MOD)
        T = turn_order(deal(s)[1])
        if T % 32 == 0 or T < 8: skipped.append((s, T)); continue
        out.append((s, T))
    return out, skipped


def relabel_perm(k):
    rng = random.Random(FAMILY_SEED['relabel'])
    for _ in range(k + 1):
        perm = list(range(83)); rng.shuffle(perm)
    return perm


def setup(kind, k):
    wires = eye_lines()
    if kind == 'eye':
        return wires, EYE_SEED, 4484, 'eye', {}
    if kind == 'relabel':
        perm = relabel_perm(k)
        w = [[perm[x] for x in line] for line in wires]
        return w, EYE_SEED, 4484, 'relabel', {'perm_sha256': hashlib.sha256(bytes(perm)).hexdigest()[:16]}
    if kind == 'deal':
        seeds, _ = deal_seeds(k + 1)
        s, T = seeds[k]
        return wires, s, T, 'deal_%d' % s, {'seed': s}
    raise SystemExit('kind')


def child_cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def run(cmd, inp=None, timeout=None, cwd=None):
    c0 = child_cpu(); w0 = time.monotonic()
    p = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=timeout, cwd=cwd)
    return p, child_cpu() - c0, time.monotonic() - w0


def verify(wires, block, t0, seed, ticks, null, advances):
    """W745 decision.py verify(), with the deal seed and period as parameters.
    Card lists and direct swaps, then re-encoding by slot maps. No trie code."""
    dr, step, lo, i = block
    f = 1 + 2 * (i // 2)
    d, moves = deal(seed)
    moves = moves[::dr]
    allowed = {1 + ((lo - 1 + n * step) % 82) for n in range(37)}
    assert len(allowed) == 37
    function = {}; hits = Counter(); other = defaultdict(set); branches = defaultdict(set)
    last_owner = {}; prefixes = set(); slots = []
    zero = full = wraps = events = num = cross = 0
    for m, line in enumerate(wires):
        if not null:
            assert d[74 + m] == line[0]
            if f == 3: assert line[1:3] == [66, 5]
        pack = d[:]
        if i % 2:
            j = pack.index(line[f - 1])
            pack[0], pack[j] = pack[j], pack[0]
        def adv(start, amount):
            for t in range(start, start + amount):
                a, b = moves[t % 82]
                if b: pack[a], pack[b] = pack[b], pack[a]
        adv(0, t0)
        t = t0; prev = 0; seq = []
        for j in range(f, len(line)):
            r = pack.index(line[j])
            assert r in allowed
            pack[0], pack[r] = pack[r], pack[0]
            seq.append(r); events += 1
            if j + 1 == len(line): break
            key = (prev, r)
            k = advances[num]
            assert 0 <= k <= 82
            assert function.setdefault(key, k) == k
            hits[key] += 1
            if key in last_owner and last_owner[key] != m: cross += 1
            last_owner[key] = m
            other[r].add(k)
            prefix = tuple(seq); prefixes.add(prefix); branches[key].add(prefix)
            zero += k == 0; full += k == 82
            wraps += t // ticks != (t + k) // ticks
            adv(t, k); t += k; prev = r; num += 1
        slots.append(seq)
    assert num == len(advances)
    def product(offset, length):
        image = list(range(83))
        for kk in range(offset, offset + length):
            a, b = moves[kk % 82]
            if b: image = [b if x == a else a if x == b else x for x in image]
        return image
    turn = product(0, 82)
    warm = list(range(83))
    for _ in range(t0 // 82): warm = [turn[x] for x in warm]
    tail = product(0, t0 % 82)
    warm = [tail[x] for x in warm]
    for m, seq in enumerate(slots):
        out = wires[m][:f]
        pos = [d.index(c) for c in range(83)]
        if i % 2:
            a, b = out[-1], d[0]
            pos[a], pos[b] = pos[b], pos[a]
        pos = [warm[x] for x in pos]
        prev = 0; t = t0
        for j, r in enumerate(seq):
            c = pos.index(r); out.append(c)
            held = pos.index(0)
            pos[held], pos[c] = r, 0
            if j + 1 < len(seq):
                k = function[prev, r]
                image = product(t % 82, k)
                pos = [image[x] for x in pos]
                prev = r; t += k
        assert out == wires[m]
    return dict(phase=t0, events=events, advances=num, visits=len(prefixes),
                unique=len(function), distinct=len(other),
                changed=sum(len(s) > 1 for s in other.values()), wraps=wraps,
                zero=zero, full=full, cross=cross,
                repeat_count=num - len(function), repeating_pairs=sum(v > 1 for v in hits.values()),
                repeated_across_prefixes=sum(len(v) > 1 for v in branches.values()),
                largest_multiplicity=max(hits.values()))


def main(kind, k):
    wires, seed, turns, label, extra = setup(kind, k)
    ticks = 82 * turns
    null = kind != 'eye'
    name = 'eye' if kind == 'eye' else '%s%02d' % (kind, k)
    cwd = HOME / 'runs' / name
    gen = cwd / 'generated' / 'run'
    gen.mkdir(parents=True, exist_ok=True)
    out = cwd / 'result.json'
    rec = dict(name=name, kind=kind, index=k, turns=turns, ticks=ticks, **extra)
    data = ''.join(' '.join(map(str, [len(w), *w])) + '\n' for w in wires)
    rec['input_sha256'] = hashlib.sha256(data.encode()).hexdigest()[:16]
    rec['c0_equals_deal_tail'] = [w[0] for w in wires] == deal(seed)[0][74:]
    if kind == 'deal':
        bindir = HOME / 'bin' / ('deal_%d' % seed)
        if not (bindir / 'decide').exists():
            p, cpu, wall = run(['bash', str(HOME / 'scripts/build.sh'), str(HOME / 'pt'), str(bindir), str(seed), str(turns), '1',
                                'rebuild', 'pair', 'paircheck', 'decide'])
            assert p.returncode == 0, p.stderr[-2000:]
    else:
        bindir = HOME / 'bin' / ('eye' if kind == 'eye' else 'relabel')
    stage = {}
    def finish(outcome, where):
        rec['outcome'] = outcome; rec['decided_at'] = where; rec['stage'] = stage
        rec['cpu_total'] = round(sum(v.get('cpu', 0) for v in stage.values()), 3)
        out.write_text(json.dumps(rec, indent=1) + '\n')
        print(json.dumps(rec), flush=True)
        return rec
    # Stage 1: W700 history viability (W724 rebuild).
    p, cpu, wall = run([str(bindir / 'rebuild')], data, timeout=4000, cwd=cwd)
    if p.returncode == 2:
        stage['history'] = dict(cpu=round(cpu, 3), wall=round(wall, 1), status='cap')
        return finish('UNKNOWN', 'history_cap')
    assert p.returncode == 0, p.stderr[-3000:]
    seen = {}; blocks = []
    for line in p.stdout.splitlines():
        key, *a = line.split()
        if key == 'seconds': seconds = float(a[0]); continue
        if key == 'block':
            dr, step, lo, i, n, *t = map(int, a)
            assert n == len(t) > 0 and t == sorted(set(t)) and 0 <= t[0] <= t[-1] < ticks
            blocks.append((n, dr, step, lo, i, t))
        else:
            assert key == 'total'
            dr, i, *counts = map(int, a)
            seen[dr, i] = counts
    assert len(seen) == 8
    totals = list(map(sum, zip(*seen.values())))
    if kind == 'eye':
        expected = {}
        for dr in (1, -1):
            c = json.loads((SRC / ('results/work/W700/history_%d.json' % dr)).read_text())
            for f, h, w, tested, *v in c['rows']:
                if w == 37: expected[dr, f - 1 + h] = v
        assert seen == expected
        assert totals == [1192, 2943537, 198, 95382, 0, 0]
    assert len(blocks) == totals[2] and sum(r[0] for r in blocks) == totals[3]
    stage['history'] = dict(cpu=round(cpu, 3), self_cpu=seconds, wall=round(wall, 1),
                            independent_blocks=totals[0], independent_starts=totals[1],
                            shared_blocks=totals[2], shared_starts=totals[3],
                            clock_blocks=totals[4], clock_starts=totals[5])
    if not blocks:
        return finish('NOFIT', 'history')
    blocks.sort(key=lambda r: r[0])
    with (gen / 'phases').open('w') as f:
        print(len(blocks), file=f)
        for n, dr, step, lo, i, t in blocks:
            print(dr, step, lo, i, n, *t, file=f)
    # Stage 2: W724 pair filter, then its physical confirmation, each <= 1780 - rebuild CPU.
    budget = 1780 - seconds
    p, cpu, wall = run([str(bindir / 'pair'), str(budget)], data, timeout=4000, cwd=cwd)
    stage['pair'] = dict(cpu=round(cpu, 3), wall=round(wall, 1))
    if p.returncode == 2:
        stage['pair']['status'] = 'cap'
        return finish('UNKNOWN', 'pair_cap')
    assert p.returncode == 0, p.stderr[-3000:]
    (gen / 'pair.log').write_text(p.stdout)
    by = [[] for _ in blocks]; todo = []
    for s in p.stdout.splitlines()[:-1]:
        b, l, h, tag, *_ = s.split()
        b, l, h = map(int, (b, l, h))
        assert len(tag) == h - l + 1
        by[b].extend(enumerate(tag, l))
        for m in re.finditer(r'\?+', tag):
            todo.append((m.end() - m.start(), b, l + m.start(), l + m.end() - 1))
    agg = Counter()
    for b, (n, dr, step, lo, i, t) in enumerate(blocks):
        assert t == [q for q, _ in by[b]]
        agg.update(c for _, c in by[b])
    stage['pair'].update(group_rejected=agg['G'], single_rejected=agg['S'], unresolved=agg['?'],
                         unresolved_blocks=len(set(x[1] for x in todo)), intervals=len(todo),
                         max_width=max(todo)[0] if todo else 0)
    p, cpu, wall = run([str(bindir / 'paircheck'), str(budget)], data, timeout=4000, cwd=cwd)
    stage['paircheck'] = dict(cpu=round(cpu, 3), wall=round(wall, 1))
    if p.returncode == 2:
        stage['paircheck']['status'] = 'cap'
        return finish('UNKNOWN', 'paircheck_cap')
    assert p.returncode == 0, p.stderr[-3000:]
    last = p.stdout.split()
    rejected = int(last[last.index('rejected') + 1])
    assert rejected == agg['G'] + agg['S'], (rejected, agg)
    stage['paircheck']['confirmed'] = rejected
    if kind == 'eye':
        assert agg == Counter({'G': 51036, 'S': 391, '?': 43955}) and rejected == 51427
        assert len(set(x[1] for x in todo)) == 116 and len(todo) == 1062
    if not todo:
        return finish('NOFIT', 'pair')
    with (gen / 'order').open('w') as f:
        for n, b, l, h in sorted(todo):
            print(b, l, h, file=f)
    order = [tuple(map(int, row.split())) for row in (gen / 'order').read_text().splitlines()]
    # Stage 3: W745 joint two-reader decision, conflict-directed, stop at first verified witness.
    c0 = child_cpu(); w0 = time.monotonic()
    rd, wr = os.pipe()
    rows = []; summary = None; verification = None; ncpu = None
    with os.fdopen(rd, 'rb') as pipe:
        with subprocess.Popen([str(bindir / 'decide'), str(wr)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              pass_fds=(wr,), text=True, cwd=cwd) as proc:
            os.close(wr)
            proc.stdin.write(data); proc.stdin.close()
            for line in proc.stdout:
                key, *fields = line.split()
                if key == 'verified':
                    summary = list(map(int, fields))
                elif key == 'range':
                    b, l, h = map(int, fields[:3])
                    assert (b, l, h) == order[len(rows)]
                    if fields[3] == 'yes':
                        assert l <= summary[0] <= h
                        blk = blocks[b]
                        verification = verify(wires, (blk[1], blk[2], blk[3], blk[4]), summary[0], seed, ticks, null,
                                              advances=pipe.read())
                        assert summary == list(verification.values())[:11]
                        verification['block'] = [blk[1], blk[2], blk[3], blk[4]]
                        verification['w724_block'] = b
                    rows.append(fields)
                else:
                    assert key == 'end' and int(fields[0]) == len(rows)
                    ncpu = float(fields[1])
            rc = proc.wait()
    assert rc == 0
    st = Counter()
    for b, l, h, status, *_ in rows: st[status] += int(h) - int(l) + 1
    stage['decide'] = dict(cpu=round(child_cpu() - c0, 3), self_cpu=ncpu, wall=round(time.monotonic() - w0, 1),
                           intervals_visited=len(rows), intervals_total=len(order),
                           starts_no=st['no'], starts_cap=st['cap'], starts_time=st['time'],
                           splits=sum(int(r[4]) for r in rows),
                           first_rows=[r[:6] for r in rows[:5]])
    if verification is not None:
        rec['witness_summary'] = verification
        if kind == 'eye':
            assert [tuple(map(int, r[:3])) + (r[3],) for r in rows] == [(4, 61380, 61380, 'no'), (24, 154946, 154946, 'no'),
                                                                     (24, 338790, 338790, 'yes')], rows
        return finish('FIT', 'decide')
    if st['cap'] or st['time'] or len(rows) < len(order):
        return finish('UNKNOWN', 'decide_cap')
    return finish('NOFIT', 'decide')


if __name__ == '__main__':
    assert __debug__
    if sys.argv[1] == 'seeds':
        seeds, skipped = deal_seeds(int(sys.argv[2]))
        print(json.dumps(dict(seeds=seeds, skipped=skipped)))
    else:
        main(sys.argv[1], int(sys.argv[2]))
