"""Run from the root with python3 -B. Only use W721's stdlib trace portion."""
from collections import Counter
import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import subprocess
from types import SimpleNamespace
import time

SRC = Path('scripts/work/W732')
OUT = Path('results/work/W732')
GEN = Path('generated/work_W732')
LIB = Path('scripts/work/W721/w721lib.py')
x = LIB.read_text().split('# ---------------------------------------------------------------- hypotheses')[0]
scope = {}
exec(compile(x.replace('import numpy as np', ''), str(LIB), 'exec'), scope)
w = SimpleNamespace(**scope)
P, G, S = 2147483647, 16807, 234899046
N = 82
WIDTHS = (27,30,37)
STOPS = {'D9': (1465118639,), 'D': (278659395,1914101305)}
LENS = (98,102,117,101,136,123,118,119,113)
RULES = [(base, rule) for rule in w.YRULES for base in STOPS]
STAGES = ['quarters','bins','members','capacity','unresolved']


def name(base, rule):
    return '-'.join((base, *rule))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(file, data):
    (OUT/file).write_text(json.dumps(data, sort_keys=True, indent=1)+'\n')


def pack(rows):
    return ' '.join(' '.join(map(str, [len(row), *row])) for row in rows)


def clocks(packet, n=N):
    ts = [set() for _ in range(n)]
    for row in packet:
        for t,y in enumerate(row):
            ts[y].add(t)
    return list(map(sorted, ts))


def step(s, p=P, g=G):
    return s*g%p


def tape(s, length, p=P, g=G):
    # First draw already advanced.
    out = []
    for _ in range(length):
        out.append(s)
        s = step(s,p,g)
    return out


def draw_rows(ts, first, p=P, g=G):
    stream = tape(first, max(itertools.chain(*ts),default=0)+1, p,g)
    return [[stream[t] for t in row] for row in ts]


def child_cap():
    resource.setrlimit(resource.RLIMIT_CPU, (1500,1500))


def command(program, args, data):
    return subprocess.run([str(GEN/program), *args], input=data, text=True, stdout=subprocess.PIPE,
                          preexec_fn=child_cap, check=True).stdout


def probes(cases):
    text = ''.join(f'{p} {len(rows)} {a} {mode} {pack(rows)}\n' for rows,a,mode,p in cases)
    r = command('orbit',['probe'],text)
    out = [tuple(map(int,line.split())) for line in r.splitlines()]
    assert len(out)==len(cases)
    return out


def scan(traces, direction, p=P,g=G,first=None,limit=None,widths=WIDTHS,reorder=False):
    n = len(next(iter(traces.values())))
    if first is None:
        first = S if direction=='forward' else 1
    limit = limit or p-1
    data = f'{p} {g} {first} {limit} {n} {len(widths)} {len(traces)} ' + ' '.join(map(str,widths))+'\n'
    for k,ts in traces.items():
        assert len(ts)==n
        if reorder:
            data += k+' '+str(len(ts[0]))+' '+' '.join(map(pack,ts))+'\n'
        else:
            data += k+' '+pack(ts)+'\n'
    start = time.monotonic()
    head,*lines = command('permute' if reorder else 'orbit',[direction],data).splitlines()
    elapsed = time.monotonic()-start
    size,total,squares,pages,cpu = head.split()
    assert int(size)==limit and int(pages)==(limit+65535)//65536
    if limit==p-1:
        assert int(total)==p*(p-1)//2
        assert int(squares)==(p-1)*p*(2*p-1)//6 % 2**64
    ans = {}
    for line in lines:
        k,*rest = line.split()
        h = list(map(int,rest[:n+1]))
        it = iter(map(int,rest[n+1:]))
        values = {m+str(a):list(itertools.islice(it,5)) for m in 'FR' for a in widths}
        assert sum(h)==limit and not list(it)
        for key,v in values.items():
            assert len(v)==5 and sum(v)==limit and sum(h[int(key[1:]):])==v[0]
        ans[k] = dict(minimum=next(i for i,c in enumerate(h) if c), histogram=h, stages=values)
    assert list(ans)==list(traces)
    return dict(direction=direction, first=first, covered=limit, pages=int(pages), total=int(total),
                squares_mod_2_64=int(squares), cpu=float(cpu), wall=elapsed, traces=ans, stages=(["quarters","bins","degree","clique","unresolved"] if reorder else STAGES))


# Independent threshold bins. Count the number of cuts already reached.
def ordinal(s,m,mode,p=P):
    if mode:
        return (2*s*(m-1)+p)//(2*p)
    return s*m//p


def valid(rows, size, mode, p=P):
    # A missing rank can occupy any slot.
    possible = [set() for _ in range(size)]
    for y,row in enumerate(rows):
        bins = {ordinal(s,size,mode,p) for s in row}
        if len(bins)<2:
            for j in bins or range(size):
                possible[j].add(y)
    return possible


def matching(choices, copies=1, fixed=None):
    if any(len(row)<copies for row in choices):
        return False
    if fixed is not None:
        assert copies==1
        return any(matching([row-{fixed} for j,row in enumerate(choices) if j!=i])
                   for i,group in enumerate(choices) if fixed in group)
    occupied = {}
    def place(i,visited):
        for v in choices[i]:
            if v in visited or v==fixed:
                continue
            visited.add(v)
            if v not in occupied or place(occupied[v],visited):
                occupied[v]=i
                return True
        return False
    pending = sorted(range(len(choices)), key=lambda i:len(choices[i]))*copies
    return all(place(i,set()) for i in pending)


def oracle(rows,a,mode,p=P):
    n = len(rows)
    q = sum(len({ordinal(x,2,1,p) for x in vs})>1 and
            len({ordinal(x,3,1,p) for x in vs})>1 for vs in rows)
    local, members, capacity = set(),set(),0
    for m in range(2,n-a+2):
        groups = valid(rows,m,mode,p)
        each = set().union(*groups)
        local.update(each)
        if not matching(groups):
            continue
        members.update(i for i in each-members if matching(groups,fixed=i))
        for copies in range(1,n//m+1):
            if not matching(groups,copies):
                break
            capacity += m
    f = n-len(local)
    stage = next(i for i,reject in enumerate([q>=a, f>=a, len(members)<=n-a, capacity<=n-a, True]) if reject)
    return q,f,len(members),capacity,stage


def physical(base,rule,msg):
    k,frame = rule
    start = w.start_of(k,frame)
    top = 5 if start==3 else base[0]
    index = {x:i for i,x in enumerate(base)}
    tail = base[1:]
    if start==3:
        if top!=base[0]:
            tail[index[top]-1]=base[0]
    out = []
    for x in msg[start:]:
        assert x!=top
        if k=='SD':
            y = index[x] - (index[top]<index[x])
        else:
            y = tail.index(x)
            tail[y] = top
            if frame.endswith('U1'):
                for j in range(y+1):
                    tail.append(tail.pop(0))
        out.append(y)
        top = x
    return out


def replay(base,rule,packet,msgs):
    start = w.start_of(*rule)
    enc = w.enc_sd if rule[0]=='SD' else w.enc_machine
    arg = start if rule[0]=='SD' else rule[1]
    assert all(f is None for f in w.y_streams(base,msgs,rule)[1])
    assert w.y_streams(base,msgs,rule)[0]==packet
    assert [physical(base,rule,msg) for msg in msgs]==packet
    assert [enc(base,y,arg,msg[:start]) for y,msg in zip(packet,msgs)]==msgs
