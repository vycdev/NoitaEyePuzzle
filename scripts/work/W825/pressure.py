"""Measure the 39-column lower bound, conditional on the fresh longer event."""
from collections import Counter
import json
from functools import lru_cache
import sys, subprocess, resource, ctypes
import time
from local825 import OUT, WORK, TMP
from packets import Case, WINDOW, insert
from data815 import model, physical, select, CELLS, CORE
from search import extract, cap
from run import Timer
from screen import save
from cross import crossed
from far import SECTION, ARMS, FIELDS, N, unpack
import vector
from vector import GRID, probe

SIX = [b for b in GRID if sum(b)==6]
SEVEN = [b for b in GRID if sum(b)==7]
assert len(SIX)==10 and len(SEVEN)==4


@lru_cache(None)
def checker(b):
    scope = dict(budgets=b)
    src = (WORK/'W815/charts.py').read_text()
    for x,y in [('for a,b in zip(changed[::2],changed[1::2]):',
                'for role,(a,b) in enumerate(zip(changed[::2],changed[1::2])):'),
                ('if cost<=2','if cost<=budgets[role]'),('cost-2','cost-budgets[role]')]:
        assert src.count(x)==1
        src = src.replace(x,y)
    src = src.replace('bad.append(paths)','bad.append((paths,budgets[role]-cost+len(paths)+1))')
    src = src.replace('paths = (max if reverse else min)(bad,key=len)',
                      'paths,k = min(bad,key=lambda v:len(v[0]))')
    src = src.replace('if (s,t) not in choices]', 'if (s,t) not in choices]\n'
                     '        choices = [(s,t) for s,t in choices if s in {x for x,y in paths[:k]}]')
    exec(compile(src,'panel_limits','exec'),scope)
    return scope


def checked(rows,b):
    answer = []
    for alt in (1,0):
        found = probe([(WINDOW,rows)],b,alt)
        answer.append(bool(found))
        if found:
            h = checker(b)
            cuts = found[1]
            status,state = h['materialize'](rows,cuts)
            assert status==4
            part = h['complete'](state)
            assert part is not None
            costs = h['certificate'](rows,cuts,state,part)['costs']
            assert all(x<=y for x,y in zip(costs,b))
    assert answer[0]==answer[1]
    return answer[0]


def classify(rows):
    for b in SIX:
        if checked(rows,b):
            return 0
    bits = sum(1<<j for j,b in enumerate(SEVEN) if checked(rows,b))
    if not bits:
        assert checked(rows,(2,)*4)
        return 16
    return bits


def build():
    src = (TMP/'vector_limits.hpp').read_text()
    old = 'for(int j=0;j<n;j++) for(int k=0;k<n;k++)'
    assert src.count(old)==1
    src = src.replace(old,'for(int j=0;j<=maximum_cost[p/2]-cost;j++) for(int k=0;k<n;k++)')
    (TMP/'strict.hpp').write_text(src)
    src = (WORK/'W815/vector.cpp').read_text().replace('vector_limits.hpp','strict.hpp')
    (TMP/'strict.cpp').write_text(src)
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-shared','-fPIC','-I',WORK/'W815',
                    TMP/'strict.cpp','-o',TMP/'strict.so'],check=True)
    lib = ctypes.CDLL(str(TMP/'strict.so'))
    lib.constrained.argtypes = vector.lib.constrained.argtypes
    lib.constrained.restype = ctypes.c_int
    vector.lib = lib


def run(label):
    t = Timer()
    data = json.loads((OUT/'bounded.json').read_text())
    assert data['fields']==list(FIELDS) and data['arms']==list(ARMS)
    cell = data['cells'][label]
    flags = cell['flags']
    assert len(flags)==N
    lang,act = label[:2],int(label[2:])
    logs = []
    prior = sum(json.loads(f.read_text())['timing']['cpu'] for l,a in CELLS
                if (f:=OUT/f'pressure{l}{a}.json').exists() and l+str(a)!=label)
    assert prior<1790
    seconds = int(1790-prior)
    resource.setrlimit(resource.RLIMIT_CPU,(seconds,seconds+1))
    build()
    def write(done):
        counts = {arm:Counter() for arm in ARMS}
        for i,k,v in logs:
            totals = counts[ARMS[k]]
            detail = unpack(flags[i][k])
            totals.update(n=1,seven=v>0,all_two=v==16,exact=v==8,
                          exact_only28=v==8 and detail['only28'])
        save('pressure'+label,dict(label=label,seven=SEVEN,rows=logs,counts=counts,
                                   complete=done,timing=t.end()))
        print(label,len(logs),counts,t.end(),flush=True)
    assert SEVEN[3]==(2,2,2,1)
    for i,pair in enumerate(flags):
        for k,bits in enumerate(pair):
            if not unpack(bits)['hit']:
                continue
            case = Case(lang,act,i,SECTION)
            tx = insert(case.base,crossed(case,ARMS[k],1))
            ct = physical(tx,case.key)
            assert ct==model.encode(tx,case.key) and CORE in select(ct)[0]
            rows = extract(ct,WINDOW,39)
            v = classify(rows)
            logs.append((i,k,v))
            if len(logs)%50==0:
                write(False)
            if t.cpu+1790-prior<time.process_time():
                write(False)
                return
    write(True)


if __name__=='__main__':
    cap()
    run(sys.argv[1])
