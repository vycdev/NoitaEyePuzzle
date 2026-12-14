"""W770 inputs: the 12 W721 rank traces, verified as in W732 (JSON vs CSV digits vs physical rows,
deal from identity, c0, 66,5, opening triples, independent physical replay). Writes clock tables.
Run from the mini root: python -I scripts/work/W770/traces.py"""
import hashlib, json, sys, os
from pathlib import Path
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[3]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT/'scripts/work/W713'))
import frames
sys.path.pop(0)
LIB = ROOT/'scripts/work/W721/w721lib.py'
src = LIB.read_text().split('# ---------------------------------------------------------------- hypotheses')[0]
scope = {}
exec(compile(src.replace('import numpy as np', ''), str(LIB), 'exec'), scope)
w = SimpleNamespace(**scope)
STOPS = {'D9': (1465118639,), 'D': (278659395, 1914101305)}
RULES = [(base, rule) for rule in w.YRULES for base in STOPS]

def name(base, rule):
    return '-'.join((base, *rule))

def physical(base, rule, msg):
    # Independent forward replay (W732 common.physical).
    k, frame = rule
    start = w.start_of(k, frame)
    top = 5 if start == 3 else base[0]
    index = {x: i for i, x in enumerate(base)}
    tail = base[1:]
    if start == 3 and top != base[0]:
        tail[index[top]-1] = base[0]
    out = []
    for x in msg[start:]:
        assert x != top
        if k == 'SD':
            y = index[x] - (index[top] < index[x])
        else:
            y = tail.index(x)
            tail[y] = top
            if frame.endswith('U1'):
                for j in range(y+1):
                    tail.append(tail.pop(0))
        out.append(y)
        top = x
    return out

def clocks(packet, n=82):
    ts = [set() for _ in range(n)]
    for row in packet:
        for t, y in enumerate(row):
            ts[y].add(t)
    return [sorted(s) for s in ts]

def main():
    msgs = w.load_messages()
    assert msgs == w.load_trigrams() == frames.inputs()
    decks = w.decks()
    assert decks == frames.decks()
    s = w.shuffle(82)[1]
    assert s*16807 % w.P == 1914101305
    out = {}
    for b, rule in RULES:
        key = name(b, rule)
        ys, fails = w.y_streams(decks[b], msgs, rule)
        assert all(f is None for f in fails)
        assert [physical(decks[b], rule, m) for m in msgs] == ys
        start = w.start_of(*rule)
        enc = w.enc_sd if rule[0] == 'SD' else w.enc_machine
        arg = start if rule[0] == 'SD' else rule[1]
        assert [enc(decks[b], y, arg, m[:start]) for y, m in zip(ys, msgs)] == msgs
        frames.check_openings(ys, start-1)
        if rule[0] == 'M':
            assert frames.packet(decks[b], rule[1][:2], int(rule[1][-1]), msgs) == (ys, [])
        ts = clocks(ys)
        assert all(ts), key  # every rank seen
        out[key] = dict(base=b, rule=list(rule), stops=list(STOPS[b]), packet=ys, clocks=ts,
                        events=sum(map(len, ys)), distinct=sum(map(len, ts)),
                        rank_sha256=hashlib.sha256(b''.join(map(bytes, ys))).hexdigest())
        print(key, out[key]['events'], out[key]['distinct'], max(max(r) for r in ts)+1)
    Path('generated/work_W770').mkdir(parents=True, exist_ok=True)
    Path('generated/work_W770/traces.json').write_text(json.dumps(out))
    pins = {str(p): hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
            ['data/derived/messages.json', 'data/derived/trigrams.csv', 'results/work/W671/deck.json',
             'scripts/work/W721/w721lib.py', 'scripts/work/W713/frames.py', 'scripts/work/W701/w701lib.py']}
    Path('results/work/W770').mkdir(parents=True, exist_ok=True)
    Path('results/work/W770/inputs.json').write_text(json.dumps(dict(
        pins=pins, traces={k: {x: v[x] for x in ('base', 'rule', 'stops', 'events', 'distinct', 'rank_sha256')}
                           for k, v in out.items()}), indent=1, sort_keys=True)+'\n')

if __name__ == '__main__':
    main()
