"""Complete exposed easier-cohort development if no hard truth was recovered."""
from fl1024_common import *
from fl1024_pilot import fixed_input,seal_grade
from fl1024_controls import verify

def main():
 clock('stage2_easier_continuation_start');p=read(R/'PRICE1024.json');best=p['selected'];assert best and not (R/'EASIER1024.json').exists()
 js=read(ROOT/'results/finnish_relation_1022_20261104/generated/PILOT_JOBS1022.json')['positives'];rows=[]
 for i,j in enumerate(js):
  ans=read(OG/'answers'/f'GATE_A30_{i}.json');job=dict(id=f'PG{ans["book"]}',A=30,answer=OG/'answers'/f'GATE_A30_{i}.json');name=f'P_{best}_EASY{i}'
  clock('stage2_easier_before_call',book=job['id'],variant=best);check(615);assert elapsed()+615<7200
  ip=fixed_input(j,name);s,hs=execute(name,ip,variant=best,A=30,cap=600);verify(hs,ip,30);rows.append(seal_grade(job,name,s,hs));write(R/'EASIER1024.json',dict(rows=rows,development_only=True));clock('stage2_easier_checkpoint',**rows[-1])
 p['easier']=rows;hard=[r for r in p['hard']if r['variant']==best];cs=[c for c in[300,600]if any(r['truth']and r['first_truth_seconds']<=c for r in hard)and all(rows[i]['truth']and rows[i]['first_truth_seconds']<=c for i in[0,1,3])]
 p.update(C=min(cs)if cs else None,proceed=bool(cs));write(R/'PRICE1024.json',p);clock('stage2_complete',selected=best,C=p['C'],proceed=p['proceed'])
if __name__=='__main__':main()
