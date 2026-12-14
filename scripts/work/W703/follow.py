"""Generate swap-only tracks and check all PM stops. No fitted key inferred."""
from collections import Counter
import itertools
import random
import subprocess
import time
import sys

from inputs703 import (ROOT, FI, EN, Q_MODES, RANGES, S, P, banks, q_bank, deals, eyes,
                       books, words, save)
from machines import encrypt_text, SELECTORS
from report import expand, load

TEMP = ROOT / 'generated/work_W703'
FULL = '--full' in sys.argv


def choices(decks):
    pools = {}
    a = list(range(83))
    for k in range(1, 83):
        i = 83-k
        j = (2*i*((S*pow(16807,k,P))%P) + P)//(2*P)
        a[j], a[i] = a[i], a[j]
        if k >= 9:
            pools[k] = tuple(a)
            assert pools[k][74:] == decks['D9'][74:]
    assert pools[9] == decks['D9'] and pools[82] == decks['D']
    unique, sources = {}, {}
    for k, d in pools.items():
        key = unique.setdefault(d, k)
        sources.setdefault(key, []).append(k)
    assert unique[decks['D']] == 82
    packed = {k: d for d,k in unique.items()}
    shuffle = random.Random(703)
    ix = [i for i in range(74) if decks['D'][i] not in {66, 5, 48, 49}]
    for k in range(100, 199):
        b = list(decks['D'])
        vals = [b[i] for i in ix]
        shuffle.shuffle(vals)
        for i,y in zip(ix,vals):
            b[i] = y
        assert all(b.index(x)==decks['D'].index(x) for x in (66,5,48,49))
        packed[k] = tuple(b)
    return packed, sources


def run(msgs, packs, keys, expected=None):
    proc = subprocess.Popen([TEMP/'tracks'] + (['--full'] if FULL else []), stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    # Write then read using communicate to avoid pipe deadlock on planted examples.
    data = bytearray()
    def number(x):
        data.extend(x.to_bytes(2, 'little'))
    for m in msgs:
        number(len(m))
        data.extend(m)
    number(len(packs))
    number(len(keys))
    number(int(expected is not None))
    for stop,d in packs.items():
        number(stop)
        data.extend(d)
    for wi, w in enumerate(keys):
        number(len(w))
        if expected is not None:
            data.extend(expected[wi])
        for mode in Q_MODES:
            for q in q_bank(w, mode):
                data.extend(q)
    result, _ = proc.communicate(bytes(data))
    assert proc.returncode == 0
    table = {}
    small, complete = [], []
    for line in result.decode().splitlines():
        code, *values = line.split()
        group, *v = map(int, values)
        if code == 'summary':
            table[group] = dict(zip(('rules','events','complete','top','compared','any','all','pair'), v))
            table[group]['panels'] = []
        elif code == 'union':
            assert len(v) == 166 and sum(v[:83]) == sum(v[83:]) == table[group]['rules']
            table[group]['union'] = [v[:83],v[83:]]
        elif code == 'hist':
            assert len(v) == 88
            assert v[0] == len(table[group]['panels'])
            table[group]['panels'].append(dict(best=v[1:5],hist=v[5:]))
        elif code == 'small':
            small.append(v)
        elif code == 'complete':
            complete.append([group]+v)
        else:
            raise ValueError(line)
    for stats in table.values():
        assert sum(sum(p['hist']) for p in stats['panels']) + stats['top'] == 9*stats['rules']
    return table, small, complete


def check_plants(decks):
    en, fi = books()
    count = 0
    for m, mode in enumerate(Q_MODES):
        w = ['KOLMISILMÄ', 'Ä_'+('NOITA'*20)][m]
        for inv,g,d in banks(w, mode):
            for si, sel in enumerate(SELECTORS):
                f = 1 if si==0 else 3
                swap = int(inv != (sel == 'zero'))
                b = decks['D']
                msgs = []
                for i in range(9):
                    j = i%3
                    source = [en, fi, fi][j]
                    off = 45555 + 200*i
                    sample = source[off:off+117]+(EN if not j else FI)
                    frame = (b[74+i],66,5)[:f]
                    msgs.append(encrypt_text(sample,w,i%2,j,frame,b,swap,d,sel,len(w)))
                table, small, complete = run(msgs,{82:b},[w])
                axis = 48*m + 24*inv + 8*si + 4 + (f-1) + swap
                width = len(set().union(*RANGES))
                assert all(hist[width] for hist in table[1]['union'])
                for i in range(9):
                    assert [1,0,axis,82,i,i%3] in complete
                    assert any(
                        v[:4]==[0,axis,82,i] and (v[4]<<64|v[5])==sum(1<<x for x in RANGES[i%3])
                        for v in small)
                count += 1
    return count


def main():
    before = time.monotonic()
    decks, ww = deals(), list(words())
    packs, sources = choices(decks)
    planted = check_plants(decks)
    print('planted', planted, 'distinct stops', len(sources), flush=True)
    expected = [bytearray(96*58) for _ in ww]
    for wi, index, stop, errors in expand():
        record = bytes(stop) + bytes(z for panel in errors for e in panel for z in e)
        expected[wi][index*58:(index+1)*58] = record
    print('starting track replay', time.monotonic()-before, flush=True)
    table, small, complete = run(eyes(decks)[1], packs, ww, expected)
    assert len(table) == 103
    ref = load('main')
    assert table[0]['compared'] + table[1]['compared'] == 27*ref['total']['runs']
    assert [table[102][k] for k in ('any','all','pair')] == ref['null_scores'][0]
    assert sum(table[g]['rules'] for g in (0,1,2)) == len(sources)*48*len(ww)
    by_panel = [set() for _ in range(9)]
    for wi,idx,stop,p,h,l in small:
        by_panel[p].add((h<<64)|l)
    pairs = {}
    for i,j in itertools.combinations(range(9),2):
        pairs[f'{i},{j}'] = sum(bin(a|b).count('1')<=37 for a in by_panel[i] for b in by_panel[j])
    sizes = {k: v.pop('union') for k,v in table.items()}
    if FULL:
        prior = load('tracks')
        for k in (0,1,2,102):
            assert table[k] == prior['summary'][str(k)]
        assert complete == prior['complete'] and len(small) == prior['small_count']
        hist = {k: [{i:x for i,x in enumerate(h) if x} for h in sizes[k]] for k in (0,1,2)}
        assert all(0 not in h for pair in hist.values() for h in pair)
        rec = dict(hist=hist, plant_packets=planted, seconds=time.monotonic()-before)
        save('unions.json',rec)
        print(rec)
        return
    print('complete', complete)
    print('small', len(small), 'distinct', list(map(len,by_panel)), 'pairs', pairs)
    for group in (0,1,2,102):
        print(group, {k:v for k,v in table[group].items() if k!='panels'},
              [p['best'] for p in table[group]['panels']])
    def metrics(v):
        return [v['any'],v['all'],v['pair'],min(p['best'][0] for p in v['panels'])]
    controls = list(map(metrics,[table[j] for j in range(3,102)]))
    print('D',metrics(table[102]),'controls',list(map(Counter,zip(*controls))))
    save('tracks.json',dict(stops=sources, plant_packets=planted, summary={i:table[i] for i in (0,1,2,102)},
         small_count=len(small), unique_by_panel=list(map(len,by_panel)), pairs=pairs,complete=complete,
         pinned=controls, seconds=time.monotonic()-before))


if __name__ == '__main__':
    main()
