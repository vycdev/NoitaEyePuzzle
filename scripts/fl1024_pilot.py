"""Exposed positive development; all outputs sealed before truth comparison."""
from fl1024_common import *
from fl1024_controls import parse,verify,copy_input
FR=ROOT/'results/finnish_relation_1022_20261104'

def fixed_input(j,name,cap=600,domains=None):
 A=30;z=[83,A,9,A,cap,10000,0,0,-1,28]
 for d in(domains or[list(range(A)),list(range(A)),[0],[0]]):z+=[len(d)]+d
 z+=[-1]*83
 for ct,k in zip(j['ct'],j['known']):z+=[len(ct),len(k)]+ct+k
 ip=G/'inputs'/f'{name}.in';assert not ip.exists();ip.write_text(' '.join(map(str,z))+'\n');return ip

def hard_jobs():
 ans=read(FR/'generated/answers/GATE_A30_0.json');jobs=read(FR/'generated/GATE_JOBS1022.json');j=next(j for j in jobs if j['tag']=='p0'and j['index']==ans['hidden_index'])
 return [dict(id='PG52999',A=30,job=j,answer=FR/'generated/answers/GATE_A30_0.json'),dict(id='PG78723',A=27,input=OG/'inputs/PROFILE78723.in',answer=OLDROOT/'results/tolerant_forms_1016_20261104/generated/answers/REL_POWER_A27_p1.json')]

def answer_for(job):
 p=job['answer']
 if p.exists():return read(p)
 # Explicit exact fallback: the earlier power evaluator stores one answer per
 # alphabet/plant. No directory crawl or historical Eye answer is consulted.
 raise FileNotFoundError(p)

def seal_grade(job,name,s,hs):
 write(G/f'SEAL_{name}.json',dict(name=name,output_sha256=s['output_sha256'],sealed_before_answer_comparison=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 ans=answer_for(job);truths=[h for h in hs if h['text']==ans['text']];first=min((h['seconds_at_emit']for h in truths),default=None)
 return dict(book=job['id'],A=job['A'],variant=s['variant'],truth=bool(truths),first_truth_seconds=first,nodes_to_truth=min((h['nodes_at_emit']for h in truths),default=None),nodes=s['nodes'],seconds=s['seconds'],wall_seconds=s['wall_seconds'],keys=len(hs),cap=s['status']=='UNKNOWN',exhaustive=s['exhaustive'],status=s['status'],name=name,output_sha256=s['output_sha256'],active_discrepancy=s.get('active_discrepancy'),completed_discrepancy=s.get('completed_discrepancy'),evaluations=s.get('evaluations',0))

def main():
 clock('stage2_before');cs=read(R/'CONTROLS1024.json')['surviving'];hard=hard_jobs();rows=[]
 # Known discrepancy in task wording is resolved explicitly: PG78723 is the
 # historical English/A27 truth, not one of the four1017Finnish gate truths.
 write(R/'PILOT_FREEZE1024.json',dict(variants=cs,hard=[dict(id=j['id'],A=j['A'],answer=str(j['answer']))for j in hard],positive_cap=600,hard_keyword_domain='all original729/900 keyword pairs; PG78723(25,7)is not supplied',ranking='most hard truths by600, then earliest minimum recovered hard truth time, then L/S/LS',qualification='at least1hard truth and all4exposed1017Finnish truths; C is smallest of300,600 covering1hard and all4easier time-to-truth observations; stricter than requested3easier because PG78723is not Finnish',no_gate_credit=True,seed=1024100000,model_files=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')['models']))
 for v in cs:
  for j in hard:
   clock('stage2_hard_before_call',variant=v,book=j['id']);check(615);assert elapsed()+615<7200
   name=f'P_{v}_{j["id"]}';ip=fixed_input(j['job'],name)if'job'in j else copy_input(j['input'],name,600)
   s,hs=execute(name,ip,variant=v,A=j['A'],cap=600);verify(hs,ip,j['A']);r=seal_grade(j,name,s,hs);rows.append(r);write(R/'PILOT1024.json',dict(rows=rows,development_only=True));clock('stage2_hard_checkpoint',**r)
 scores=[]
 for v in cs:
  rr=[r for r in rows if r['variant']==v];good=[r for r in rr if r['truth']]
  scores.append((v,len(good),min((r['first_truth_seconds']for r in good),default=1e99)))
 best=min(scores,key=lambda x:(-x[1],x[2],['L','S','LS'].index(x[0])))[0]if scores else None
 easier=[]
 if best and any(r['truth']for r in rows if r['variant']==best):
  js=read(FR/'generated/PILOT_JOBS1022.json')['positives']
  for i,j in enumerate(js):
   a=read(OG/'answers'/f'GATE_A30_{i}.json');job=dict(id=f'PG{a["book"]}',A=30,answer=OG/'answers'/f'GATE_A30_{i}.json');name=f'P_{best}_EASY{i}'
   clock('stage2_easier_before_call',book=job['id'],variant=best);check(615);assert elapsed()+615<7200
   ip=fixed_input(j,name);s,hs=execute(name,ip,variant=best,A=30,cap=600);verify(hs,ip,30);easier.append(seal_grade(job,name,s,hs));write(R/'EASIER1024.json',dict(rows=easier,development_only=True));clock('stage2_easier_checkpoint',**easier[-1])
 hardbest=[r for r in rows if r['variant']==best];valid=[c for c in [300,600]if any(r['truth']and r['first_truth_seconds']<=c for r in hardbest)and len(easier)==4 and all(r['truth']and r['first_truth_seconds']<=c for r in easier)]
 C=min(valid)if valid else None;write(R/'PRICE1024.json',dict(selected=best,C=C,proceed=C is not None,hard_scores=scores,easier=easier,hard=rows,gate_credit=False,selection_sha256=sha(R/'PILOT_FREEZE1024.json')))
 if C:
  write(R/'PRUNE1024.json',dict(variant=best,C=C,seed=1024100000,build_sha256=sha(R/'BUILD1024.json'),engine_sha256=sha(G/f'engine_{best}'),models_sha256=sha(ROOT/'results/language_naming_1013_20261104/MODELS1013.json'),order=read(R/'BUILD1024.json')['language_source'],controls_sha256=sha(R/'CONTROLS1024.json'),price_sha256=sha(R/'PRICE1024.json'),frozen_before_fresh_plants=True))
 clock('stage2_done',selected=best,C=C,proceed=C is not None)
if __name__=='__main__':main()
