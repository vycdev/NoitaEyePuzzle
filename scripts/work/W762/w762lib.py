"""W762: seeded-clock version of W738's ternary two-table spelling cells.

Family (q=3): 27 letters x 3 tags + one spare spelling (82 ranks). Unknown letter grouping, binary selector
L(letter), two tables H0,H1: letters -> GF(3), tag T(rank). For every panel and payload clock t>=2:
    T(y[t]) = k[t] + H_b(y[t-3+j]),  b = L(y[t-j]),  k[t] = d[t] + w[t mod m]  (mod 3)
with d the continuing Park-Miller digit stream (R(3) or F(3), one draw per payload clock from t=0) and w a
period-m ternary word (explicit unknown columns) or a literal keyword code-point stream.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get('W762_REPO', HERE / 'repo' if (HERE / 'repo').is_dir() else HERE.parents[2]))  # repo root
sys.path.insert(0, str(REPO / 'scripts' / 'work' / 'W713'))
import frames  # noqa: E402  W713 packet builder, unchanged

P = 2147483647
EXE = os.environ.get('W762_EXE', str(HERE / 'w762.exe'))
STOP9, STOP82, SINGLE = 1465118639, 278659395, 1914101305
KEYWORDS = ("NOITA", "SAMPO", "LUMIKKI", "SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI",
            "KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE")   # W709 w709lib.KEYWORDS
# machine cells: (deck, frame, lag j); all U1 (rotate), q=3. F2 = c3 start, F3 = c1 start.
CELLS = [('D9', 'F2', 1), ('D9', 'F2', 2), ('D9', 'F3', 1), ('D9', 'F3', 2), ('D', 'F3', 1)]
STOPS = {'D9': [('S9', STOP9)], 'D': [('S82', STOP82), ('S83', SINGLE)]}
FNS = ('R', 'F')


def digit(fn, s):
    if fn == 'R':
        return (2 * s + P // 2) // P       # R(3) = floor(((3-1)s + floor(p/2))/p)
    return 3 * s // P                      # F(3) = floor(3s/p)


def stream(stop, fn, n):
    s, out = stop, []
    for _ in range(n):
        s = s * 16807 % P
        out.append(digit(fn, s))
    return out


def kw_word(word):
    return [ord(c) % 3 for c in word]


def events(y, j):
    """(payload clock t, tag rank a, selector rank s, table-input rank o) for t>=2."""
    return [(t, r[t], r[t - j], r[t - 3 + j]) for r in y for t in range(2, len(r))]


def eye_packet(deck, frame):
    msgs = frames.inputs()
    y, bad = frames.packet(frames.decks()[deck], frame, 1, msgs)
    assert not bad
    return y


def order_of(ev, n=82):
    """Static branch order: greedy, most events touching already-touched tag/table-input ranks first."""
    by = {}
    for e in ev:
        by.setdefault(e[2], []).append(e)
    sel = sorted(by, key=lambda r: (-len(by[r]), r))
    order, ta, ho = [], set(), set()
    rest = set(sel)
    first = sel[0]
    while rest:
        if not order:
            r = first
        else:
            r = max(rest, key=lambda r: (sum((e[1] in ta) + (e[3] in ho) for e in by[r]), len(by[r]), -r))
        order.append(r)
        rest.discard(r)
        for e in by[r]:
            ta.add(e[1])
            ho.add(e[3])
    # ranks never used as a selector but appearing elsewhere get branched last (they add no events)
    seen = {x for e in ev for x in (e[1], e[3])}
    order += sorted(seen - set(order))
    return order


def solve(ev, d, n=82, period=None, word=None, cap=5_000_000, secs=1800.0, leafdim=14, cert=None,
          fixed=None, order=None, stop_first=1):
    """period=m: m free word columns. word=list: literal word (fixed). Returns the solver's JSON."""
    assert (period is None) != (word is None)
    mode, m, wv = (1, period, []) if period is not None else (0, len(word), list(word))
    nt = max(e[0] for e in ev) + 1
    d = list(d[:nt])
    assert len(d) == nt
    order = order if order is not None else order_of(ev, n)
    fx = fixed if fixed is not None else [-1] * n
    lines = [f'{n} {len(ev)} {nt} {mode} {m} {cap} {secs} {leafdim} {stop_first} {cert or "-"}',
             ' '.join(map(str, d)), ' '.join(map(str, wv)) if wv else '',
             f'{len(order)} ' + ' '.join(map(str, order)), ' '.join(map(str, fx))]
    lines += [f'{t} {a} {s} {o}' for t, a, s, o in ev]
    out = subprocess.run([EXE], input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


ARMS = [('lit', 'ZERO', [0])] + [('lit', kw, kw_word(kw)) for kw in KEYWORDS] + \
       [('per', f'm{m}', m) for m in range(1, 13)]


def run_arm(ev, d, order, arm, certfile, cap=5_000_000, secs=1800.0):
    """One run with certificate replay. Witnesses are replayed and dropped (memory only)."""
    import checkcert
    kind, name, val = arm
    if kind == 'lit':
        r = solve(ev, d, word=val, cap=cap, secs=secs, cert=certfile, order=order)
        mode, m, word = 0, len(val), val
    else:
        r = solve(ev, d, period=val, cap=cap, secs=secs, cert=certfile, order=order)
        mode, m, word = 1, val, None
    r['arm'] = name
    if r['status'] == 'EXCLUDED':
        if os.environ.get('W762_CHECKER') == 'node':
            prob = certfile + '.json'
            json.dump(dict(ev=ev, d=list(d), order=order, mode=mode, m=m, word=word), open(prob, 'w'))
            out = subprocess.run(['node', str(HERE / 'checkcert.mjs'), prob, certfile], capture_output=True,
                                 text=True)
            os.remove(prob)
            r['cert'] = json.loads(out.stdout) if out.returncode == 0 else dict(kraft_complete=False, other=-1,
                                                                                error=out.stderr[:300])
            r['cert']['checker'] = 'node'
        else:
            r['cert'] = checkcert.check(certfile, ev, d, order, mode, m, word=word)
        if not r['cert']['kraft_complete'] or r['cert']['other']:
            r['status'] = 'UNKNOWN_CERT'
    wit = r.pop('witness', None)
    if wit is not None:
        r['witness_forced'] = forced_summary(ev, d, wit, mode, m, word)
    if os.path.exists(certfile):
        os.remove(certfile)
    return r


def forced_summary(ev, d, wit, mode, m, word):
    """Replay a surviving witness (event equations) and report only counts; nothing is kept."""
    L, T, H0, H1 = wit['L'], wit['T'], wit['H0'], wit['H1']
    seen = {}
    for t, a, s, o in ev:
        v = (T[a] - (H1 if L[s] else H0)[o] - d[t]) % 3
        if mode == 0:
            assert v == word[t % m] % 3
        else:
            assert seen.setdefault(t % m, v) == v
    return dict(replayed_events=len(ev))
