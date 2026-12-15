"""Close more of the paired control decisions with the unmodified fast solvers."""
from tight import *

def prior_runs():
    prev=json.loads((OUT/'two.json').read_text())
    first=json.loads((OUT/'fast.json').read_text())
    second=json.loads((OUT/'tight.json').read_text())
    overlay(prev,first['rows'])
    for item in second['passes']:overlay(prev,item['rows'])
    return prev

def main():
    before=time.monotonic()
    E=ExceptionPair(two=True,fast=True)
    prev=prior_runs()
    pkt=list(alltraces())
    passes=[]
    # One common initial slice, then only missing proofs. Counts remain explicit for any unresolved scope.
    for scope,sec,ceiling in [('all',.023,(180,126)),('one',.12,(232,139)),('either',.16,(245,145))]:
        rows=[]
        for i,(name,d,ev,full) in enumerate(pkt):
            if name=='eye':continue
            n,k,data=prev['rows'][i]
            assert (n,k)==(name,d)
            E.load(ev,full=full)
            for j,((b,e,s),q) in enumerate(zip(prev['settings'],data)):
                ix=[z for z in range(2) if q[z][0]==4]
                if scope=='one' and len(ix)!=1:continue
                if scope=='either' and any(E.cpu[z]>=ceiling[z] for z in ix):continue
                ix=[z for z in ix if E.cpu[z]<ceiling[z]]
                if not ix:continue
                for z,v in zip(ix,E.trial(books()[b],tuple(e),s,sec,ix)):q[z]=v
                assert len({v[0]==3 for v in q if v[0]!=4})<=1
                rows.append([i,j,*q])
            print(scope,i,len(rows),Counter((x[0],y[0]) for x,y in data),E.cpu,flush=True)
        passes.append(dict(scope=scope,slice=sec,rows=rows))
        save('nulls.json',dict(passes=passes,cpu=E.cpu,elapsed=time.monotonic()-before))
    E.close()

if __name__=='__main__':main()
