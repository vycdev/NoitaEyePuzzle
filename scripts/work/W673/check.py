"""Re-enumerate the real all-phase targets by a modular high/low split."""
import json
from itertools import combinations_with_replacement
from collections import Counter
import time
from main import S,A,P,X,COL,OUT,save,shuffle,build,execute,targets
from frames import series

def run():
    t0=time.monotonic()
    build('check')
    records=[]
    nrecord=Counter()
    def add(f,n,law,deal,word):
        nrecord[f]+=1
        records.append(f"{f} {nrecord[f]} {n} {law} {int(deal)} {len(word)} "+' '.join(map(str,word)))
    def stride(i,offsets):
        v=[pow(A,k,P) for k in offsets]
        records.append('0 '+str(i)+' '+' '.join(map(str,v+[1]*(11-len(v)))))
    stride(0,range(11))
    add(1,83,1,1,COL[0])
    # Redo target construction without reading any output of the solver.
    common=list(zip(*(x[1:] for x in X)))
    far=list(zip(*(x[:0:-1] for x in X)))
    for group,name,v,ranges in targets():
        if group=='A1':
            for l,h in ranges:
                for law in range(3):
                    for direction in (1,-1):
                        add(1,h-l+1,law,False,[x-l for x in v[::direction]])
    sizes=set()
    for drop in (0,1):
        lengths=[len(x)-drop for x in X]
        for lo in range(min(lengths)+1):
            for hi in range(max(lengths),256):
                sizes.add((hi-lo+1,tuple(y-lo for y in lengths)))
    for n,v in sorted(sizes):
        for d in (1,-1):
            for deal in (0,1):
                for law in range(3-deal):
                    add(2,n,law,deal,v[::d])
    perm=shuffle(S)
    for k in range(len(common)):
        for p in (k+1,-1-k):
            seq=[(x[p-1],x[p]) for x in X]
            for d in (1,-1):
                vals=[x for _,x in seq[::d]]
                for deal in (0,1):
                    for law in range(3-deal):
                        add(1,83,law,deal,vals)
                        if law<2:add(4,83,law,deal,vals)
                for opt,alphabet in enumerate([list(range(83)),perm,list(map(perm.index,range(83)))]):
                    v=[alphabet.index(x) for _,x in seq[::d]]
                    prev=[alphabet.index(y) for y,_ in seq[::d]]
                    for mode in range(0 if opt else 1,4):
                        out=[]
                        for y,x in zip(prev,v):
                            alphabet2=list(range(83))
                            if mode==1:alphabet2.remove(y)
                            if mode==2:
                                alphabet2[y]=82
                                alphabet2.pop()
                            if mode==3:alphabet2=alphabet2[y+1:]+alphabet2[:y]
                            out.append(alphabet2.index(x))
                        for law in range(2):
                            for deal in range(2):
                                add(3,len(alphabet2),law,deal,out)
                    for nrej in [1,2]:
                        for before in combinations_with_replacement(range(9),nrej):
                            out=v.copy()
                            for i in reversed(before):
                                out.insert(i,prev[i])
                            for law in range(2):
                                add(3,83,law,0,out)
    panels,old,_=series()
    for v in panels:
        if v not in old:
            for d in (1,-1):
                for law in range(2):
                    for deal in range(2):
                        add(6,83,law,deal,v[::d])
    for step in range(2,257):
        stride(step,[step*j for j in range(9)])
        for v in common+far:
            for d in (1,-1):
                for law in range(2):add(5,83,law,0,v[::d])
    count=300
    for drop in (0,1):
        for right in (0,1):
            offsets=[sum(len(x)-drop for x in X[:j+right]) for j in range(9)]
            for sign in (-1,1):
                count+=1
                stride(count,[sign*(y-offsets[0]) for y in offsets])
                for v in (far if right else common):
                    for law in range(2):add(5,83,law,0,v)
    logs,elapsed=execute('check','\n'.join(records)+'\n')
    hits=[]
    totals={}
    for line in logs:
        name,values=line.split(' ',1)
        if name=='controls':controls=int(values)
        if name=='hit':hits.append(list(map(int,values.split())))
        if name=='checked':
            f,queries,blocks,probes=map(int,values.split())
            totals[f]=dict(queries=queries,high_blocks=blocks,low_candidates=probes)
    res=dict(recursive=False,controls=controls,queried=totals,hits=hits,seconds=elapsed,wall_seconds=time.monotonic()-t0)
    print(res)
    save('check.json',res)
    # First query is the positive control. All intentionally impossible
    # range and repeated-card queries are counted only in the main menu.
    assert hits==[[1,1,-1,-1,S]]
    assert controls==144+263*72
    for i,name in enumerate(['phases','ranges','contexts','exception','spaced','frames'],1):
        ref=json.loads((OUT/(name+'.json')).read_text())
        if i==1:
            expected=1+sum(ref['tests_per_packet'].values())-sum(
                6 for g,k,v,r in targets() if g=='A1' for l,h in r if min(v)<l or max(v)>h)
            assert not ref['length']['observed'] and not ref['columns']['observed']
        else:
            assert not ref['hit']
            if i==4:expected=ref['draw_settings']+ref['deal_settings']
            elif i==6:expected=ref['all_phase_tests']
            else:expected=ref['settings']
        assert totals[i]['queries']==expected,(i,expected,totals[i])
if __name__=='__main__':run()
