"""Follow-up 4. Same rule and anchors, all selector positions available."""
import json
import sys
from common import OUT, CELLS, label, frames, cpu, write
from eyes import problem
from permutation import signed, compare


def finish(diff):
    start=cpu()
    plans=json.loads((OUT/'orders.json').read_text())
    first=json.loads((OUT/f'signed_{diff}.json').read_text())
    assert len(first['cases'])==12
    before=first['cpu'] + plans['cpu']
    # Also reserve CPU for order development and input cross-checks.
    remaining=1390-before
    todo=[r for r in first['cases'] if r['status']=='UNKNOWN']
    ids={label(c):i for i,c in enumerate(CELLS)}
    cases=[]
    messages,bases=frames.inputs(),frames.decks()
    for r in todo:
        assert r['leaves']==1 and r['depth']==32
        ci=ids[r['cell']]
        plan=plans['cases'][ci]
        assert plan['cell']==r['cell']
        packet,ev,d=problem(CELLS[ci],messages,bases)
        budget=(remaining-(cpu()-start))/(len(todo)-len(cases))
        if budget<0.5:
            break
        res=signed(ev,d,82,plan['order'],diff,budget,anchor=r['anchor'])
        print(ci,r['cell'],res['status'],res['nodes'],res['depth'],res['total_cpu'],flush=True)
        cases.append(dict(cell=r['cell'],**res))
        write(f'full_{diff}.json',dict(before=before,cpu=cpu()-start,cases=cases))


def summarize():
    attempts=[]
    for diff in (0,1):
        results={}
        for name in ('signed','full'):
            r=json.loads((OUT/f'{name}_{diff}.json').read_text())
            print(name,diff,r['cpu'])
            for row in r['cases']:
                key=row['cell']
                if name=='full':
                    assert results[key]['status']=='UNKNOWN' and results[key]['anchor']==row['anchor']
                results[key]=row
        attempts.append(results)
    for c in CELLS:
        name=label(c)
        a,b=[x[name] for x in attempts]
        print(name,compare(a,b),a['anchor'],a['closed'],a['min_depth'],a['depth'],a['min_terms'],b['min_terms'])


if __name__=='__main__':
    if sys.argv[1]=='check':
        summarize()
    else:
        finish(int(sys.argv[1]))
