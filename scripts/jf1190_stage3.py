"""Fresh ladder/gate; all outputs sealed before parent evaluator opens answers."""
from jf1190_stage2 import *
from jf1190_harness import child

def nullgrade(o,cfg,ct):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(status='UNSAT',complete=True,readable=False,success=True)
 if o['status']!='SAT':return dict(status=o['status'],complete=False,readable=None,success=False)
 from jf1190_readability import score
 s=score(o['plaintext']);return dict(status='SAT',complete=True,readable=s['accepted_v3'],score=s,success=not s['accepted_v3'])

def fresh_batch(phase,name,rung=None):
 m=child(['scripts/jf1190_freshbuild.py',phase,name,*([rung]if rung else[])],60,'build_'+phase);assert m['reason']=='EXIT';desc=read(G/f'inputs/{phase}_descriptor.json');items=desc['items'];jobs=[];specs=[]
 for p in items:
  s=read(ROOT/p['input']['path']);specs.append(s);jobs.append((s,300,p['tag']))
 outs=batch(jobs,f'{phase.upper()}_ALL_OUTPUT_SEAL1190.json')
 # First answer reads in the evaluator occur only after the entire batch seal.
 grades=[]
 for p,s,o in zip(items,specs,outs):
  a=read(ROOT/p['answer']['path']);grades.append(nullgrade(o,s['config'],s['ct'])if p['isnull']else grade(o,a))
 write(R/f'{phase.upper()}_EVALUATION_ORDER1190.json',dict(all_outputs_sealed_before_answer_reveal=True,separate_creator_process=True,solver_inputs_only=True,not_OS_enforced=True,seal=pin(R/f'{phase.upper()}_ALL_OUTPUT_SEAL1190.json')))
 return items,grades

def main():
 clock('stage3_start');m=child(['scripts/jf1190_readability.py'],120,'readability_prepare');assert m['reason']=='EXIT';dev=read(R/'STAGE2_STATUS1190.json');names=read(R/'SELECTION1190.json')['selected'];ranking=[]
 for n in names:
  rr=[r for r in dev['development']if r['name']==n];powered=[r['rung']for r in rr if r['powered']];rank=0 if'R'in powered else 1 if'C12'in powered else 2 if'NH24'in powered else 3;ranking.append((rank,config(n)['total_paid_bits'],n,powered))
 best=min(ranking);name=best[2];Lstar='R'if'R'in best[3]else'C12'if'C12'in best[3]else'NH24'if'NH24'in best[3]else None
 freeze=dict(chosen=name,Lstar=Lstar,Lstar_exposed=Lstar,ranked=ranking,caps=300,source=pin(R/'SOURCES1190.json'),source_files=[b[k]for b in read(R/'SOURCES1190.json')['books']for k in('raw','body')],reservations=pin(R/'RESERVATIONS1190.json'),readability=pin(R/'READABILITY1190.json'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('jf1190_*'))],binary=pin(G/'jf1190_solver'),configs={n:config(n)for n in names},owner_rule='>=3of4>=1007/1027; every residual certified jointly ciphertext-equivalent by a legal full key; exact9bodyreencryption; all4matchednullscomplete/noA27v3readable. Unique plaintext requires exact recovery.',fresh_seeds=[1190200000,1190200001],fresh_null_seeds=[1190250000,1190250001],gate_seeds=[1190400000,1190400003],gate_null_seeds=[1190450000,1190450003],null_law='1186 identical: preserve first49ciphercells and per-body histogram; shuffle eachbodytail49onward. No outcome filtering. Does not preserve all copied-span isomorphs or adjacent doubles; limits null scope.',separation='Separate fixture creator exports only ct/config/crib. Parent evaluator first opens answer files after all8outputs sealed. One executor, procedural, not OS-enforced isolation.',flexibility=dev['flexibility'])
 write(R/'DECODER_FREEZE1190.json',freeze);checkpoint('stage2 exact controls, exposed ladder, flexibility and decoder freeze')
 if Lstar is None:
  write(R/'LADDER1190.json',dict(status='SKIPPED_NOTHING_POWERED',rows=[],blocker='No exposed NH24/C12/R run reached1007within frozen300s. Task explicitly permits Stage4fallback.'));write(R/'OWNER_GATE1190.json',dict(status='NOT_RUN_NO_POWERED_RUNG',Lstar=None,plant_counts=[],reason='No exposed rung powered; no recovery credit.'));clock('stage3_complete',gate='NOT_RUN_NO_POWERED_RUNG');checkpoint('stage3 no powered rung; legality fallback only');return
 items,grades=fresh_batch('fresh',name);rows=[]
 for rung in('C12','R'):
  gs=[g for p,g in zip(items,grades)if p['rung']==rung];passed=all(g.get('success',g.get('gate_success',False))for g in gs);rows.append(dict(name=name,rung=rung,grades=gs,passed=passed))
 write(R/'LADDER1190.json',dict(rows=rows));Lstar=next((r for r in('R','C12')if any(x['rung']==r and x['passed']for x in rows)),freeze['Lstar_exposed'])
 # An exposed NH24 rung is freshly tested by the4plant/4null gate itself.
 write(R/'GATE_FREEZE1190.json',dict(name=name,Lstar=Lstar,cap=300,plant_seeds=[1190400000,1190400003],null_seeds=[1190450000,1190450003],rule=freeze['owner_rule']));checkpoint('gate freeze before fresh reserved plants')
 items,gs=fresh_batch('gate',name,Lstar);pg=[g for p,g in zip(items,gs)if not p['isnull']];ng=[g for p,g in zip(items,gs)if p['isnull']];passed=sum(g.get('gate_success',False)for g in pg)>=3 and all(g.get('success',False)for g in ng);write(R/'OWNER_GATE1190.json',dict(status='PASS'if passed else'FAIL',name=name,Lstar=Lstar,plant_counts=[g['correct']for g in pg],grades=pg+ng));clock('stage3_complete',gate='PASS'if passed else'FAIL');checkpoint('stage3 sealed fresh gate results')
if __name__=='__main__':main()
