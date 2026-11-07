"""Strict1084nulls and an exact unknown-bank parent-source contradiction."""
from pb1160_model import *
import ctypes,numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def parent_exclusion(d,pt,ct):
    # Equations B[a]-Y[p]=z, Y[p]=-K[p]. A conflicting graph cycle is
    # impossible for EVERY bank/dial choice, even without injectivity.
    adj=collections.defaultdict(list);values={};edges=[]
    for b,(row,cy) in enumerate(zip(pt,ct)):
        for t,(a,g) in enumerate(zip(row,cy)):
            p=driven_phase(d,b,t,row);z=raw(g,b,t);u=a;v=27+p;atom=dict(body=b,clock=t,source_rank=a,phase=p,raw=z,glyph=g);edges.append(atom);adj[u].append((v,(-z)%83,len(edges)-1));adj[v].append((u,z,len(edges)-1))
    parents={}
    for start in adj:
        if start in values:continue
        values[start]=0;queue=collections.deque([start]);parents[start]=None
        while queue:
            u=queue.popleft()
            for v,delta,i in adj[u]:
                want=(values[u]+delta)%83
                if v in values:
                    if values[v]!=want:
                        witness={i};x=u
                        while parents[x] is not None:
                            par,j=parents[x];witness.add(j);x=par
                        x=v
                        while parents[x] is not None:
                            par,j=parents[x];witness.add(j);x=par
                        atoms=[edges[j] for j in sorted(witness)];return dict(proof='Inconsistentmod83cycleinB[a]-Y[p]=z;no bank or dial assignment, injective or otherwise, can encode the parent source as this child.',atoms=atoms,all_banks_and_dials_excluded=True,required=want,actual=values[v])
                else:values[v]=want;parents[v]=(u,i);queue.append(v)
    return None

def strict_null(d,parent,seed,truth=None):
    ns=dict(globals(),exclusion=lambda m,pt,ct:parent_exclusion(d,pt,ct));defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns);return ns['make_null'](None,parent,seed,truth=truth)

def prepare():
    # Only the pure independent detector is required by the strict null law.
    source=(ROOT/'scripts/pd1143_metrics.cpp').read_text();source=source[:source.index('// Result:')];p=ROOT/'scripts/pb1160_detector.cpp';p.write_text(source)
    subprocess.run(['clang++','-std=c++17','-O2','-dynamiclib',str(p),'-o',str(G/'independent.dylib')],check=True)

if __name__=='__main__':prepare()
