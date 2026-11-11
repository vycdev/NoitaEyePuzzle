"""Frozen wrong-reset-name tests for synthetic p83 practice messages."""
from to1300_run import *
CAP=60

def stats(tag,baseline=None):
 p=read(G/'inputs'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));row=read(R/('GRADE_'+tag+'.json'))
 layers=Path(str(G/'outputs'/(tag+'.json'))+'.progress.json.layers.jsonl');curve=[json.loads(v)for v in layers.read_text().splitlines()] if layers.exists() else []
 row['pruned']=out.get('pruned',0)
 row['death_position']=curve[-1]['position'] if out['status']=='BEAM_EXHAUSTED' and curve else None
 row['death_event']=out['events'] if out['status']=='BEAM_EXHAUSTED' else None
 row['exact_death_certified']=row['death_position'] is not None and row['pruned']==0
 row['names_changed']=sum(x!=y for x,y in zip(p['fixed_q'],ans['key']['q']))
 if baseline:
  ref=read(G/'outputs'/(baseline+'.json'));pt=out.get('plaintext',[]);rt=ref.get('plaintext',[]);sizes=[min(len(v),len(w))for v,w in zip(pt,rt)]
  row['matched_characters']=sum(sizes);row['matched_prefix_LM_gap_to_true_names']=lm_score([r[:n]for r,n in zip(pt,sizes)],p['language'])-lm_score([r[:n]for r,n in zip(rt,sizes)],p['language']) if sizes else None
  row['baseline']=baseline
 row['last_layer']=curve[-1]if curve else None
 return row

def run():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage3_before',True)
 pilot=read(R/'STAGE1_0.json');assert not any(r['success']for r in pilot['rows']),'USE_LOWEST_PASSING_RUNG'
 if not (R/'WRONG_FREEZE.json').exists():dump('WRONG_FREEZE',dict(utc=utc(),source=pin(ROOT/'scripts/to1300_beam.cpp'),driver=pin(ROOT/'scripts/to1300_run.py'),code=pin(ROOT/'scripts/to1300_wrong.py'),native=pin(G/'beam'),fraction=.5,known=511,width=2048,cap=CAP,groups='two dev plants per language; k=1,2,5,20 random transpositions, three independent draws per k; sample pairs with replacement across transpositions',seed='1300003000000 + language_index*100000 + case*10000 + k*100 + draw',pruning_rule='No-survivor result is exact only before any beam pruning. A capped or previously pruned call is UNKNOWN for inconsistency. LM gaps compare identical covered positions, not full truth against prefixes.',matched_controls='Four true-name60s calls, same native binary/LM/width and supplied511 positions; observer disabled in both timing arms. Pilot1200s also preserved separately.',synthetic_only=True))
 baselines=[];rows=[]
 for case in range(2):
  specs=[(f'base60_{lang}_{case}',f'dev_{lang}_{case}',.5,None,False)for lang in ('en','fi')]
  batch(specs,CAP);baselines.extend(stats(s[0])for s in specs);dump('WRONG_BASELINES',dict(rows=baselines))
 for case in range(2):
  for k in (1,2,5,20):
   for draw in range(3):
    specs=[];seeds=[]
    for li,lang in enumerate(('en','fi')):
     base=f'dev_{lang}_{case}';ans=read(G/'answers'/(base+'.json'));q=ans['key']['q'][:];seed=1300003000000+li*100000+case*10000+k*100+draw;rng=random.Random(seed);pairs=[]
     for j in range(k):
      x,y=rng.sample(range(83),2);q[x],q[y]=q[y],q[x];pairs.append([x,y])
     tag=f'wrong_{lang}_{case}_k{k}_d{draw}';specs.append((tag,base,.5,q,False));seeds.append(dict(seed=seed,transpositions=pairs,k=k,draw=draw,case=case))
    batch(specs,CAP)
    for spec,seed in zip(specs,seeds):rows.append(dict(stats(spec[0],f'base60_{spec[0].split("_")[1]}_{case}'),**seed))
    dump('STAGE3',dict(status='RUNNING',rows=rows,baselines=baselines));clock('stage3_checkpoint',completed=len(rows))
 dump('STAGE3',dict(status='COMPLETE',rows=rows,baselines=baselines,exact_deaths=sum(r['exact_death_certified']for r in rows),beam_deaths=sum(r['death_position']is not None for r in rows),capped=sum(r['status']=='CAPPED'for r in rows)));clock('stage3_after')
 print(json.dumps(dict(calls=len(rows),exact_deaths=sum(r['exact_death_certified']for r in rows))),flush=True)
if __name__=='__main__':run()
