#!/usr/bin/env python3
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import rebuild as r
import json,time,math,itertools,copy,hashlib,sys,csv
from fractions import Fraction
from pathlib import Path
P=r.P;G=r.G;OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/fixed_arm_late_shape_replication_20261029');START=1793306904

def clock(stage):
 t=time.time();z=dict(stage=stage,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(t)),elapsed=t-START,remaining=10800-(t-START));assert z['remaining']>1200
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 return z

def stage_pilot():
 clock('rehearsal start');t=time.monotonic();pack=r.read(G/'pilot_packets.jsonl');ids=json.loads((OLD/'IDENTITIES_LAW_SEAL.json').read_text())['pilot'];base=G/'rehearsal';base.mkdir(exist_ok=True);r.write_scores(pack,base/'scores.jsonl');scores=r.read(base/'scores.jsonl');receipt=r.validate(pack,scores,ids);assert not any(r.compare(scores,r.read(OLD/'generated/pilot_scores.jsonl')));summary=r.deliver(scores,base/'delivery');assert r.finalizer(r.read(base/'scores.jsonl'),json.loads((base/'delivery/SUMMARY.json').read_text()))
 # Every corrupted record and report crosses disk with its new hash before validation.
 failures=[]
 for kind in ('omission','duplicate','truncation','switched','language','counter','denominator','verdict','interval'):
  pp=copy.deepcopy(pack);ss=copy.deepcopy(scores);su=copy.deepcopy(summary)
  if kind=='omission':pp.pop();ss.pop()
  elif kind=='duplicate':pp[-1]=copy.deepcopy(pp[-2]);ss[-1]=copy.deepcopy(ss[-2])
  elif kind=='truncation':pp[0]['S'][0].pop()
  elif kind=='switched':pp[1]['pt'],pp[4]['pt']=pp[4]['pt'],pp[1]['pt'];pp[1]['source_hash']=r.jhash(pp[1]['pt']);pp[4]['source_hash']=r.jhash(pp[4]['pt'])
  elif kind=='language':pp[0]['language']='fi';ss[0]['language']='fi'
  elif kind=='counter':ss[0]['lag_counts'][0]+=1
  elif kind=='denominator':ss[0]['opportunities'][0]+=1
  elif kind=='verdict':su['directional']['FA16']['outcome']='WRONG'
  elif kind=='interval':su['paired_TB3_minus_arm']['FA16']['bootstrap']['E8']['central95'][0]+=1
  d=base/kind;d.mkdir(exist_ok=True)
  for name,x in [('packets',pp),('scores',ss)]:
   with (d/(name+'.jsonl')).open('w') as f:
    for row in x:f.write(json.dumps(row,separators=(',',':'))+'\n')
  r.dump(d/'summary.json',su);hashes={name:r.sha(d/name) for name in ('packets.jsonl','scores.jsonl','summary.json')}
  try:
   r.validate(r.read(d/'packets.jsonl'),r.read(d/'scores.jsonl'),ids,physical=False);r.finalizer(r.read(d/'scores.jsonl'),json.loads((d/'summary.json').read_text()))
  except (AssertionError,ValueError,KeyError,IndexError):failures.append(dict(kind=kind,detected=True,hashes=hashes))
  else: raise AssertionError('missed '+kind)
 # Short binary equality patterns including missing openings and clipped ends.
 words=[list(x) for n in range(7) for x in itertools.product((0,1),repeat=n)];checks=0
 for a in words:
  for b in words:
   assert r.count1([a,b])==r.count2([a,b]);checks+=1
 countchecks=0
 for c in itertools.product(range(3),repeat=4):
  for o in itertools.product(range(4),repeat=4):
   C=[0]*64;O=[0]*64
   for i,j in enumerate((0,4,8,16)): C[j]=c[i];O[j]=o[i]
   out=r.calc(C,O);assert out['S2']==sum(c);assert out['E8']==((c[0]+c[1])/sum(c) if sum(c) else None)
   if sum(c) and all(o):
    xx=(2.5,6.5,12.5,24.5); yy=[math.log((a+.5)/b) for a,b in zip(c,o)]; sw=sum(o);sx=sum(x*w for x,w in zip(xx,o));sy=sum(y*w for y,w in zip(yy,o));sxx=sum(w*x*x for w,x in zip(o,xx));sxy=sum(w*x*y for w,x,y in zip(o,xx,yy));assert math.isclose(out['slope'],(sw*sxy-sx*sy)/(sw*sxx-sx*sx),abs_tol=1e-9,rel_tol=1e-10)
    if c[1]+c[2] and c[3]:
     rr=Fraction(c[0]*(c[1]+c[2])*(o[1]+o[2]+o[3])*o[3],o[0]*(c[1]+c[2]+c[3])*c[3]*(o[1]+o[2]));assert math.isclose(out['ratio'],float(rr),abs_tol=1e-9)
   countchecks+=1
 assert r.quant([1,1,2,2])['median']==1.5 and r.quant([None,float('inf')])['infinite']==1
 assert r.sign([Fraction(0)]*128)['holm_floor']==1 and r.sign([Fraction(-1)]*128)['numerator']==2**128
 # Construct count-level rows: unequal strata, 128 complete triplets, no physical power claim.
 fixture=[]
 for i in range(128):
  for arm in r.ARMS:
   c=[0]*64;o=[10]*64;c[0]=8 if arm=='TB3' else 2;c[10]=2 if arm=='TB3' else 8
   q=dict(trial=303000000+i,id=arm,language='en' if i<80 else 'fi',source_hash='fixture',base_key_hash='fixture',**r.calc(c,o));fixture.append(q)
 def serialize(rows,path):
  with path.open('w') as f:
   for row in rows:f.write(json.dumps(row,separators=(',',':'))+'\n')
 serialize(fixture,base/'plant.jsonl');plant=r.read(base/'plant.jsonl');ps=r.deliver(plant,base/'plant_delivery');assert r.finalizer(plant,json.loads((base/'plant_delivery/SUMMARY.json').read_text()));assert all(ps['directional'][a]['outcome']=='SIGNIFICANT' for a in r.ARMS[1:])
 null=copy.deepcopy(plant)
 for row in null:row.update(r.calc([8]+[0]*9+[2]+[0]*53,[10]*64))
 serialize(null,base/'null.jsonl');null=r.read(base/'null.jsonl');ns=r.deliver(null,base/'null_delivery');assert r.finalizer(null,json.loads((base/'null_delivery/SUMMARY.json').read_text()));assert all(ns['directional'][a]['outcome']=='UNRESOLVED' and ns['directional'][a]['ties']==128 for a in r.ARMS[1:])
 # Clean regeneration includes CSV, markdown, summary, and scores.
 clean=base/'clean';clean.mkdir(exist_ok=True);r.write_scores(r.read(G/'pilot_packets.jsonl'),clean/'scores.jsonl');r.deliver(r.read(clean/'scores.jsonl'),clean/'delivery')
 for fn in ('scores.jsonl','delivery/SUMMARY.json','delivery/CASES.csv','delivery/REPORT.md'):assert (base/fn).read_bytes()==(clean/fn).read_bytes()
 elapsed=time.monotonic()-t;remaining=clock('rehearsal and pilot checkpoint')['remaining'];forecast=2*elapsed*8+1200
 out=dict(status='PASS' if forecast<remaining else 'FAIL',pilot=receipt,short_word_pairs=checks,count_opportunity_cases=countchecks,corruption_tests=failures,plant_verdicts=ps['directional'],null_verdicts=ns['directional'],clean_regeneration=True,elapsed_seconds=elapsed,conservative_forecast_seconds=forecast,remaining_seconds=remaining)
 r.dump(P/'PILOT_REHEARSAL.json',out);assert out['status']=='PASS'

