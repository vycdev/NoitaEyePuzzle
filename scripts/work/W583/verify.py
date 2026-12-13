"""Standalone replay from CSV. No imports from the measurement scripts."""
import csv
import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

OUT=Path('results/work/W583')
def receipt(name):
    return json.loads((OUT/(name+'.json')).read_text())

def inputs():
    ids='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    data=[[] for _ in ids]
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            name=x['message'][0].upper()+x['message'][-1]
            if int(x['index']):
                data[ids.index(name)].append(int(x['digits_base5'],5))
    chart=sorted(set(x for row in data for x in row))
    p=[bytes(chart.index(x) for x in row) for row in data]
    rows=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']
    ix=[]
    for name,v in zip(ids,p):
        ix.append([i for i in range(24,len(v)) if not any(
            b==name and l<=i<h for d in rows for b,(l,h) in zip(d['bodies'],d['coordinates']))])
    return p,ix

p,ix=inputs()
adj=[[a for a,b in zip(s,s[1:]) if b==a+1] for s in ix]

def draw(q,arm,i):
    r=random.Random(int(hashlib.sha256(f'W583|{arm}|{i}'.encode()).hexdigest(),16))
    result=[]
    for s,v in zip(ix,q):
        a=bytearray(v)
        while True:
            for k in range(len(s),1,-1):
                u=s[k-1]
                j=r.getrandbits(k.bit_length())
                while j>=k:j=r.getrandbits(k.bit_length())
                w=s[j]
                a[u],a[w]=a[w],a[u]
            if all(x!=y for x,y in zip(a,a[1:])):break
        result.append(bytes(a))
    return result

def replay(q):
    matrix=[]
    east=[{v[j:j+2] for j in indices} for v,indices in zip(q[::2],adj[::2])]
    for row in east:
        for w,indices in zip(q[1::2],adj[1::2]):
            f=set()
            b=set()
            for j in indices:
                u=w[j:j+2]
                if u in row:f.add(u)
                if u[::-1] in row:b.add(u)
            matrix.append([len(b),len(f)])
    diff=[a-b for a,b in matrix]
    # Subset DP: multiplicity of each score among bijections.
    state={(0,0):1}
    for i in range(4):
        nxt=Counter()
        for (used,total),m in state.items():
            for j in range(4):
                if not used&(1<<j):
                    nxt[used|(1<<j),total+diff[i*4+j]]+=m
        state=nxt
    return matrix,sum(diff[:16:5]),Counter({x:y for (u,x),y in state.items()})

def plant(q,row):
    for j,m in enumerate(row['moves']):
        v=bytearray(q[2*j+1])
        used=set()
        seen=set()
        for a,b,t,u,w in m['moves']:
            assert (a,b) not in seen and t in adj[2*j+1]
            assert any(q[2*j][i:i+2]==bytes((a,b)) for i in adj[2*j])
            assert {t,t+1,u,w}<=set(ix[2*j+1])-used
            assert v[u]==b and v[w]==a
            used.update([t,t+1])
            seen.add((a,b))
            v[u],v[t]=v[t],v[u]
            k=u if w==t else w
            v[k],v[t+1]=v[t+1],v[k]
            assert v[t:t+2]==bytes((b,a)) and all(x!=y for x,y in zip(v,v[1:]))
        q[2*j+1]=bytes(v)
    return q

def grade(q,row,arm):
    c,d,h=replay(q)
    assert c==row['cells'] and h==Counter(row['scores']) and d==row['scores'][0]
    rank=sum(y for x,y in h.items() if x>=d)
    assert row['rank']==rank
    diag=Counter()
    best=0
    peak=1
    for i in range(row['den']-1):
        _,x,r=replay(draw(q,arm,i))
        diag[x]+=1
        best+=x==max(r) and r[x]==1
        peak+=max(r)>=d
    tail=1+sum(y for x,y in diag.items() if x>=d)
    assert tail==row['tail'] and best==row['null_best'] and peak==row['maximum_tail']
    assert diag==dict(row['null_diag']) and row['hit']==(rank==1 and d>0 and tail*20<=row['den'])

def witness(q,j,row,mode):
    if mode=='fixed':
        values=[row['west']]
        panels=[j+1]
    else:
        values=row['free_values']
        panels=[j,j+1]
    for k,v in zip(panels,values):
        a=bytearray(q[k])
        assert sorted(v)==sorted(a[i] for i in ix[k])
        for i,x in zip(ix[k],v):a[i]=x
        assert all(x!=y for x,y in zip(a,a[1:]))
        q[k]=bytes(a)
    if mode=='fixed':
        # targets are the first disjoint pairs from each run
        slots=[]
        for i in adj[j+1]:
            if not slots or slots[-1]+1<i:slots.append(i)
        targets={q[j+1][i:i+2][::-1] for i in slots}
        east={q[j][i:i+2] for i in adj[j]}
        edges={bytes(e) for e in row['edges']}
        assert len(edges)==row['cap'] and edges<=targets&east
    else:
        n=row['maximum']
        s=row['positions']
        for k,pos in zip([j,j+1],[s[:n],s[n:]]):
            assert set(pos)<=set(adj[k])
            if mode=='both' or k==j+1:assert len({a for i in pos for a in [i,i+1]})==2*n
        assert len({q[j][i:i+2] for i in s[:n]})==n
        assert all(q[j][i:i+2]==q[j+1][k:k+2][::-1] for i,k in zip(s[:n],s[n:]))

if __name__=='__main__':
    start=time.perf_counter()
    a=receipt('screen')
    cap=receipt('capacity')
    pack=receipt('packing')
    for mode in ('both','west'):
        for j,row in enumerate(cap[mode]):witness(p.copy(),2*j,row,mode)
    for i,rec in enumerate(pack['rows']):
        q=draw(p,'base',i) if i<24 else p
        for j,row in enumerate(rec):witness(q.copy(),2*j,row,'fixed')
    grade(p,a['eye'],'eye')
    for arm in ['neg','pos']:
        for i,row in enumerate(a[arm]):
            q=draw(p,'neg' if arm=='neg' else 'base',i)
            grade(plant(q,row),row,f'{arm}ref-{i}')
    result=dict(packets=49,surrogates=48*199+999,witnesses=108,seconds=time.perf_counter()-start)
    print(result)
    (OUT/'verify.json').write_text(json.dumps(result)+'\n')
