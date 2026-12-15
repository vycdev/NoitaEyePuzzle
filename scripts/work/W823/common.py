"""Public inputs and general checking utilities. Run at repository root."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time
from functools import lru_cache

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from scripts.work.W714 import inputs as i14
from scripts.work.W754 import inputs as i54
from scripts.work.W735 import w735lib as masks
sys.path.insert(0, str(Path(__file__).resolve().parent))

w21 = i54.prior.w21
tmp = Path('generated/work_W823')
out = Path('results/work/W823')
assert ROOT == i14.ROOT and __debug__
settings = list(itertools.product(i54.STOPS, (1, 3), (0, 1)))
modes = ['off', 'on', 'free']
tiers = ((24, 40, 64), (20, 40, 64))
G, P = 16807, 2147483647


def rng(label):
    return random.Random(f'W823/{label}')


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def save(name, value):
    body = (json.dumps(value, separators=(',', ':'), ensure_ascii=False)+'\n').encode()
    assert len(body) < 1 << 20
    (out / (name+'.json')).write_bytes(body)
    print(name, len(body), flush=True)


def books():
    old, source = i54.books(), i54.prior.sources()
    for lang, text, offsets, meta in i14.books():
        a, b, starts = old[lang]
        assert a == len(source[lang][1]) and text == b
        assert starts == [i for i in offsets if i+80 <= len(b)]
        assert offsets == source[lang][2].tolist()
        yield lang, a, text, offsets, meta


def encode(word, stop, orient, columns, marks):
    """Physical shuffles and optional singleton calls, sequentially."""
    s = stop
    result = []
    for c in word:
        q = list(range(82))
        for i in range(81, 0, -1):
            s = (s*G) % P
            j = (i*s+P//2)//P
            q[i], q[j] = q[j], q[i]
        result.append(q.index(columns[c]) if orient else q[columns[c]])
        for _ in range(marks[c]):
            s = s*G % P
    assert s == stop * pow(G, 81*len(word)+sum(marks[c] for c in word), P) % P
    return bytes(result)


def sd_check(B, wire, frame, n=64):
    msg = list(wire[:frame+n])
    prev = B[0] if frame == 1 else msg[2]
    if msg[frame] == prev:
        return None
    y, err = w21.y_sd(list(B), msg, frame)
    assert err is None and y == masks.sd_trace(list(B), msg[frame:], prev)
    assert masks.sd_encode(list(B), y, prev) == msg[frame:]
    assert w21.enc_sd(list(B), y, frame, msg[:frame]) == msg
    return bytes(y)


@lru_cache(None)
def tables(stop, length=80):
    """Rows for every starting draw number, including unused ones."""
    s = stop
    gen = []
    for i in range(length*82+82):
        s = s*G % P
        gen.append(s)
    tape = np.array(gen, dtype=np.int64)
    rows = np.arange(length*82)
    Q = np.tile(np.arange(82, dtype=np.uint8), (len(rows), 1))
    for i in range(81, 0, -1):
        j = (i*tape[rows+81-i]+P//2)//P
        Q[:, i], Q[rows, j] = Q[rows, j], Q[:, i].copy()
    Qi = np.argsort(Q, axis=1).astype('u1')
    ref = i54.mapset(stop, length)
    for k, tab in [('W', Q), ('I', Qi)]:
        assert np.array_equal(tab[81*np.arange(length)], ref[k][0])
        for t in (0, 1, 31, 63, length-1):
            d = t*82
            alt = masks.shuffles_independent(stop*pow(G, d, P) % P, 1)[0]
            assert np.array_equal(tab[d], alt if k == 'W' else np.argsort(alt))
    return Q, Qi


def line(vals):
    return ' '.join(map(str, vals))+'\n'


def put_book(f, text, starts):
    f.write(line([len(text), len(starts)]))
    f.write(line(text))
    f.write(line(starts))


def put_cell(f, tag, stop, orient, ys, levels=tiers):
    f.write(line([tag, stop, orient]))
    for y, lens in zip(ys, levels, strict=True):
        assert len(y) == lens[-1]
        f.write(line(lens)+line(y))


def parse(text):
    rows = {}
    for line in text.splitlines():
        t, m, *rest = line.split()
        it = iter(rest)
        def take(n):
            return [int(next(it)) for _ in range(n)]
        sides = []
        for p in range(2):
            work = take(4)
            failure = {i: k for i, k in enumerate(take(65)) if k}
            sides.append(dict(work=work, first=failure, hits=[take(3) for h in range(3)]))
        joins = [take(2) for h in range(3)]
        tried = int(next(it))
        cpu = float(next(it))
        assert not list(it)
        slot = rows.setdefault(t, {})
        assert modes[int(m)] not in slot
        slot[modes[int(m)]] = dict(sides=sides, joins=joins, tried=tried, cpu=cpu)
    return rows


def compare(name, cap, verbose=True):
    times, results, logs = {}, [], []
    path = tmp / (name+'.in')
    for route in ['A', 'B']:
        log = tmp / (name+route+'.txt')
        start = time.perf_counter()
        def limit():
            resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
        with path.open('rb') as f:
            p = subprocess.run([tmp/'decision', route, str(cap), log], stdin=f,
                               capture_output=True, preexec_fn=limit)
        assert p.returncode == 0, p.stderr[-2000:]
        times[route] = [float(p.stderr.split()[-1]), time.perf_counter()-start]
        if verbose:
            print(name, route, times[route], flush=True)
        results.append(parse(p.stdout.decode()))
        logs.append(log.read_bytes())
    assert logs[0] == logs[1]
    a, b = results
    assert a.keys() == b.keys()
    for tag in a:
        assert a[tag].keys() == b[tag].keys() == set(modes)
        for key in modes:
            x, y = a[tag][key], b[tag][key]
            assert x['joins'] == y['joins'] and x['tried'] == y['tried']
            x['cpu_B'] = y['cpu']
            for side, other in zip(x['sides'], y['sides'], strict=True):
                assert side['hits'] == other['hits'], (tag, key, side, other)
                if key != 'free':
                    assert side['first'] == other['first']
                else:
                    side['pair_drop'] = side['first']
                    side['first'] = other['first']
                side['work'].append(other['work'][0])
    return a, dict(times=times, input_sha=sha(path.read_bytes()),
                   support_sha=sha(logs[0]), cells=len(a))
