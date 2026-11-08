"""Frozen fresh ladder and owner gate, conditional on exposed power."""
from jf1190_stage2 import *

def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct and all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out));return out

def nullgrade(o,cfg,ct):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(status='UNSAT',complete=True,readable=False,success=True)
 if o['status']!='SAT':return dict(status=o['status'],complete=False,readable=None,success=False)
 from jf1190_readability import score
 s=score(o['plaintext']);return dict(status='SAT',complete=True,readable=s['accepted_v3'],score=s,success=not s['accepted_v3'])

def main():
 clock('stage3_start');dev=read(R/'STAGE2_STATUS1190.json');names=read(R/'SELECTION1190.json')['selected'];ranking=[]
 for n in names:
  rr=[r for r in dev['development']if r['name']==n];powered=[r['rung']for r in rr if r['powered']];rank=0 if'R'in powered else 1 if'C12'in powered else 2 if'NH24'in powered else 3;ranking.append((rank,config(n)['total_paid_bits'],n,powered))
 best=min(ranking);name=best[2];Lstar='R'if'R'in best[3]else'C12'if'C12'in best[3]else'NH24'if'NH24'in best[3]else None
 freeze=dict(chosen=name,Lstar=Lstar,Lstar_exposed=Lstar,ranked=ranking,caps=300,code=[pin(p)for p in sorted((ROOT/'scripts').glob('jf1190_*'))],binary=pin(G/'jf1190_solver'),configs={n:config(n)for n in names},owner_rule='>=3of4>=1007/1027; every residual certified jointly ciphertext-equivalent by a legal full key; exact9bodyreencryption; all4matchednullscomplete/noA27v3readable. Unique plaintext requires exact recovery.',fresh_seeds=[1190200000,1190200001],fresh_null_seeds=[1190250000,1190250001],gate_seeds=[1190400000,1190400003],gate_null_seeds=[1190450000,1190450003],null_law='1186 identical: preserve first49ciphercells and per-body histogram; shuffle eachbodytail49onward. No outcome filtering. Does not preserve all copied-span isomorphs or adjacent doubles; limits null scope.',separation='Separate input/answer/output files and seals before grading; one executor, procedural not independent OS isolation.',flexibility=dev['flexibility'])
 write(R/'DECODER_FREEZE1190.json',freeze);checkpoint('stage2 exact controls, exposed ladder, flexibility and decoder freeze')
 if Lstar is None:
  write(R/'LADDER1190.json',dict(status='SKIPPED_NOTHING_POWERED',rows=[],blocker='No exposed NH24/C12/R run reached1007within frozen300s. Task explicitly permits Stage4fallback.'));write(R/'OWNER_GATE1190.json',dict(status='NOT_RUN_NO_POWERED_RUNG',Lstar=None,plant_counts=[],reason='No exposed rung powered; no recovery credit.'));clock('stage3_complete',gate='NOT_RUN_NO_POWERED_RUNG');checkpoint('stage3 no powered rung; legality fallback only');return
 pp=[plant(1190200000+i,name,f'fresh_{name}_{i}','EN'if i==0 else'FI')for i in range(2)];write(R/'FRESH_INPUT_SEAL1190.json',dict(packets=pp));rows=[]
 for rung in ('C12','R'):
  jobs=[];meta=[]
  for isn in (False,True):
   for i,p in enumerate(pp):
    a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1190250000+i)if isn else a['ciphertext'];jobs.append((spec(a,rung,ct),300,f'fresh_{name}_{rung}_{i}'+('_null'if isn else'')));meta.append((a,ct,isn))
  outs=batch(jobs,f'FRESH_SEAL_{name}_{rung}1190.json');gs=[nullgrade(o,a['config'],ct)if isn else grade(o,a)for o,(a,ct,isn)in zip(outs,meta)];passed=all(g.get('success',g.get('gate_success',False))for g in gs);rows.append(dict(name=name,rung=rung,grades=gs,passed=passed));write(R/'LADDER1190.json',dict(rows=rows))
 # If only NH24 powered in development, the requested fresh4plant/4null gate
 # itself validates NH24; shorter C12/R failures do not cancel that rung.
 Lstar=next((r for r in ('R','C12')if any(x['rung']==r and x['passed']for x in rows)),freeze['Lstar_exposed'])
 if Lstar is None:
  write(R/'OWNER_GATE1190.json',dict(status='NOT_RUN_NO_FRESH_POWERED_RUNG',Lstar=None,plant_counts=[]));clock('stage3_complete');checkpoint('stage3 fresh ladder no powered rung');return
 write(R/'GATE_FREEZE1190.json',dict(name=name,Lstar=Lstar,cap=300,plant_seeds=[1190400000,1190400003],null_seeds=[1190450000,1190450003],rule=freeze['owner_rule']));checkpoint('gate freeze before fresh reserved plants')
 pp=[plant(1190400000+i,name,f'gate_{name}_{i}','EN'if i%2==0 else'FI')for i in range(4)];write(R/'GATE_INPUT_SEAL1190.json',dict(packets=pp));jobs=[];meta=[]
 for isn in(False,True):
  for i,p in enumerate(pp):
   a=read(ROOT/p['answer']['path']);ct=null(a['ciphertext'],1190450000+i)if isn else a['ciphertext'];jobs.append((spec(a,Lstar,ct),300,f'gate_{name}_{i}'+('_null'if isn else'')));meta.append((a,ct,isn))
 outs=batch(jobs,'GATE_OUTPUT_SEAL1190.json');gs=[nullgrade(o,a['config'],ct)if isn else grade(o,a)for o,(a,ct,isn)in zip(outs,meta)];passed=sum(g.get('gate_success',False)for g in gs[:4])>=3 and all(g.get('success',False)for g in gs[4:]);write(R/'OWNER_GATE1190.json',dict(status='PASS'if passed else'FAIL',name=name,Lstar=Lstar,plant_counts=[g['correct']for g in gs[:4]],grades=gs));clock('stage3_complete',gate='PASS'if passed else'FAIL');checkpoint('stage3 sealed fresh gate results')
if __name__=='__main__':main()
