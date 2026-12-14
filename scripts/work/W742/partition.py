"""Refute whole sets of pool-size combinations by overloaded intervals."""
from common import *
from capacity import prepare,minimum,cap_ok
from complete import choose
from collections import Counter


def refute(p,s):
    fixed,req,free,ms,slack=prepare(p,s)
    L=len(free)
    active=[x for x in range(p.A) if fixed[x] and ms[x][0]>len(fixed[x])]
    assert any(not f for f in fixed)
    costs={(x,m):minimum(p,fixed[x],req[x],free,m) for x in active for m in ms[x]}
    evidence={}
    leftover=[]
    for sizes in choose([ms[x] for x in active],slack):
        which=list(zip(active,sizes))
        best=None
        for points in evidence:
            i,j=points
            if sum(costs[w][points] for w in which)>(j-i)%L:
                best=points;break
        if best is None:
            v,i,j=max((sum(costs[w][i,j] for w in which)-(j-i)%L,i,j) for i in range(L)
                      for j in range(L) if i!=j)
            if v<=0:
                leftover.append(sizes)
                continue
            best=i,j
        evidence.setdefault(best,[]).append(which)
    counts=[]
    allsites=set.union(*fixed)
    for (i,j),cases in evidence.items():
        seen=set()
        for case in cases:
            for x,m in case:
                if (x,m) in seen:continue
                seen.add((x,m))
                lower=costs[x,m][i,j]
                assert not cap_ok(p.n,req[x],fixed[x],allsites-fixed[x],m,free[i],free[j],lower-1)
            assert sum(costs[w][i,j] for w in case)>(j-i)%L
        counts.append([free[i],free[j],len(cases)])
    return counts,leftover


def main():
    before=time.process_time()
    cells={label(st):st for st in settings()}
    wires,_=inputs()
    rows=[]
    for r in json.loads((OUT/'remainder.json').read_text())['cells']:
        if r['code']!=3:continue
        j=r['panel'];i=r['offset'];st=cells[r['cell']]
        t=[24,20][j];gs=wires[j][st.start:st.start+t]
        p=packet(st,gs,True)
        s=source(st.lang)[0][i:i+t]
        counts,left=refute(p,s)
        print(i,counts[:4],len(left),flush=True)
        rows.append(dict(cell=label(st),panel=j,offset=i,certificates=counts,left=len(left)))
    save('partition.json',dict(cpu=time.process_time()-before,cells=rows))


if __name__=='__main__':main()
