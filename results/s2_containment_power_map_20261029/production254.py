import os,json,time,collections,math,sys
from pathlib import Path
from stage254 import O,G,B,dump,pin,clock,rows,recount
from engine254 import make_tables,simulations,GRID,law,probs,distribution,rank
from run254 import jobs,produce,finalizer,prediction,physical
import numpy as np

def allocation(data,n):
 co=collections.Counter(r['book'] for r in data);total=sum(co.values());raw={k:n*v/total for k,v in co.items()};a={k:math.floor(v) for k,v in raw.items()}
 for k in sorted(co,key=lambda x:(-(raw[x]-a[x]),x))[:n-sum(a.values())]:a[k]+=1
 return a

def book_sensitivity(groups):
 out=[]
 for n in GRID:
  parts=[];alloc={}
  for l in ('en','fi'):
   data=groups[('234','TB3',l)];alloc[l]=allocation(data,n//2)
   for b,m in alloc[l].items():
    p=probs([r['S2'] for r in data if r['book']==b]);parts.append((m,p[0],p[1]))
  out.append(dict(n=n,allocation=alloc,probabilities=law(parts)))
 dump(O/'BOOK_SENSITIVITY.json',out)

def seal_map():
 clock('freeze map before');assert json.loads((O/'CONTROLS.json').read_text())['status']=='PASS';assert json.loads((O/'REHEARSAL.json').read_text())['status']=='PASS'
 files=[O/x for x in ['stage254.py','engine254.py','run254.py','production254.py','worker_254.cjs','CONTROLS.json','REHEARSAL.json','INPUT_AUTH.json']]
 protocol=dict(namespace=254000000,grid=GRID,measure='S2 counts equalities d+k k=1..32 for each positive shared prefix with genuine mismatch and actual clipping',ranks='ceil(.025n),ceil(.975n), one-based inclusive',probability='exact convolution of independent binomial marginals: disjoint tails P(L>=kU), P(L+E<kL)',uncertainty='per proxy 95% simultaneous Bonferroni Clopper-Pearson bounds on p<66 and p<=66 in each language; monotone marginal tail bounds combined by union bound',balanced='n/2 per language',book_sensitivity='largest-remainder allocation separately in each language according to 234 observed nine-book frequencies',pilot='eight separate identities; fixed laws below and on both sides; not power for natural families',fresh='64 independent TB3 only, 32 each language; source and key purpose seeds distinct; no score rejection',nulls='fixed measurement laws and historical assignment controls; no fresh T0 or fresh context',streams='namespace 254000000; trial=254200000 balanced, source=254500000 plus indexed multiples of nine and trial residue, key=254800000 plus index; pilot separate 254100000,254400000,254700000',validation='all roundtrip/re-encrypt/recount, plans, key actions, openings, eight replay, full clean regeneration',controls='stop on scientific discrepancy; no replacing misses',references='conditional plug-in probabilities, not Eye probabilities')
 dump(O/'PROTOCOL.json',protocol);files.append(O/'PROTOCOL.json');dump(O/'MAP_SEAL.json',dict(files=[pin(p) for p in files],status='SEALED'));clock('freeze map checkpoint')
def verify_seal(p):
 for x in json.loads(Path(p).read_text())['files']:assert pin(x['path'])==x

def map_stage():
 clock('full map before');verify_seal(O/'MAP_SEAL.json');t=time.monotonic();tables,bounds,groups=make_tables();simulations(tables,groups);book_sensitivity(groups);dump(O/'MAP_STATUS.json',dict(status='PASS',rows=len(tables),categories=len(bounds),seconds=time.monotonic()-t));clock('full map checkpoint')

def pred_stage():
 clock('fresh pre-draw freeze before');verify_seal(O/'MAP_SEAL.json');
 # Reconstruct groups without altering exported map.
 a=json.loads((G/'recount_rows.json').read_text());groups=collections.defaultdict(list)
 for r in a:groups[(r['study'],r['id']+('-assignment' if r['control'] else ''),r['language'])].append(r)
 j=jobs('main',254200000,64);assert len(j)==64 and len({x['trial'] for x in j})==64 and len({x['source_trial'] for x in j})==64 and len({x['key_trial'] for x in j})==64
 dump(G/'sealed_main_jobs.json',j);p=prediction(groups);dump(O/'PREDICTIONS.json',p)
 files=[G/'sealed_main_jobs.json',O/'PREDICTIONS.json',O/'MAP.json',O/'CATEGORY_BOUNDS.json',O/'BOOK_SENSITIVITY.json',O/'MAP_SEAL.json']
 dump(O/'PREDICTION_SEAL.json',dict(status='SEALED',files=[pin(x) for x in files]));clock('fresh pre-draw freeze checkpoint')

def summarize(rr):
 out={}
 for name in ['pooled','en','fi']:
  a=sorted(x['S2'] for x in rr if name=='pooled' or x['language']==name);lo,hi=rank(len(a));out[name]=dict(n=len(a),categories=[sum(x<66 for x in a),sum(x==66 for x in a),sum(x>66 for x in a)],ranks=[lo,hi],endpoints=[a[lo-1],a[hi-1]],contains=a[lo-1]<=66<=a[hi-1])
 return out

def fresh_stage():
 clock('fresh main before');verify_seal(O/'PREDICTION_SEAL.json');j=json.loads((G/'sealed_main_jobs.json').read_text());start=time.monotonic();q=produce(j,'main',time.time()+2400)
 assert finalizer(j,q,G/'main_final.json')=='PASS';outfiles=[G/'main_jobs.json',G/'main_packets.jsonl',G/'main_final.json'];dump(O/'OUTPUT_SEAL.json',dict(status='SEAAL' .replace('AAL','ALED'),files=[pin(x) for x in outfiles]));clock('fresh outputs sealed checkpoint')
 clock('fresh validation before');verify_seal(O/'OUTPUT_SEAL.json');sel=produce(j[:8],'replay',time.time()+600);assert sel==q[:8]
 clean=produce(j,'clean',time.time()+2400);assert clean==q;assert finalizer(j,clean,G/'clean_final.json')=='PASS'
 main=json.loads((G/'main_final.json').read_text())['rows'];regen=[dict(trial=x['trial'],language=x['language'],book=x['book']['id'],S2=recount(x['S'])[0],opportunities=recount(x['S'])[1]) for x in q];assert main==regen
 observed=summarize(regen);pred=json.loads((O/'PREDICTIONS.json').read_text());comparisons={name:dict(in_intervals=[lo<=v<=hi for v,(lo,hi) in zip(observed[name]['categories'],pred[name]['category_intervals'])],containment=observed[name]['contains']) for name in observed}
 verify_seal(O/'PREDICTION_SEAL.json');verify_seal(O/'OUTPUT_SEAL.json');dump(O/'FRESH_RESULT.json',dict(status='PASS',observed=observed,comparisons=comparisons,packets=64,characters=64*1027,seed_replays=8,clean_regeneration=64,accepted_plans=64,rejected_plans=sum(x['rejections']['opening_tree'] for x in q),elapsed_seconds=time.monotonic()-start));clock('fresh validation checkpoint')
if __name__=='__main__':
 {'freeze':seal_map,'map':map_stage,'predict':pred_stage,'fresh':fresh_stage}[sys.argv[1]]()
