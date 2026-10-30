import collections
import itertools
import json
import math
import os
import subprocess
import time
from common import *

def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q

def parity(p):
    return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2

def canonical(seq,n):
    m={};v=0
    for x in seq:
        if x not in m:m[x]=len(m)
        v=v*n+m[x]
    return v

def kernels(n,length):
    # Different recursion from the encoder: insert blocks of an equality partition.
    words=[()]
    for _ in range(length):
        words=[w+(a,) for w in words for a in range(min(n,max(w,default=-1)+2)) if not w or a!=w[-1]]
    return {canonical(w,n):len(set(w)) for w in words}

def replay(path,n,a,lf):
    expected=kernels(n,10);seen=set();chars=0
    weighted=sum(math.prod(range(n-r+1,n+1)) for r in expected.values())
    assert weighted==n*(n-1)**9
    for line in path.read_text().splitlines():
        row=list(map(int,line.split()));c,bits=row[:2];us=[row[2:2+n],row[2+n:2+2*n]]
        assert c not in seen and len(row)==2+2*n
        assert all(sorted(u)==list(range(n)) for u in us)
        assert parity(us[0])==parity(us[1])
        assert all(u[r]!=letter for letter,u in enumerate(us) for r in range(a))
        # Complete the unused third action explicitly; do not pretend it was searched.
        if a==3:
            u2=next(p for p in itertools.permutations(range(n)) if parity(p)==parity(us[0]) and all(p[r]!=2 for r in range(a)))
            us.append(list(u2))
        s=us[0];si=inverse(s)
        factors=[[si[u[i]] for i in range(n)] for u in us]
        assert all(parity(t)==0 for t in factors)
        # Scatter card coordinates, never gather the site's face deck.
        inv=[inverse(u) for u in us];pos=list(range(n));last=None;history=[];out=[]
        word=[(bits>>(9-j))&1 for j in range(10)]
        for v in word:
            loc=pos.copy()
            if lf and last is not None and loc[last]<a:
                other=loc.index(a);loc[last],loc[other]=loc[other],loc[last]
            reader=(sum(history)-v)%a if lf else v
            face=loc.index(reader);assert face!=last
            out.append(face);last=face;pos=[inv[v][site] for site in pos]
            history=(history+[v])[-3:]
        assert canonical(out,n)==c
        seen.add(c);chars+=10
    assert seen==set(expected)
    return dict(status='PASS',certificates=len(seen),scatter_ticks=chars,named_words_length10=weighted)

def cycles(mapping):
    found=set()
    for start in mapping:
        path=[];v=start
        while v in mapping and v not in path:
            path.append(v);v=mapping[v]
        if v in path:
            cyc=path[path.index(v):]
            if len(cyc)>1:found.add(tuple(sorted(cyc)))
    return len(found)

def structural_counterexamples():
    n=5;ps=list(itertools.permutations(range(n)))
    legal=[[p for p in ps if p[0]!=a and p[1]!=a] for a in (0,1)]
    laws={'constant0':(0,)*8,'constant1':(1,)*8,'alternating01':(0,1)*4,'blocked0011':(0,0,1,1)*2,'blocked00001111':(0,)*4+(1,)*4}
    hist={law:[collections.Counter() for _ in range(3)] for law in laws}
    total=0;witness=None;identity_checks=0
    for u0 in legal[0]:
        for u1 in legal[1]:
            if parity(u0)!=parity(u1):continue
            total+=1;us=[u0,u1];sig=[u1[x] for x in inverse(u0)];values={}
            for law,w in laws.items():
                ds=[list(u0),list(u1)];outs=[[],[]]
                for a in w:
                    for side in (0,1):
                        outs[side].append(ds[side][a]);ds[side]=[ds[side][x] for x in us[a]]
                    assert outs[1][-1]==sig[outs[0][-1]];identity_checks+=1
                arrows=dict(zip(*outs));assert len(set(arrows.values()))==len(arrows)
                first=next((i+1 for i,(x,y) in enumerate(zip(*outs)) if x==y),9)
                z=[first,cycles(arrows),len({x for x,y in zip(*outs) if x==y})]
                values[law]=z
                for h,v in zip(hist[law],z):h[v]+=1
            if witness is None and len({tuple(z) for z in values.values()})>1:
                witness=dict(U0=u0,U1=u1,relative_face_map=sig,values=values)
    spread=[]
    for j in range(3):
        pairs=[]
        for a,b in itertools.combinations(laws,2):
            tv=sum(abs(hist[a][j][x]-hist[b][j][x]) for x in set(hist[a][j])|set(hist[b][j]))/(2*total)
            pairs.append((tv,a,b))
        spread.append(dict(statistic=f'S{j+1}',max_total_variation=max(pairs)[0],pair=list(max(pairs)[1:])))
    return dict(keys=total,continuation_length=8,uniform_key_support='all universally legal same-parity action pairs; fixed D and readers',histograms={k:[dict(h) for h in v] for k,v in hist.items()},max_TV=spread,fixed_fork_action_witness=witness,constant_relative_map_checks=identity_checks)

def counting_bound():
    n=83;fac=math.factorial(n);st=[0]*(n+1);st[0]=1
    for k in range(1,n+1):
        ns=[0]*(n+1)
        for c in range(1,k+1):ns[c]=st[c-1]+(k-1)*st[c]
        st=ns
    rows=[]
    for a in (27,30):
        for m in (4,8):
            support=sum(st[n-d] for d in range(m+1) if d%2==m%2)
            K=fac*(fac//math.factorial(n-a))*fac*support**a
            # N*(N-1)^(L-1) > K*A^L. This is only a sufficient obstruction.
            L=1
            while n*(n-1)**(L-1)<=K*a**L:L+=1
            rows.append(dict(N=n,A=a,m=m,upper_log2_key_support=math.log2(K),first_length_for_counting_obstruction=L,obstructs_1027=L<=1027))
    return rows

def main():
    clock('stage1 final certificate census before')
    t0=time.monotonic();rows=[]
    subprocess.run(['clang++','-O3','-std=c++17',str(O/'toys.cpp'),'-o',str(G/'toys_final')],check=True,env={**os.environ,'TMPDIR':str(G/'tmp')})
    for n,a in ((5,2),(6,2),(6,3)):
        for fam in ('K0','LF4'):
            t=time.monotonic();dest=G/f'final_toy_{n}_{a}_{fam}.json';cert=G/f'cert_{n}_{a}_{fam}.txt'
            with dest.open('x') as f:subprocess.run([str(G/'toys_final'),str(n),fam,str(a),str(cert)],stdout=f,check=True,timeout=800)
            z=json.loads(dest.read_text());z['certificate_audit']=replay(cert,n,a,fam=='LF4');z['seconds_including_replay']=time.monotonic()-t
            rows.append(z);print(n,a,fam,z['certificate_audit'],flush=True)
    save('EXACT_SUPPORT.json',dict(rows=rows,seconds=time.monotonic()-t0))
    save('STRUCTURAL_COUNTEREXAMPLES.json',structural_counterexamples())
    save('COUNTING_BOUND.json',dict(rows=counting_bound()))
    clock('stage1 checkpoint complete; Stage2 gate has three symmetry pivots')

if __name__=='__main__':main()
