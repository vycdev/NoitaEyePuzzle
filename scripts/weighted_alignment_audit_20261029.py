"""Independent finite-window oracle and synthetic generation/measurement checks."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import numpy as np
import weighted_alignment_20261029 as W


def oracle(S,cuts,weights,mode):
    rows=[]
    for i in range(len(S)):
        for j in range(i,len(S)):
            for off in range(8 if i==j else 1-len(S[i]),len(S[j])):
                lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(S[i]),len(S[j])-off)
                windows=[]
                for s in range(lo,hi-11):
                    for e in range(s+12,min(hi,s+64)+1):
                        score=0.;both=bad=ident=0
                        for a in range(s,e):
                            ident+=S[i][a]==S[j][a+off]
                            for b in range(s,a-1):
                                d=a-b
                                if d>31:continue
                                x=S[i][a]==S[i][b];y=S[j][a+off]==S[j][b+off]
                                z=1 if x and y else 2 if x else 3 if y else 0
                                k=0 if d<=3 else 1 if d<=7 else 2 if d<=15 else 3
                                score+=weights[k][z];both+=z==1;bad+=z>=2
                        if score>0:windows.append((s,e,score,both,bad,ident))
                def rank(h):return (round(h[2],9),-(h[1]-h[0]),-h[0])
                bs={};be={}
                for h in windows:
                    if h[0] not in bs or rank(h)>rank(bs[h[0]]):bs[h[0]]=h
                    if h[1] not in be or rank(h)>rank(be[h[1]]):be[h[1]]=h
                for h in windows:
                    a=bs[h[0]]==h;b=be[h[1]]==h
                    if (a and b) if mode==0 else (a or b):
                        rows.append((i,j,*h[:2],off,*h[2:]))
    return rows


def native(S,cuts,weights,mode,label):
    prefix=W.GEN/f'audit_{label}_{mode}'
    inp=Path(str(prefix)+'.input')
    inp.write_text(str(len(S))+'\n'+'\n'.join(f'{len(s)} {c} '+' '.join(map(str,s)) for s,c in zip(S,cuts))+'\n'+' '.join(map(str,np.asarray(weights).ravel()))+'\n')
    subprocess.run([str(W.GEN/'scan'),str(inp),str(prefix),str(mode)],check=True,capture_output=True)
    q=Path(str(prefix)+'.windows');r=np.loadtxt(q,ndmin=2) if q.stat().st_size else np.empty((0,10))
    return r,np.fromfile(str(prefix)+'.edges',dtype=W.EDGE)


def main():
    W.checkpoint('audit_before')
    weights=W.read(W.OUT/'LIKELIHOOD.json')['pooled_llr'];rng=np.random.default_rng(202610290329)
    checks=[];comparisons=0
    for case in range(6):
        S=[rng.integers(0,83,29+case).tolist(),rng.integers(0,83,31+case).tolist()]
        if case%2:
            S[1][8:25]=[(v+17)%83 for v in S[0][4:21]]
        cuts=[case%3,case%4]
        for mode in (0,1):
            expected=oracle(S,cuts,weights,mode);found,edges=native(S,cuts,weights,mode,str(case))
            assert len(expected)==len(found)
            if expected:assert np.allclose(np.asarray(expected),found[:,1:],rtol=1e-9,atol=1e-8)
            comparisons+=len(expected)
            labels=rng.permutation(83);T=[[int(labels[v]) for v in s] for s in S]
            renamed,ee=native(T,cuts,weights,mode,str(case)+'r')
            assert np.array_equal(found,renamed)
            assert edges.tobytes()==ee.tobytes() # includes literal equality, preserved by common renaming
            for row in edges:
                h=found[row['w']];i,j,s,e,off=map(int,h[1:6]);t=int(row['a']);col=0
                assert s<=t<e and int(row['b'])==t+off
                for u in range(s,e):
                    d=abs(t-u)
                    if not 2<=d<=31:continue
                    a=S[i][t]==S[i][u];b=S[j][t+off]==S[j][u+off]
                    z=1 if a and b else 2 if a else 3 if b else 0
                    k=0 if d<=3 else 1 if d<=7 else 2 if d<=15 else 3
                    col+=weights[k][z]
                assert np.isclose(col,row['f'][2],rtol=1e-6,atol=1e-6)
            checks.append(dict(case=case,mode=mode,windows=len(found),edges=len(edges),oracle=True,renaming=True,column_scores=True))
    plants=W.packets('training');events=0
    for p in plants:
        for h in W.intended(p):
            assert p['pt'][h['i']][h['s']:h['e']]==p['pt'][h['j']][h['s']+h['off']:h['e']+h['off']];events+=1
        cuts=[]
        for i,s in enumerate(p['S']):
            prefix=[]
            for other in p['S'][:i]:
                t=0
                while t<min(len(s),len(other)) and s[t]==other[t]:t+=1
                prefix.append(t)
            cuts.append(max([0]+prefix))
        assert p['cuts']==cuts
    W.put('AUDIT.json',dict(pass_=True,finite_oracles=len(checks),candidate_windows_compared=comparisons,
                            planted_pairs_verified=events,checks=checks,scope='finite correctness and label-invariance checks; not extra recovery or statistical power cases'))
    W.checkpoint('audit_after');print(json.dumps(dict(audit='PASS',oracles=len(checks),windows=comparisons,copy_pairs=events)))


if __name__=='__main__':main()
