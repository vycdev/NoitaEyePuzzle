"""Refine only open exception cells. The input labels, sizes and samplers never change."""
from two import *

def single():
    E=ExceptionPair()
    results=[]
    orig=json.loads((OUT/'exception.json').read_text())
    for i,(name,d,ev,full) in enumerate(alltraces()):
        n,k,data=orig['rows'][i]
        assert (n,k)==(name,d)
        E.load(ev,full=full)
        for j,((b,e,s),q) in enumerate(zip(orig['settings'],data)):
            if not any(z[0]==4 for z in q):continue
            v=E.trial(books()[b],e,s,1.)
            results.append([i,j,v])
            assert all(x[0]<3 for x in v)
    E.close()
    return dict(cpu=E.cpu,rows=results)

def main():
    before=time.monotonic()
    prior=single()
    E=ExceptionPair(two=True,fast=True)
    stats=tiny(E)
    control=plants(E)
    print('positive',stats,Counter((x[0],y[0]) for x,y in control),E.cpu,flush=True)
    prev=json.loads((OUT/'two.json').read_text())
    assert len(prev['rows'])==34
    rows=[]
    def write():
        save('fast.json',dict(single=prior,controls=stats,plants=control,fields='packet_index setting_index merged_pair merged_clock',
             rows=rows,cpu=[x+y for x,y in zip(prior['cpu'],E.cpu)],elapsed=time.monotonic()-before))
    for i,(name,d,ev,full) in enumerate(alltraces()):
        n,k,data=prev['rows'][i]
        assert (n,k)==(name,d)
        E.load(ev,full=full)
        hist=Counter()
        for j,((b,e,s),q) in enumerate(zip(prev['settings'],data)):
            ix=[z for z in range(2) if q[z][0]==4]
            if not ix:continue
            if max(E.cpu)>146:break
            extra=E.trial(books()[b],tuple(e),s,.055 if i<2 else .004,ix)
            for z,v in zip(ix,extra):q[z]=v
            assert len({v[0]==3 for v in q if v[0]!=4})<=1
            rows.append([i,j,*q]);hist[q[0][0],q[1][0]]+=1
        print(i,n,k,len(rows),hist,E.cpu,flush=True)
        write()
        if max(E.cpu)>146:break
    E.close()
    write()
if __name__=='__main__':main()