def stage_main():
 clock('main start');ids=json.loads((OLD/'IDENTITIES_LAW_SEAL.json').read_text())['main'];pack=r.read(G/'main_packets.jsonl');r.write_scores(pack,G/'main_scores.jsonl');scores=r.read(G/'main_scores.jsonl');physical=r.validate(pack,scores,ids);seal=dict(input_sha256=r.sha(G/'main_packets.jsonl'),scores_sha256=r.sha(G/'main_scores.jsonl'),scores_bytes=(G/'main_scores.jsonl').stat().st_size,physical=physical,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()));r.dump(P/'CLOSED.json',seal);clock('main measurements closed')
 # Historical comparison starts only after closed measurements.
 hist=r.read(OLD/'generated/main_scores.jsonl');b,s=r.compare(scores,hist);summary=r.deliver(scores,G/'main_delivery');r.finalizer(scores,summary);bs,ss=r.compare(summary,json.loads((OLD/'SUMMARY.json').read_text()))
 with (OLD/'CASES.csv').open() as f: rows=list(csv.DictReader(f))
 errors=[]
 for a,brow in zip(scores,rows):
  for k,v in brow.items():
   v=None if v=='' else r.decode(v)
   if k in r.NAMES and v is not None and not isinstance(v,float):v=float(v)
   if k=='trial':v=int(v)
   bad,_=r.compare(a[k],v,k);errors+=bad
 assert len(rows)==len(scores)
 clean=G/'clean_main';clean.mkdir(exist_ok=True);r.write_scores(r.read(G/'main_packets.jsonl'),clean/'scores.jsonl');r.deliver(r.read(clean/'scores.jsonl'),clean/'delivery')
 identities={fn:(G/'main_scores.jsonl' if fn=='scores.jsonl' else G/'main_delivery'/fn.removeprefix('delivery/')).read_bytes()==(clean/fn).read_bytes() for fn in ('scores.jsonl','delivery/SUMMARY.json','delivery/CASES.csv','delivery/REPORT.md')}
 result=dict(score_discrepancies=b,score_schema=s,summary_discrepancies=bs,summary_schema=ss,case_discrepancies=errors,clean_identity=identities,summary=summary);r.dump(P/'COMPARISON.json',result);clock('comparison and regeneration checkpoint')
 assert not b and not bs and not errors and all(identities.values())

if __name__=='__main__':
 if sys.argv[1]=='pilot':stage_pilot()
 if sys.argv[1]=='main':stage_main()
