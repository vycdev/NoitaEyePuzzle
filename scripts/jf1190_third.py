"""Second ordered leftover: third-ranked design, synthetic controls/development/flex."""
from jf1190_stage2 import *

def main():
 clock('third_ranked_start');name=read(R/'SELECTION1190.json')['third'];cfg=config(name);pp=[plant(1190100000+i,name,f'third_{name}_{i}','EN'if i==0 else'FI')for i in range(2)];aa=[read(ROOT/p['answer']['path'])for p in pp]
 a=aa[0];o=call(dict(config=cfg,ct=a['ciphertext'],supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']),60,f'third_control_{name}');g=grade(o,a);assert g['exact'];zero=a['key']|dict(tau=[0]*cfg['table_entries']);ct=encode(cfg,zero,a['sigma'],a['plaintext']);r=call(dict(config=cfg,ct=ct,crib=a['plaintext'],supplied=a['key'],tau=a['key']['tau'],sigma=a['sigma']),60,f'third_reject_{name}');m=call(dict(config=cfg,ct=ct,crib=a['plaintext'],supplied=zero,tau=zero['tau'],sigma=a['sigma']),60,f'third_mutant_{name}');assert r['status']=='UNSAT'and m['status']=='SAT';check(m,cfg,ct)
 rows=[]
 for rung in('NH24','R'):
  outs=batch([(spec(a,rung),300,f'third_{name}_{rung}_{i}')for i,a in enumerate(aa)],f'THIRD_SEAL_{rung}1190.json');rows.append(dict(rung=rung,grades=[grade(o,a)for o,a in zip(outs,aa)]));write(R/'THIRD1190.json',dict(name=name,controls=g,memory_mutant=True,rows=rows))
 jobs=[]
 for i in range(8):
  rng=random.Random(1190635000+i);ct=[[rng.randrange(83)for _ in range(n)]for n in L];jobs.append((dict(config=cfg,ct=ct,first_death=True),60,f'third_flex_{name}_{i}'))
 outs=batch(jobs,'THIRD_FLEX_SEAL1190.json');br=[]
 for j,o in zip(jobs,outs):
  check(o,cfg,j[0]['ct']);br.append([1028 if o['status']=='SAT'else o.get('solved_horizon',0)+1,o.get('first_death_cell',1028)])
 lo=statistics.median(r[0]for r in br);hi=statistics.median(r[1]for r in br);write(R/'THIRD1190.json',dict(name=name,controls=g,memory_mutant=True,rows=rows,flexibility=dict(intervals=br,median_interval=[lo,hi],status='FLEXIBLE'if lo>=255 else'RIGID'if hi<255 else'UNRESOLVED_CAPPED'),scope='Ordered synthetic-only diagnostic, no recovery gate or additional Eye fit.'))
 clock('third_ranked_complete');checkpoint('ordered leftover third-ranked RESET2 synthetic diagnostic')
if __name__=='__main__':main()
