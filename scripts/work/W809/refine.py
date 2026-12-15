"""Revisit practice only. Mark all failures of the restricted catalog as capped."""
from domain import tape,save,OUT
from decide import Route
from withheld import packets,tiny
import time,json

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'withheld.json').read_text())['rows']
    solvers=[Route(0,'priority'),Route(1,'reverse'),Route(1,'sparse')]
    checks=[tiny(p) for p in solvers[:2]]
    assert checks[0]==checks[1]
    print(checks,flush=True)
    rows=[]
    for j,(lang,i,f,s,l,A,pos,change) in enumerate(packets()):
        for edit,ev in enumerate((pos,change)):
            orig=prior[j*2+edit][-1]
            trial=[]
            for k,x in enumerate(solvers):
                if k==1 and orig[1]['status']!='CAP':continue
                if k==2 and any(z['status']!='CAP' for z in orig+[q[-1] for q in trial]):continue
                z=x.run(ev,tape(i),s,l,A,limit=.75 if k==0 else .45)
                if z['status']!='CAP':
                    if not edit or k==2:assert z['status']=='YES'
                    assert all(v['status'] in (z['status'],'CAP') for v in orig+[q[-1] for q in trial])
                trial.append([k,z])
            rows.append([j,edit,trial])
        print(j,A,l,[[z['status'] for k,z in row[-1]] for row in rows[-2:]],flush=True)
    for x in solvers:x.close()
    save('refine',dict(tiny=checks,rows=rows,elapsed=time.monotonic()-start,cpu=[x.cpu for x in solvers]))

if __name__=='__main__':main()
