"""W515. Run from repository root with python3 -B scripts/work/W515/echo.py."""
import csv
import hashlib
import itertools as it
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import corpus

OUT = Path('results/work/W515')
IDS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
P = range(9)
ORD = [''.join(o) for o in it.permutations('012')]
FREE = list(it.product(ORD, repeat=2))
RECIPES = [[('201','021')], [('021','102')], FREE]
NAMED = [(2,3),(6,8),(0,1)]
TARGET = '001123243'
CONV = list(it.product(('10','01'), (5,4), ('direct','inverse')))
PAIRS = list(it.permutations(P,2))


def inverse(order):
    return ''.join(str(order.index(d)) for d in '012')


def digits(x):
    return str(x//25) + str(x//5%5) + str(x%5)


def inputs():
    """Group each physical eye individually by its row, block and triangle slot."""
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.DictReader(f))
    data = corpus.load()
    bodies = []
    offset = 0
    for name in corpus.NAMES:
        msg = data[name]
        rows = msg['rows']
        check = corpus.triangles(rows)
        assert check == msg['trigrams']
        # slot by row parity, then column residue
        slots = ((0,1,5),(2,4,3))
        groups = defaultdict(dict)
        for r,line in enumerate(rows):
            for col,x in enumerate(line):
                slot = slots[r%2][col%3]
                key = (r//2,col//3,slot//3)
                assert slot%3 not in groups[key]
                groups[key][slot%3] = (x,[r,col])
        assert len(groups) == len(check) == len(msg['values'])
        panel = []
        for i,key in enumerate(sorted(groups)):
            group = groups[key]
            s = ''.join(str(group[j][0]) for j in range(3))
            val = int(s,5)
            t = check[i]
            assert t['coordinates'] == [group[j][1] for j in range(3)]
            assert val == t['value'] == msg['values'][i] and digits(val) == s
            assert csv_rows[offset] == dict(message=name,index=str(i),row_pair=str(key[0]),
                type=('up','down')[key[2]],digits_base5=s,value=str(val))
            offset += 1
            panel.append(s)
        assert panel[1] == '231' and all(a!=b for a,b in zip(panel[1:],panel[2:]))
        bodies.append(panel[1:])
    assert offset == len(csv_rows) == 1036
    assert list(map(len,bodies)) == [98,102,117,101,136,123,118,119,113]
    return bodies


@lru_cache(None)
def coords(pair, orders, conv):
    a,b = pair
    u,v = orders
    seq,t,mode = conv
    if mode == 'inverse':
        u,v = inverse(u),inverse(v)
    return tuple((p,int(k),int(d)) for p,k,o in
                 [(a,seq[0],u),(a,seq[1],u),(b,t,v)] for d in o)


def read(body, key):
    return ''.join(body[p][k][d] for p,k,d in key)


def replay(body, pair, orders, conv):
    """Compare by scattering base-five remainders into weighted result slots."""
    x,y = pair
    seq,t,mode = conv
    vals = []
    for p,k,o in [(x,int(seq[0]),orders[0]),(x,int(seq[1]),orders[0]),(y,t,orders[1])]:
        n = int(body[p][k],5)
        value = 0
        for j in (2,1,0):
            n,r = divmod(n,5)
            place = int(o[j]) if mode=='inverse' else o.index(str(j))
            value += r*5**(2-place)
        vals.append(value)
    return vals


def extraction(body, pair, orders, conv):
    s = read(body,coords(pair,orders,conv))
    vals = replay(body,pair,orders,conv)
    assert vals == [int(s[i:i+3],5) for i in (0,3,6)]
    assert (s==TARGET) == (vals==[1,38,73])
    return s


# Number of labelled six-panel assignments for each combination of successful
# edge sets, marginalizing over unused order choices for the free role.
@lru_cache(None)
def distribution(a,b,c):
    hist = [0]*4
    first = set(a)
    second = set(b)
    third = Counter(c)  # multiplicity of distinct free orders for an edge
    for i,j,k,l,m,n in it.permutations(P,6):
        s = ((i,j) in first) + ((k,l) in second)
        hits = third[m,n]
        hist[s] += 36-hits
        hist[s+1] += hits
    assert sum(hist) == 36*math.perm(9,6)
    return hist


def independent_max(body,conv):
    # Reverse the desired values back to canonical integers, then pack disjoint
    # successful edges by bitmask. Skipped roles always fit on unused panels.
    seq,t,mode = conv
    vals = [[int(x,5) for x in line[:6]] for line in body]
    states = {0}
    for recipes in RECIPES:
        masks = set()
        for u,v in recipes:
            def needed(s,o):
                if mode=='direct':
                    out = ['']*3
                    for j,d in enumerate(o):
                        out[int(d)] = s[j]
                    return int(''.join(out),5)
                return int(''.join(s[int(d)] for d in o),5)
            left = [p for p in P if vals[p][int(seq[0])] == needed('001',u)
                    and vals[p][int(seq[1])] == needed('123',u)]
            right = [p for p in P if vals[p][t] == needed('243',v)]
            masks.update((1<<x)|(1<<y) for x in left for y in right if x!=y)
        states |= {a|b for a in states for b in masks if not a&b}
    return max(bin(s).count('1')//2 for s in states)


def evaluate(body,detail=False):
    retained = []
    named = False
    maximum = 0
    for conv in CONV:
        if extraction(body,NAMED[0],RECIPES[0][0],conv)!=TARGET:
            continue
        hits = []
        union = set()
        for recipes in RECIPES:
            role = []
            for pair,orders in it.product(PAIRS,recipes):
                key = coords(pair,orders,conv)
                union.add(key)
                if read(body,key)==TARGET:
                    role.append((pair,orders))
            hits.append(role)
        assert len(union) == 72*36
        hist = distribution(*(tuple(pair for pair,_ in role) for role in hits))
        high = max(i for i,n in enumerate(hist) if n)
        assert high == independent_max(body,conv)
        named |= all(any(pair==want for pair,_ in role) for role,want in zip(hits,NAMED))
        maximum = max(maximum,high)
        if detail:
            for pair,orders in it.product(PAIRS,FREE):
                extraction(body,pair,orders,conv)
            retained.append(dict(convention=conv,raw_score_counts=hist,
                                 distinct_coordinates=len(union),hits=hits))
    return dict(named=named,maximum=maximum,retained=retained)


def control():
    records = []
    for conv in CONV:
        seq,t,mode = conv
        for free in FREE:
            body = [['000','111','222','333','444','000'] for _ in P]
            for (p,q),(u,v) in zip(NAMED,[RECIPES[0][0],RECIPES[1][0],free]):
                for a,i,s,o in [(p,int(seq[0]),'001',u),(p,int(seq[1]),'123',u),(q,t,'243',v)]:
                    back = inverse(o) if mode=='direct' else o
                    body[a][i] = ''.join(s[int(d)] for d in back)
            # All required inputs uniquely fix the baseline convention here.
            assert evaluate(body)['named']
            body[8][t] = str((int(body[8][t][0])+1)%5)+body[8][t][1:]
            assert not evaluate(body)['named']
            records.append((conv,free))
    return len(records)


def packet(body,case):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W515|N|{case}'.encode()).digest(),'big'))
    out = []
    attempts = 0
    for line in body:
        while True:
            attempts += 1
            tail = line[2:]
            rng.shuffle(tail)
            if tail[0]!=line[1] and all(x!=y for x,y in zip(tail,tail[1:])):
                out.append(line[:2]+tail)
                break
    return out,attempts


def main():
    start = time.perf_counter()
    plants = control()
    body = inputs()
    assert body[2][1::-1]+[body[3][5]] == ['010','231','234']
    audit = []
    for conv in CONV:
        role_outputs = [[extraction(body,pair,o,conv) for o in recipes]
                        for pair,recipes in zip(NAMED,RECIPES)]
        audit.append([conv,*role_outputs])
    eye = evaluate(body,True)
    assert eye['retained']
    draws = []
    for case in range(999):
        sample,attempts = packet(body,case)
        score = evaluate(sample)
        draws.append([score['maximum'],int(score['named']),attempts])
    tail = 1+sum(s>=eye['maximum'] for s,_,_ in draws)
    report = dict(controls=plants,first_six=[line[:6] for line in body],
                  panel_order=IDS,free=FREE,audit=audit,eye=eye,
                  null_counts=Counter(x[0] for x in draws),null_named=sum(x[1] for x in draws),
                  tail=tail/1000,draws=draws,seconds=time.perf_counter()-start)
    (OUT/'echo.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print({k:v for k,v in report.items() if k not in ('free','draws','audit')})
    print([a[:3] for a in audit])


if __name__ == '__main__':
    main()
