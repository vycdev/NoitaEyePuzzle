import json,hashlib,time
import main583 as m
from counter583 import count
m.clock('eye begin after frozen synthetic summary');p='/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json';raw=open(p,'rb').read();assert len(raw)==8165 and hashlib.sha256(raw).hexdigest()=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';b=json.loads(raw);eye={str(l):m.slim(count(b,l,m.cuts,m.protect)) for l in (16,24,32)};summ=json.loads((m.P/'SUMMARY.json').read_text());placements={}
for src in ('factory','U3'):
 for fam in ('K0','TC6'):
  k=src+'/'+fam+'/carrier';r=eye['24'];placement={}
  for metric,value in [('conditioned',r['conditioned_positions']/r['denominator']),('raw',r['raw_positions']/r['denominator']),('rate',r['match_rate'])]:
   band=summ[k]['24'][metric]['band'];placement[metric]='MISSING' if value is None or band is None else 'BELOW' if value<band[0] else 'ABOVE' if value>band[-1] else 'WITHIN'
  placements[k]=placement
m.save(m.P/'EYE.json',{'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'lengths':eye,'placements':placements});m.clock('eye checkpoint');print('Eye measured; validation begins',flush=True)
js=json.loads((m.G/'main_jobs.json').read_text());chosen=[]
for lang in ('en','fi'):
 chosen.extend([j for j in js if j['language']==lang][:4])
(m.G/'replay').mkdir();orig=[json.loads(z) for z in (m.G/'main_packets.jsonl').read_text().splitlines()];orig={x['trial']:x for x in orig};rp=m.generate(chosen,'replay/replay');assert all(x==orig[x['trial']] for x in rp)
old=json.loads((m.G/'rows.json').read_text());oldmap={x['trial']:[] for x in rp}
for x in old:
 if x['trial'] in oldmap:oldmap[x['trial']].append(x)
for i,x in enumerate(rp):
 t=time.monotonic();fast=m.score(x);slow=m.score(x,slow=True);assert fast==slow==oldmap[x['trial']];print('slow replay',i+1,x['trial'],round(time.monotonic()-t,1),flush=True)
assert m.summary(old)==summ
z=count([[0,1,2,3],[4,5,6,7]],4);assert z['eligible_pairs']==0 and z['match_rate'] is None
m.save(m.P/'REPLAY.json',{'status':'PASS','blocks':len(rp),'languages':[x['language'] for x in rp],'trials':[x['trial'] for x in rp],'fresh_directory':True,'canonical_packets_and_scores':True,'slow_oracle':True,'physical_engine':'all replay packets','tables_rebuilt_equal':True,'empty_eligibility_missing':True});m.clock('validation checkpoint')
