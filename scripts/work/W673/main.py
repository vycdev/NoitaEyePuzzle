"""Run from repository root with python3 -B scripts/work/W673/main.py."""
import collections
import json
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time

SRC = Path('scripts/work/W673')
OUT = Path('results/work/W673')
TMP = Path('generated/work_W673').resolve()
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(TMP), CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
sys.path.insert(0, 'scripts')
import corpus

P = 2147483647
A = 16807
S = 234899046
N = 9999
M = corpus.load()
X = [M[k]['values'] for k in corpus.NAMES]
COL = list(zip(*X))
assert COL[0] == (50,80,36,76,63,34,27,77,33)
UNIQUE = {k:c for k,c in enumerate(COL) if len(set(c)) == 9}

def save(name, obj):
    (OUT/name).write_text(json.dumps(obj, indent=1)+'\n')

def build(name):
    subprocess.run(['clang++','-std=c++17','-O3',str(SRC/(name+'.cpp')),'-o',str(TMP/name)],check=True)

def execute(name, data, *args):
    t = time.monotonic()
    proc = subprocess.run([str(TMP/name),*args],input=data,text=True,stdout=subprocess.PIPE,check=True)
    return proc.stdout.splitlines(), time.monotonic()-t

def state(t, base=S):
    return base * pow(A,t,P)%P

def relations(k, seed):
    tests = {'+k':(S+k)%P,'-k':(S-k)%P}
    for d in {k,k+1}-{0}:
        tests['*'+str(d)] = S*d%P
        tests['/'+str(d)] = S*pow(d,-1,P)%P
    out = [key for key,v in tests.items() if v==seed]
    # Meet in the middle rather than walking for each seed.
    baby = {state(i):i for i in range(1500)}
    g = pow(A,-1500,P)
    u = seed*pow(A,1000000,P)%P
    for j in range(1334):
        if u in baby:
            i = baby[u]+1500*j-1000000
            if abs(i)<=1000000:
                assert state(i)==seed
                out.append('s[%d]'%i)
        u = u*g%P
    return out

def shuffle(seed):
    d = list(range(83))
    for i in range(82,0,-1):
        seed = A*seed%P
        j = (i*seed+P//2)//P
        d[i],d[j] = d[j],d[i]
    return d

def ordered(items):
    return ''.join(f"{k} {' '.join(map(str,c))}\n" for k,c in items.items())

def run_b():
    build('deals')
    assert tuple(shuffle(S)[74:])==COL[0]
    rows,duration = execute('deals',ordered(UNIQUE))
    hits, orders = [],set()
    for line in rows:
        k,seed,*tail = map(int,line.split())
        assert sorted(tail)==sorted(UNIQUE[k]) and shuffle(seed)[74:]==tail
        order = tuple(UNIQUE[k].index(v) for v in tail)
        hits.append(dict(k=k, seed=seed, order=order, natural=order==tuple(range(9)),
                         relations=relations(k,seed),control=k==0))
        if k:
            orders.add(order)
    assert any(h['control'] and h['natural'] and h['seed']==S for h in hits)
    res=dict(columns=list(UNIQUE), legal_seeds=P-1, orders=math.factorial(9), hits=hits,
             new_hit_orders=len(orders),null_event_rate=len(orders)/math.factorial(9),seconds=duration)
    save('deals.json',res)
    print(res,flush=True)

def targets():
    # group, name, vector, inclusive intervals
    for drop in (0,1):
        v = tuple(len(x)-drop for x in X)
        yield 'A1','length-drop'+str(drop),v,[(0,255),(64,191),(80,160),(90,140),(96,143),(83,165),(100,150),(min(v),max(v))]
    yield 'A2','last',tuple(x[-1] for x in X),[(0,82)]
    lines = [list(map(len,M[k]['rows'])) for k in corpus.NAMES]
    pairs = [[(a+b)//3 for a,b in zip(w[::2],w[1::2])] for w in lines]
    assert list(map(sum,pairs))==list(map(len,X))
    for kind,ww in [('rows',lines),('pairs',pairs)]:
        views = dict(flat=sum(ww,[]),count=list(map(len,ww)),first=[w[0] for w in ww],last=[w[-1] for w in ww])
        views.update({str(i):w for i,w in enumerate(zip(*ww))})
        for name,v in views.items():
            if min(v)!=max(v):
                yield 'A3',kind+'-'+name,tuple(v),[(0,82),(1,64),(min(v),max(v))]
    for gr in ('A4','A5'):
        yield gr,'common'+gr,(66,5),[(0,82)]
    for size in (4,8,19,23):
        prefixes = collections.Counter(tuple(x[1:1+size]) for x in X)
        for i,(v,n) in enumerate(prefixes.items()):
            if n>1:
                yield 'A6',f'header{size}-{i}',v,[(0,82)]
    for k,c in enumerate(COL):
        if k and k not in UNIQUE:
            yield 'C','c'+str(k),c,[(0,82)]

def run_ac():
    build('streams')
    rng = random.Random(67301)
    seeds = [S]+[rng.randrange(1,P) for _ in range(N)]
    lines = [' '.join(map(str,seeds))]
    info = {}
    groups = collections.Counter()
    for group,name,v,ranges in targets():
        info[name] = dict(group=group,v=v,ranges=ranges)
        groups[group] += len(ranges)*3*(2 if group=='A4' else 8194)
        for lo,hi in ranges:
            lines.append(f"{group} {name} {lo} {hi} "+' '.join(map(str,v)))
    raw,duration = execute('streams','\n'.join(lines)+'\n')
    hits = []
    nulls = collections.defaultdict(set)
    for line in raw:
        trial,name,lo,hi,law,t,d = line.split()
        group=info[name]['group']
        if int(trial):
            nulls[group].add(int(trial))
            nulls[name].add(int(trial))
        else:
            hits.append(dict(target=name,group=group,lo=int(lo),hi=int(hi),rule=law,t=int(t),direction=int(d)))
    for h in hits:
        h['p_group'] = (len(nulls[h['group']])+1)/(N+1)
        h['p_target'] = (len(nulls[h['target']])+1)/(N+1)
    for name in info:
        info[name]['nulls'] = len(nulls[name])
    res=dict(controls=N,seed=67301,menu=groups,nulls={g:len(nulls[g]) for g in groups},
             hits=hits,seconds=duration,targets=info)
    print({k:v for k,v in res.items() if k!='targets'},flush=True)
    save('streams.json',res)

if __name__=='__main__':
    run_b()
    run_ac()
