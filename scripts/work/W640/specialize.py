"""Partial evaluation of the move guards in W572 Transport, capped audit cases only."""
from inspect import getsource
from time import process_time as cpu
from unittest.mock import patch
import project,trial
from inputs import out,save
from solve import change,timed
from screen640 import data
from audit640 import native

def evaluate(p,m):
    src=getsource(project.Transport)
    before='for arc,x in zip(arcs,before):'
    after='for arc,x in [(arcs[fixed_move[d]],before[fixed_move[d]])]:'
    assert src.count(before)==1
    namespace=vars(project).copy()
    namespace['fixed_move']=m
    exec(src.replace(before,after),namespace)
    # native() adds all 83 unit clauses before making the first query.
    with patch.object(project,'Transport',namespace['Transport']):
        return native(p,m)

def main():
    start=cpu()
    audit=trial.read(out/'audit.json')
    assert len(audit['rows'])==14
    cases=data()
    rows=[]
    for label,results in audit['rows']:
        special=label in ('prepared','error')
        p,r=cases[6 if special else int(label)-1]
        if special:
            p=change(p,(5,33,1))
            p['glyphs']=[row[:] for row in p['glyphs']]
            p['glyphs'][5][33]=27
            if label=='error': p=change(p,(0,33,16))
        rank=2 if label=='error' else r['rank']
        for j,(status,elapsed) in enumerate(results,1):
            if status!='UNKNOWN': continue
            try:
                ans,t=timed(evaluate,p,r['offers'][j-1])
                assert ans==(j==rank)
                rows.append([label,j,ans,t])
            except TimeoutError:
                rows.append([label,j,'UNKNOWN',12])
    save('specialized.json',dict(cpu=cpu()-start,rows=rows))
    print(rows,cpu()-start)
if __name__=='__main__': main()
