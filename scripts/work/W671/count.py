"""From the repository root, python scripts/work/W671/count.py"""
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
sys.path.insert(0, 'scripts')
import noita_native_rng as native

R = Path('results/work/W671')
P, A, S = 2147483647, 16807, 234899046
INV = pow(A, -1, P)
ORDERS = ['012345678', '103254768', '024681357', '135702468']
ORDERS += [s[::-1] for s in ORDERS]


def save(filename, data):
    (R / filename).write_text(json.dumps(data, indent=2)+'\n')


def deal(seed, a=A, nearest=True):
    deck, states, swaps = list(range(83)), [], []
    for i in range(82, 0, -1):
        seed = a*seed % P
        states.append(seed)
        j = (i*seed + P//2)//P if nearest else (i+1)*seed//P
        swaps.append(j)
        deck[i], deck[j] = deck[j], deck[i]
    return deck, states, swaps


def targets():
    rng = np.random.Generator(np.random.PCG64(67120261214))
    nulls = [rng.choice(83, 9, replace=False).tolist() for i in range(32)]
    raw = json.dumps(nulls)+'\n'
    assert hashlib.sha256(raw.encode()).hexdigest() == '0e1235728bc26aaf94ccea431444a5a5d880b36c34388963df6f71803405eb04'
    (R/'nulls.json').write_text(raw)
    messages = json.loads(Path('data/derived/messages.json').read_text())['messages']
    by_id = {m['engine_id']:m['values'][0] for m in messages.values()}
    real = {order:[by_id[int(i)] for i in order] for order in ORDERS}
    return real | {f'null{i:02}':v for i,v in enumerate(nulls)}


def verify(real):
    js = json.loads(subprocess.check_output(['node','scripts/work/W671/port.mjs','deal']))
    d, states, swaps = deal(S)
    floor_d, _, floor_j = deal(S, nearest=False)
    assert (js['raw'],js['swaps'],js['deck'],js['floor']) == (states,swaps,d,floor_j)
    assert js['previous'] == [S*pow(A,i,P)%P for i in range(81,-10,-1)]
    assert real == js['extracted']
    r = native.NativeRng(1,0,0)
    r.state = S
    draws = [r.draw(0,i) for i in range(82,0,-1)]
    assert r.state == states[-1] and draws == floor_j
    save('deck.json',dict(p=P, multiplier=A, initial_state=S, raw_draws=states,
         i='82 down to 1', j=swaps, deck=d, state_after_shuffle=states[-1],
         c0_by_id=real, match=d[74:]==real, random_inclusive_j=floor_j,
         inclusive_tail=floor_d[74:], differing_draw_numbers=[i+1 for i,(l,r)
             in enumerate(zip(swaps,floor_j)) if l!=r]))
    print('c0, rounded, inclusive, last state:',real,d[74:],floor_d[74:],states[-1],flush=True)


def required(t):
    # The current position of the desired card is forced, including displaced cards.
    deck = list(range(83))
    result = []
    for i, card in zip(range(82,73,-1),reversed(t)):
        j = deck.index(card)
        assert j<=i
        result.append(j)
        deck[j],deck[i] = deck[i],deck[j]
    return result


def census(menu):
    # Enumerate in first-state order instead of initial-state order. Since A is
    # invertible every initial state is visited once. Keep only matching rows.
    paths = {k:required(t) for k,t in menu.items()}
    active = {j:[] for j in range(83)}
    for k,path in paths.items():
        active[path[0]].append(k)
    counts = {k:[0]*9 for k in menu}
    hits = {k:[] for k in menu}
    hist = np.zeros(83,dtype=np.int64)
    chunk = 1<<20
    for start in range(1,P,chunk):
        s1 = np.arange(start,min(start+chunk,P),dtype=np.int64)
        j1 = (82*s1+P//2)//P
        # sorted bins, so slicing alone suffices at depth 1
        edges = np.searchsorted(j1,np.arange(84))
        hist += np.diff(edges)
        for j in range(int(j1[0]),int(j1[-1])+1):
            if not active[j]:
                continue
            b = s1[edges[j]:edges[j+1]]
            s2 = (b*A)%P
            j2 = (81*s2+P//2)//P
            for key in active[j]:
                path = paths[key]
                counts[key][0] += len(b)
                s = s2[j2==path[1]]
                counts[key][1] += len(s)
                for k in range(2,9):
                    if not s.size:
                        break
                    s = (s*A)%P
                    s = s[((82-k)*s+P//2)//P == path[k]]
                    counts[key][k] += len(s)
                for last in s.tolist():
                    seed = last * pow(A,-9,P)%P
                    assert deal(seed)[0][74:] == menu[key]
                    hits[key].append(seed)
    assert hist.sum() == P-1
    assert all(hist[paths[k][0]]==c[0] for k,c in counts.items())
    return dict(first_hist=hist.tolist(),rows={k:dict(tuple=t,required_j=paths[k],
              counts=counts[k],hits=hits[k]) for k,t in menu.items()})


def differences(a, nearest):
    # Orient an unordered pair so that the first positive difference is
    # < p/82. Subsequent circular distances must be less than one bin width.
    n = 82 if nearest else 83
    remain = [(P-1)//n]
    kept = []
    for start in range(1,remain[0]+1,1<<20):
        d = np.arange(start,min(start+(1<<20),remain[0]+1),dtype=np.int64)
        delta = (d*a)%P
        kept.extend(d[np.minimum(delta,P-delta)*(n-1)<P].tolist())
    remain.append(len(kept))
    for k in range(2,9):
        kept = [d for d in kept if min(d*pow(a,k,P)%P,-d*pow(a,k,P)%P)*(n-k)<P]
        remain.append(len(kept))
    return dict(a=a,nearest=nearest,counts=remain,possible_deltas=kept)


if __name__ == '__main__':
    start = time.monotonic()
    menu = targets()
    verify(menu[ORDERS[0]])
    diffs = [differences(a,b) for a in (A,48271) for b in (True,False)]
    print('differences',diffs,flush=True)
    stats = census(menu)
    f = (P-1)/math.perm(83,9)
    stats.update(differences=diffs,permutations=math.perm(83,9),fixed_bound=f,
                 menu_bound=f*4800,elapsed_s=time.monotonic()-start)
    save('census.json',stats)
    for k,row in stats['rows'].items():
        print(k,row['counts'],row['hits'])
    print(f,4800*f,stats['elapsed_s'])
