"""Independent physical encoder and modular-linear obstruction controls."""
import importlib.util
import json
from pathlib import Path
import subprocess
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('r2',ROOT/'scripts/family_discrimination_r2_20261028.py')
r2=importlib.util.module_from_spec(spec);spec.loader.exec_module(r2)

def direct_linear(s):
    """88-column homogeneous system, independent of graph/potential reduction."""
    rows=[]
    for g,(i,a,j,b,n) in enumerate(r2.MAPS):
        for x,y in zip(s[i][a:a+n],s[j][b:b+n]):
            row=np.zeros(88,dtype=np.int64);row[x]-=1;row[y]+=1;row[83+g]-=1;rows.append(row%83)
    a=np.array(rows);rank=0;pivots=[]
    for c in range(88):
        ix=np.flatnonzero(a[rank:,c])
        if not len(ix):continue
        p=rank+int(ix[0]);a[[p,rank]]=a[[rank,p]]
        a[rank]=a[rank]*pow(int(a[rank,c]),-1,83)%83
        for j in range(len(a)):
            if j!=rank:a[j]=(a[j]-a[j,c]*a[rank])%83
        pivots.append(c);rank+=1
    free=[j for j in range(88) if j not in pivots]
    basis=np.zeros((88,len(free)),dtype=np.int64)
    for q,j in enumerate(free):basis[j,q]=1
    for i,p in enumerate(pivots):basis[p]=-a[i,free]%83
    # Equal coordinate functionals mean an unconditional collision.
    forced=[(x,y) for x in range(83) for y in range(x+1,83) if np.array_equal(basis[x],basis[y])]
    return rank,len(forced)

def physical(packet):
    k=packet['key'];pos=[k['deck'].index(c) for c in range(83)];initial=pos.copy();events=0
    if k['family']=='near_class':
        inverse=[]
        for pull in k['actions']:
            push=[0]*83
            for dst,src in enumerate(pull):push[src]=dst
            inverse.append(push)
    else:
        push=[0]*83
        for dst,src in enumerate(k['S']):push[src]=dst
    for msg,ct in zip(packet['plaintext'],packet['S']):
        pos=initial.copy()
        for letter,observed in zip(msg,ct):
            emitted=pos.index(k['read'][letter]);assert emitted==observed
            if k['family']=='near_class':pos=[inverse[letter][p] for p in pos]
            else:
                pos=[push[p] for p in pos];x=k['Q'][k['read'][letter]];y=k['target'][letter]
                pos=[y if p==x else x if p==y else p for p in pos]
            events+=1
    return events

def main():
    r2.clock('stage2 independent physical and full-matrix controls')
    laws=r2.read('PROTOCOL.json')['laws'];events=0;rows=[]
    for law in laws:
        packets=json.loads((r2.GEN/(law+'_checks.json')).read_text())
        for p in packets:events+=physical(p)
        for p in packets[:1]:
            rank,forced=direct_linear(p['S']);graph=r2.rotation(p['S'])
            # In different connected components a coordinate offset is free,
            # hence only same-component pairs can be forced equal.
            actual=graph[0]
            # Graph denominator is independently counted here.
            adj={}
            for i,a,j,b,n in r2.MAPS:
                for x,y in zip(p['S'][i][a:a+n],p['S'][j][b:b+n]):adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
            seen=set();den=0
            for x in adj:
                if x in seen:continue
                q=[x];seen.add(x)
                for y in q:
                    for z in adj[y]:
                        if z not in seen:seen.add(z);q.append(z)
                den+=len(q)*(len(q)-1)//2
            assert abs(actual-forced/max(1,den))<1e-12
            rows.append(dict(law=law,direct_rank=rank,forced_pairs=forced,graph_denominator=den))
    s=[[(t+5*j)%83 for t in range(n)] for j,n in enumerate([98,102,117,101,136,123,118,119,113])]
    good=r2.rotation(s);assert good[0]==good[2]==good[3]==0
    perm=np.random.default_rng(20261028).permutation(83).tolist();renamed=[[perm[c] for c in row] for row in s];assert r2.rotation(renamed)==good
    wrong=[row.copy() for row in s];wrong[7][70]=(wrong[7][70]+1)%83;bad=r2.rotation(wrong);assert bad[0]>0
    r2.put('PHYSICAL_AND_LINEAR_CONTROLS.json',dict(packets=36,characters=events,physical_method='Card-to-slot push implementation versus production slot-to-card pulls; anchor swaps update card positions.',direct_linear_rows=rows,rotation_positive=good,arbitrary_relabel_invariant=True,single_changed_arrow=bad,scope='Independent supplied-key and necessary-obstruction controls, not recovery or Eye-key fitting.'))
    r2.clock('stage2 physical/linear controls checkpoint')
    print(json.dumps(dict(packets=36,characters=events,direct_linear=9,positive=True)))

if __name__=='__main__':main()
