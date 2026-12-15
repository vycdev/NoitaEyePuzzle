"""Last small budget for the three English nulls and one-sided decisions."""
from nulls import *

def main():
    before=time.monotonic()
    E=ExceptionPair(two=True,fast=True)
    prev=prior_runs()
    for r in json.loads((OUT/'nulls.json').read_text())['passes']:overlay(prev,r['rows'])
    out=[]
    for i,(name,d,ev,full) in enumerate(alltraces()):
        n,k,data=prev['rows'][i]
        assert (n,k)==(name,d)
        E.load(ev,full=full)
        for j,((b,e,s),q) in enumerate(zip(prev['settings'],data)):
            ix=[z for z in range(2) if q[z][0]==4]
            if not ix:continue
            if len(ix)==2 and not b.startswith('EN'):continue
            ix=[z for z in ix if E.cpu[z]<(34,6)[z]]
            if not ix:continue
            for z,v in zip(ix,E.trial(books()[b],tuple(e),s,1 if b.startswith('EN') else .45,ix)):q[z]=v
            assert len({v[0]==3 for v in q if v[0]!=4})<=1
            out.append([i,j,*q])
    E.close()
    print(Counter((x[0],y[0]) for i,j,x,y in out),E.cpu,flush=True)
    save('last_checks.json',dict(rows=out,cpu=E.cpu,elapsed=time.monotonic()-before))
if __name__=='__main__':main()
