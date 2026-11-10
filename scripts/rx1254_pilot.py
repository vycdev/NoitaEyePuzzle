"""Frozen all-observation signal pilot on the pinned1249 bilingual fixtures."""
from rx1254_run import *
import numpy as np

def freeze():
 clock('stage2_freeze')
 pins=[pin(ROOT/p) for p in ['scripts/rx1254_soft.py','scripts/rx1254_hybrid.py','scripts/rx1254_puzzle.py','scripts/rx1254_run.py','scripts/rx1254_pilot.py']]
 dump('FREEZE_STAGE2_1254',dict(utc=utc(),solver=pins,caps=dict(call=300,relaxation=120,SAT='remaining inclusive budget,2.5% output reserve'),soft=dict(restarts=3,iterations=240,seed=1254,evidence_epsilon=.0001,prior='four moved rows/83, structural reader exclusions',damping=.55,temperature='1.35 down to.7',max_assumptions=384,confidence_threshold=.55,core_rule='Release lowest confidence row from UNSAT core; row exclusion only in soft estimator because a core forbids the conjunction, not each row independently.'),fixtures=['results/tcwall_1249_20261110/INPUTS_old_k8_pilot.json','results/tcwall_1249_20261110/INPUTS_old_k16_pilot.json'],control='Seed1254000004000+k*10+i; shuffle full text within each body, keep ciphertext/q/supplied moves, same letter histograms/lengths. Remove copied-text constraints; all observations retained. Score both outputs on identical original planted-path row masks.',success='Requested aggregate k16 top1 plant >=3*control; otherwise stop hybrid ladder and run frozen1249NEXT ablation. Also report moved-only accuracy and identity baseline.',ablation='If stop: fresh two paired EN/FI k16 plants; frozen1245 base, separately supply space(26) versus next frozen order letter(11,l),300s/call. Same plants, no soft guidance; seal all four then grade. Keep exactly16 unknown moves: first17 of frozen order minus space(26) versus minus the17th move(11,l). The latter is the original first16 baseline.',ladder='If pilot passes: fresh2plants each k16,20,26 at600s; bisect frontier; fresh4plants+2matched-null sealed cohorts at highest passing k and next level;>=3/4 exact supplied text and no legal null key. T only if full26 passes.',synthetic_only=True,no_gate=True))
 checkpoint('Freeze global relaxation and Stage2 signal test before calls')

def queried(p,a):
 n=p.get('n',83);rs=model.banks(n,p.get('a',27));unknown=set(range(p.get('a',27)))-{int(k) for k in p['fixed_actions']};out={j:set() for j in unknown}
 for rr in p['crib']:
  for t,x in enumerate(rr):
   site=rs[x]
   for u in range(t-1,-1,-1):
    j=rr[u]
    if j in unknown:out[j].add(site)
    site=(a['T'][j][site]+1)%n
 return out

def accuracy(probs,a,queries):
 counts=dict(rows=0,top1=0,top5=0,moved_rows=0,moved_top1=0,moved_top5=0,identity_rows=0);per=[]
 for j,qs in sorted(queries.items()):
  d=dict(letter=j,rows=0,top1=0,top5=0,moved_rows=0,moved_top1=0,moved_top5=0,identity_rows=0)
  for r in sorted(qs):
   rank=np.argsort(-probs[j,r],kind='stable');v=a['T'][j][r];one=int(rank[0]==v);five=int(v in rank[:5]);d['rows']+=1;d['top1']+=one;d['top5']+=five
   if v!=r:d['moved_rows']+=1;d['moved_top1']+=one;d['moved_top5']+=five
   else:d['identity_rows']+=1
  for k,v in d.items():
   if k!='letter':counts[k]+=v
  per.append(d)
 for k,den in [('top1','rows'),('top5','rows'),('moved_top1','moved_rows'),('moved_top5','moved_rows')]:counts[k+'_accuracy']=counts[k]/max(1,counts[den])
 counts['identity_baseline']=counts['identity_rows']/max(1,counts['rows']);return dict(counts=counts,per_letter=per)

def main():
 clock('stage2_begin');fr=read(R/'FREEZE_STAGE2_1254.json')
 for x in fr['solver']:assert pin(ROOT/x['path'])==x
 cases=[];rows=[]
 for k in (8,16):
  cp=read(ROOT/f'results/tcwall_1249_20261110/INPUTS_old_k{k}_pilot.json')
  for i,c in enumerate(cp['cases']):
   p=read(ROOT/c['input']['path']);assert pin(ROOT/c['input']['path'])==c['input'];p=dict(p,soft_seed=1254,soft_iterations=240);tag=f'signal_k{k}_{i}'
   out,r=launch(tag,p);rows.append(dict(r,k=k,control=False,fixture=c['input']));cases.append(dict(type='plant',answer=c['answer']))
   rng=random.Random(1254000004000+k*10+i);text=[rr[:] for rr in p['crib']]
   for rr in text:rng.shuffle(rr)
   control=dict(p,crib=text,copies=[]);assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(text,p['crib']));out,r=launch(tag+'_shuffle',control);rows.append(dict(r,k=k,control=True,fixture=c['input']));cases.append(dict(type='control',answer=c['answer']))
 seal('SIGNAL1254',rows)
 # Answers are first read after all plant/control proposals have been sealed.
 scores=[]
 for c,r in zip(cases,rows):
  a=read(ROOT/c['answer']['path']);assert pin(ROOT/c['answer']['path'])==c['answer'];p=read(ROOT/r['fixture']['path']);queries=queried(p,a);prob=np.load(str(ROOT/r['output']['path'])+'.marginals.npy');score=accuracy(prob,a,queries);out=read(ROOT/r['output']['path']);scores.append(dict(tag=r['tag'],k=r['k'],control=r['control'],status=out['status'],seconds=out['seconds'],accuracy=score,decimation=out.get('decimation'),timing=out.get('timing'),soft=out.get('soft')))
 aggregate=[]
 for k in (8,16):
  d=dict(k=k)
  for label,control in [('plant',False),('control',True)]:
   ss=[x['accuracy']['counts'] for x in scores if x['k']==k and x['control']==control];tot={v:sum(s[v] for s in ss) for v in ('rows','top1','top5','moved_rows','moved_top1','moved_top5','identity_rows')}
   for v,den in [('top1','rows'),('top5','rows'),('moved_top1','moved_rows'),('moved_top5','moved_rows')]:tot[v+'_accuracy']=tot[v]/max(1,tot[den])
   tot['identity_baseline']=tot['identity_rows']/max(1,tot['rows']);d[label]=tot
  d['top1_ratio']=d['plant']['top1_accuracy']/max(1e-20,d['control']['top1_accuracy']);aggregate.append(d)
 stop=aggregate[-1]['top1_ratio']<3;dump('SIGNAL1254',dict(utc=utc(),rows=scores,aggregate=aggregate,stop_rule_fires=stop,interpretation='The requested3x rule is an operational stop, not proof that the surrogate carries zero information. Raw accuracy includes dominant identity rows; moved-row accuracy is diagnostic. All soft proposals use every1027observations per completed pass.'))
 # Plant outputs alone are eligible for the old supplied-text key grader.
 prows=[r for r in rows if not r['control']];pcases=[c for c in cases if c['type']=='plant'];seal('SIGNAL_PLANTS1254',prows);grade('SIGNAL_PLANTS1254',pcases,prows)
 clock('stage2_complete');checkpoint('Stage2 global-marginal pilot and stop decision');print(json.dumps(aggregate),flush=True);print('STOP',stop,flush=True)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
 else:main()
