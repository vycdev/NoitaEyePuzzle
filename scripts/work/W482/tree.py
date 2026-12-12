"""One-swap tree constraints, without a supplied reader bank."""
from pathlib import Path
import hashlib
import json
import sys
from itertools import chain, combinations
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W447'))
import screen as w
from model import read_trace, inverse

TMP = ROOT / 'generated/work_W482'
OUT = ROOT / 'results/work/W482'
STAGES = 'pair repeats chart size legal'.split()


def save(path, data):
    path.write_text(json.dumps(data, separators=(',', ':'), sort_keys=True) + '\n')


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return [path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest()]


def canonical(seq):
    ids = {}
    return bytes(ids.setdefault(x, len(ids)) for x in seq)


def flatten(rows):
    return list(chain.from_iterable(rows))


def decode(base, reset, wires):
    # Before step t deck = H reset B^t. Reverse names through H, then
    # reset, then B^(t+1). Update H by exchanging guard and emission.
    powers = list(range(len(base)))
    back = [inverse(reset) for _ in wires]  # reset^-1 H^-1
    rows = [[] for _ in wires]
    for column in zip(*wires):
        powers = [powers[b] for b in base]
        locate = inverse(powers)
        for glyph, table, row in zip(column, back, rows):
            row.append(locate[table[glyph]])
            guard = table.index(powers[0])
            table[glyph], table[guard] = table[guard], table[glyph]
    return rows


def replay(base, reset, wires, rows):
    for wire, row in zip(wires, rows):
        assert w.emit_physical(base, reset, row) == list(wire)


def audit(base, reset, wires, rows):
    ib, ir = inverse(base), inverse(reset)
    assert rows == [read_trace(ib, ir, wire) for wire in wires]


def pairwise(rows, depths):
    return all(rows[a][0] != rows[b][0] and
               rows[a][1:d+1] == rows[b][1:d+1] and
               rows[a][d+1] != rows[b][d+1] for a, b, d in depths)


def pair_check(rows, depths):
    return len(set(x[0] for x in rows)) == len(rows) and all(
        w.common_prefix(rows[a][1:], rows[b][1:]) == d for a, b, d in depths)


def constraints(body, classes):
    chart = {}
    for c, site in zip(classes, body):
        if chart.setdefault(c, site) != site:
            return False, False
    return True, len(set(chart.values())) == len(chart)


def legal(base, rows, capacity):
    used = set(flatten(rows))
    return len(used) <= capacity, not used.intersection((0, base.index(0)))


def swaps(classes, depths, n=9, width=25):
    starts = [1 + max(d for a, b, d in depths if i in (a, b)) for i in range(n)]
    suffix = [i*width+t for i in range(n) for t in range(starts[i], width)]
    table = {}
    seq = list(classes)
    for i, j in combinations(suffix, 2):
        if seq[i] == seq[j]:
            continue
        seq[i], seq[j] = seq[j], seq[i]
        key = canonical(seq)
        if key != classes:
            table.setdefault(key, []).append((i, j))
        seq[i], seq[j] = seq[j], seq[i]
    return table


def score(packet, bases, check=True):
    reset, wires, depths = (packet[k] for k in ('reset','wires','depths'))
    classes = bytes(packet['classes'])
    wrong = swaps(classes, depths)
    renamed = [26-c for c in classes]
    result = {k: [] for k in STAGES + ['pair_size','pair_sites','pair_legal',
                                        'pair_injective','repeat_legal','chart_sites','wrong']}
    for idx, base in enumerate(bases):
        rows = decode(base, reset, wires)
        pair = pairwise(rows, depths)
        if check:
            audit(base, reset, wires, rows)
            assert pair == pair_check(rows, depths)
        if not pair:
            continue
        replay(base, reset, wires, rows)
        result['pair'].append(idx)
        body = flatten(r[1:] for r in rows)
        repeats, chart = constraints(body, classes)
        injective = constraints(classes, body)[0]
        size, sites = legal(base, rows, 27)
        key = canonical(body)
        assert chart == (key == classes) == (injective and repeats)
        assert (repeats, chart) == constraints(body, renamed)
        if size and sites and key in wrong:
            result['wrong'].append([idx, wrong[key]])
        tests = dict(repeats=repeats, chart=chart, size=chart and size,
                     legal=chart and size and sites, pair_size=size, pair_sites=sites,
                     pair_legal=size and sites, pair_injective=injective,
                     repeat_legal=repeats and size and sites, chart_sites=chart and sites)
        for name, flag in tests.items():
            if flag:
                result[name].append(idx)
    result['variants'] = [sum(map(len, wrong.values())), len(wrong)]
    return result
