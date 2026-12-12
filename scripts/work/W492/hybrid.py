"""Hybrid ties for the legal seven-card alternates and paired truths."""
import json,subprocess,time
import tc1481_stages as t
from inputs import WORK,OUT
from controls import stream,reverse
from solver import build,extract,physical,cp_model
from pathlib import Path

def check(job,component):
    start=time.process_time()
    m,parts=build(job,True)
    p,q=parts
    if component==0:
        for x,y in zip(p.reader,q.reader,strict=True):m.add(x==y)
    else:
        for a,b in zip(p.rows,q.rows,strict=True):
            for x,y in zip(a,b,strict=True):m.add(x==y)
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=1
    s.parameters.random_seed=1481
    s.parameters.cp_model_probing_level=0
    s.parameters.cp_model_use_sat_presolve=False
    s.parameters.linearization_level=0
    s.parameters.symmetry_level=0
    s.parameters.max_presolve_iterations=2
    s.parameters.max_time_in_seconds=59.9-(time.process_time()-start)
    status=s.solve(m)
    row={'cpu':round(time.process_time()-start,5)}
    if status==cp_model.INFEASIBLE:
        return row|dict(status='UNSAT')
    if status==cp_model.UNKNOWN: return row|dict(status='UNKNOWN')
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    w=extract(parts,s)
    assert w['banks'][0][component]==w['banks'][1][component]
    return row|dict(status='SAT',verified=physical(job,w))

def main():
    subprocess.run(['clang++','-std=c++17','-O3',Path(__file__).with_name('split.cpp'),
                    '-o',WORK/'hybrid'],check=True)
    old=json.loads((OUT/'toys.json').read_text())
    labels=[k for k in old if k.endswith('T2_alternate') and old[k]['local']]
    labels+=[k.replace('alternate','true') for k in labels]
    jobs=dict(t.toy_jobs())
    seq=[jobs[l] for l in labels]
    def run(v):
        return [list(map(int,x.split())) for x in subprocess.check_output(
            [WORK/'hybrid','hybrid'],input=stream(v),text=True).splitlines()]
    result={}
    for l,j,c,r in zip(labels,seq,run(seq),run(list(map(reverse,seq))),strict=True):
        assert c[:3]==old[l]['reset_counts'] and c==[r[1],r[0]]+r[2:]
        row={}
        for i,k in enumerate(['readers','moves']):
            v=check(j,i)
            assert v['status'] in ('UNKNOWN','SAT' if c[i+3] else 'UNSAT')
            if not c[i+3]:
                v['reverse']=check(reverse(j),i)
                assert v['reverse']['status']!='SAT'
            row[k]=v|dict(signatures=c[i+3])
        result[l]=row
        print(l,c,flush=True)
    (OUT/'hybrid.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':main()
