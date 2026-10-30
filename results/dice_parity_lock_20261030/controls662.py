from common662 import *
from graph662 import *
from certify662 import check_cycle,certify,independent
from itertools import combinations

def brute(v,e):
    for k in range(len(v)+1):
        for d in combinations(v,k):
            if colouring(v,e,d) is not None:return k

def run():
    clock('stage1_before');count=0
    for n in range(1,6):
        possible=list(combinations(range(n),2))
        for mask in range(1<<len(possible)):
            e=[p for i,p in enumerate(possible) if mask>>i&1];r=solve(list(range(n)),e,2)
            assert r['exact'] and r['lower']==brute(list(range(n)),e),(n,mask,r);count+=1
    known=[]
    for n in (1,2,3,4,5,6,7,8,9):
        es=list(combinations(range(n),2));r=solve(list(range(n)),es,5)
        assert r['exact'] and r['lower']==max(0,n-2);known.append(['clique',n,r['lower']])
    for k in (1,2,4,12,20):
        bodies=[[3*j,3*j+1,3*j+2,3*j] for j in range(k)]
        r=measure(bodies);assert r['exact'] and r['lower']==k;certify(bodies,r);known.append(['triangles',k,k])
    bodies=[[0,1],[2,3]]
    v,e,_,_=graph(bodies);assert set(map(frozenset,e))==set(independent(bodies)[1])
    faults=[]
    def caught(name,fn):
        try:fn()
        except AssertionError:faults.append(name)
        else:raise AssertionError('undetected '+name)
    def cross():assert set(map(frozenset,graph(bodies,True)[1]))==set(independent(bodies)[1])
    caught('cross_body_edges',cross)
    def origin():
        b=[[0,1,2],[0,1]];_,_,_,u=graph(b)
        seen={};offset=0
        for s in b:
            for t,a in enumerate(s):seen.setdefault(a,set()).add((offset+t)%2)
            offset+=len(s)
        assert sum(len(x)==2 for x in seen.values())==u
    caught('concatenated_parity_origin',origin)
    edges={frozenset(p) for p in [(0,1),(1,2),(2,0),(2,3),(3,0)]}
    caught('repeated_cycle_vertex',lambda:check_cycle([0,1,2,0,2],edges))
    caught('even_cycle',lambda:check_cycle([0,1,2,3],edges))
    save(P/'CONTROLS.json',dict(status='PASS',small_graphs=count,known=known,faults_caught=faults,logic_repairs=1,formatting_repairs=0))
    clock('stage1_checkpoint')
if __name__=='__main__':run()
