#!/usr/bin/env python3
import argparse,bisect,collections,datetime,hashlib,json,math,statistics,time
from pathlib import Path
from scipy.stats import beta
from redteam import fit,fit_sorted,score,shift,write
from census_rehearsal import census,read_verify,gate
P=Path(__file__).resolve().parent; B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
def load():
 I=json.loads((B/'INPUTS.json').read_text());sp=json.loads((B/'SPLITS.json').read_text());ids=json.loads((P/'PILOT_IDENTITIES.json').read_text());wanted=set(sp['train']+sp['calibration']+sum(ids.values(),[])); rows={}
 for line in open(I['cache']['path']):
  x=json.loads(line);uid=x.get('uid') or f"{x.get('cohort')}|{x.get('trial')}"
  if uid in wanted:
   assert uid not in rows;rows[uid]=x
 assert set(rows)==wanted
 raw=lambda u:[rows[u][k] for k in ('b','S2','C6','E8')]
 train=[raw(u) for u in sp['train']];cal=[raw(u) for u in sp['calibration']]
 arms={name:[(u,rows[u]['language'],raw(u)) for u in ids[key]] for name,key in [('tb3','TB3'),('shift','TB3'),('q4','Q4'),('o3','O3')]}
 return sp,train,cal,arms

def summarize(o,model):
 cs=o['calibration'];n=len(cs); endpoint=[t[-1][0] if sign==1 else t[0][0] for t,sign in zip(model[1],(1,-1,1,-1))]; ceiling=score(model,endpoint); num=1+sum(v>=ceiling for v in cs)
 result={'arithmetic_floor':1/(n+1),'endpoint_floor':num/(n+1),'endpoint_numerator':num,'endpoint_score':ceiling,'endpoint_raw':endpoint,'endpoint_scope':'arbitrary coordinate combination, not proof of physical joint attainability','arms':{}}
 for arm,rs in o['arms'].items():
  out={};
  for label in ('pooled','en','fi'):
   q=[r for r in rs if label=='pooled' or r['language']==label];k=sum(r['detected'] for r in q);nn=len(q)
   lo=0 if k==0 else float(beta.ppf(.025,k,nn-k+1));hi=1 if k==nn else float(beta.ppf(.975,k+1,nn-k))
   out[label]={'n':nn,'detected':k,'missing':sum(r['score'] is None for r in q),'exact_binomial_95':[lo,hi]}
  result['arms'][arm]=out
 counts={k:v['pooled']['detected'] for k,v in result['arms'].items()};result['gates']={'arithmetic_floor':result['arithmetic_floor']<.01,'endpoint_floor':result['endpoint_floor']<.01,'tb3':counts['tb3']==0,'shift':counts['shift']>=52,'q4':counts['q4']>=52};result['status']='PASS' if all(result['gates'].values()) else 'CAPABILITY_STOP'
 return result

def run(outdir,pilot=False):
 outdir.mkdir(parents=True,exist_ok=True);sp,train,cal,arms=load();m=fit(train);assert m==fit_sorted(train) and len(train)==len(cal)==256
 if pilot:arms={k:v[:2] for k,v in arms.items()}
 t=time.monotonic();o=census(train,cal,arms)
 # Metadata needed for every calibration and pilot rank; no tolerance tie merging.
 cs=o['calibration']
 for arm,rs in o['arms'].items():
  for r in rs:
   r['ties']=sum(x==r['score'] for x in cs) if r['score'] is not None else None;r['threshold_distance']=r['num']/(len(cs)+1)-.01 if r['num'] is not None else None
 # standard reader expects canonical census fields
 bare={'calibration':cs,'arms':{a:[{k:v for k,v in r.items() if k not in ('ties','threshold_distance')} for r in rs] for a,rs in o['arms'].items()}}
 path=outdir/'reader_input.json';write(path,bare);st,stats=read_verify(path,train,cal,arms)
 o['training']={'ids':sp['train'],'tables':m[1],'sample_sd':[statistics.stdev(r[i] for r in train) for i in range(4)]};o['calibration_ids']=sp['calibration'];o['summary']=summarize(o,m) if not pilot else None
 write(outdir/'census.json',o);write(outdir/'validation.json',{'second_reader_status':st,'stats':stats,'second_reader_gate':gate(st,stats),'elapsed_seconds':time.monotonic()-t});assert st=='COMPLETE'
 if not pilot:assert gate(st,stats)==o['summary']['status']
 return o

def compare_mock(reference,actual):
 if not isinstance(reference,dict) or not isinstance(actual,dict):return 'UNVERIFIABLE'
 return 'MATCH' if reference==actual else 'DISAGREEMENT'
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['pilot','census']);a.add_argument('outdir');args=a.parse_args();o=run(Path(args.outdir),args.mode=='pilot');print('Writer and independent reader complete',o.get('summary'))
