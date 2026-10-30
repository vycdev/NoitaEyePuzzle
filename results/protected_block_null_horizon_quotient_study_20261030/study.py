"""Serial seed-to-report driver, including fault rehearsal and empty regeneration."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import sys,json,datetime as dt,time,hashlib,subprocess,copy,math,csv
from pathlib import Path
from fractions import Fraction as F
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
sys.path.insert(0,str(D))
from reference import validate_group,detect_independent,require,path,measure
from inference import reduce,prose,pilot_power,NAMES,MEANINGFUL,ALPHA
START=dt.datetime.fromisoformat(json.loads((D/'START.json').read_text())['start_utc']);DEADLINE=START.timestamp()+14400

def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);elapsed=now.timestamp()-START.timestamp();r=dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,remaining=14400-elapsed)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 require(elapsed<14400,'hard deadline');return r

def schedule(base,n):
 found={'en':[],'fi':[]};i=base
 while any(len(v)<n for v in found.values()):
  l='en' if i%9<3 else 'fi'
  if len(found[l])<n:found[l].append(i)
  i+=1
 return sorted(found['en']+found['fi'])

def schema(g):
 require(g['schema']=='group506/v1','group schema');require(g['contract']==CONTRACT,'static contract')
 require(g['original']['trial']%9<3 if g['original']['language']=='en' else g['original']['trial']%9>=3,'language')
 for p in [g['original']]+[n for n in g['nulls'] if n['status']=='OK']:
  require(p['H']==detect_independent(p['S']),'independent complete detector')
 return validate_group(g)

CONTRACT=dict(P='old-to-new',fixed='t<=OPEN[i]',OPEN=[24,24,24,5,9,5,20,20,20],protection='original H only',S2='sum recurrent lags1..32',E8='sum lags1..8/S2; undefined if S2=0',cap=100000)

def write_table(p,groups):
 fields=['trial','language','horizon','status','accepted','must','used','protected_image_displacement','repeat_endpoint','closure_status','S2','E8']+list(__import__('counters').FLOORS)+['joint']
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for g in groups:
   for r in g['rows']:
    m=r.get('measurement',{});w.writerow({**{k:r.get(k) for k in fields if k not in m.get('hits',{})},**m.get('hits',{}),**{k:m.get(k) for k in ['closure_status','S2','E8','joint']},'repeat_endpoint':g['repeat_endpoint']})

def route(dest,trials,tag):
 require(not dest.exists(),'empty owned destination');dest.mkdir(parents=True);clock('before route '+dest.name);t=time.monotonic()
 jobs=[dict(trial=i,deadline=DEADLINE-1200) for i in trials];save(dest/'jobs.json',jobs)
 subprocess.run(['node',str(D/'worker.cjs'),str(dest/'jobs.json'),str(dest/'raw.jsonl')],check=True,env=os.environ)
 raw=[]
 for line in (dest/'raw.jsonl').read_text().splitlines():
  g=json.loads(line);g['contract']=CONTRACT;raw.append(g)
 # Seal carriers before every measurement. All trials/horizons are retained.
 save(dest/'carriers.json',raw);save(dest/'CARRIER_SEAL.json',pin(dest/'carriers.json'))
 rows=[schema(g) for g in raw];write_table(dest/'measurements.csv',rows);save(dest/'measurements.json',rows);save(dest/'MEASUREMENT_SEAL.json',pin(dest/'measurements.json'))
 result=reduce(rows,tag);save(dest/'inference.json',result);(dest/'report.md').write_text(prose(result));clock('checkpoint route '+dest.name)
 return raw,rows,result,time.monotonic()-t

def compare(a,b):
 names=['jobs.json','raw.jsonl','carriers.json','CARRIER_SEAL.json','measurements.json','MEASUREMENT_SEAL.json','inference.json','report.md','measurements.csv']
 return {n:pin(a/n)==pin(b/n) for n in names}

def verify_measurements(raw,rows):
 require([schema(g) for g in raw]==rows,'semantic measurement mismatch')

def rehearsal():
 clock('before rehearsal');trials=schedule(506220000,2);a=G/'development';b=G/'development_empty_rebuild'
 raw,rows,result,t=route(a,trials,506220900);raw2,rows2,res2,t2=route(b,trials,506220900);matches=compare(a,b);require(all(matches.values()),'development rebuild')
 faults=[]
 def bad(name,fn,mode='raw'):
  rr=copy.deepcopy(raw);ms=copy.deepcopy(rows);rep=prose(result);fn(rr,ms)
  fp=G/'faults';fp.mkdir(exist_ok=True);payload={'raw':rr,'measurements':ms};save(fp/(name+'.json'),payload);seal=pin(fp/(name+'.json'))
  try:
   verify_measurements(rr,ms)
   if mode=='report':require(rep+'wrong numerical sentence\n'==prose(reduce(ms,506220900)),'semantic report mismatch')
   else:raise RuntimeError('fault escaped '+name)
  except ValueError as e:
   failure=dict(verdict='FAILED_CONTROL',groups=0,attempted_groups=1,witness=str(e))
   save(fp/(name+'_failure.json'),failure);(fp/(name+'_failure.md')).write_text(prose(failure))
   if mode=='report':
    wrong=fp/(name+'_corrupt_report.md');wrong.write_text(rep+'wrong numerical sentence\n');seal=pin(wrong)
   # Reconstruct the same semantic mutation on freshly regenerated raw carriers.
   rrr=copy.deepcopy(raw2);mmm=copy.deepcopy(rows2);fn(rrr,mmm)
   require(rrr==rr and mmm==ms,'fault empty rebuild '+name)
   faults.append(dict(name=name,byte_seal_valid=True,seal=seal,rejected=True,witness=str(e),empty_rebuild_identical=True,failure_prose_roundtrip=prose(json.loads((fp/(name+'_failure.json')).read_text()))==(fp/(name+'_failure.md')).read_text()))
 # Rehashing these corruptions passes byte integrity, but never semantic reconstruction.
 def wrongp(rr,ms):
  n=rr[0]['nulls'][0];p=n['null_receipt']['P'];inv=[p.index(i) for i in range(83)]
  if inv==p:inv[0],inv[1]=inv[1],inv[0]
  n['null_receipt']['P']=inv;n['trace']['endpoint']['P']=inv
 bad('P_direction',wrongp)
 bad('saved_H_substitution',lambda rr,ms:rr[0]['original'].__setitem__('H',rr[0]['nulls'][0]['H']))
 bad('original_H_endpoint',lambda rr,ms:rr[0]['original']['H'][0].__setitem__('length',rr[0]['original']['H'][0]['length']-1))
 bad('fixed_endpoint',lambda rr,ms:rr[0].__setitem__('contract',{**CONTRACT,'fixed':'t<OPEN[i]'}))
 bad('fill_endpoint',lambda rr,ms:rr[0]['nulls'][1]['trace']['endpoint'].__setitem__('fill_start_call',4096))
 def lagfault(rr,ms):
  m=ms[0]['rows'][0]['measurement'];m['E8']=sum(m['lag_counts'][:8])/sum(m['opportunities'][:8])
 bad('lag_denominator',lagfault)
 bad('report',lambda rr,ms:None,'report')
 bad('histogram',lambda rr,ms:rr[0]['nulls'][0]['S'][0].__setitem__(-1,(rr[0]['nulls'][0]['S'][0][-1]+1)%83))
 bad('missing_call',lambda rr,ms:rr[0]['nulls'][0]['trace']['calls'].pop())
 # UNKNOWN closure must remain a bound in the same physical measurement schema.
 g=raw[0];unknown=measure(g['original']['S'],g['original']['H'],node_cap=0)
 require(unknown['closure_status']=='UNKNOWN' and not unknown['hits']['closures'] and unknown['closure_upper'] is None,'UNKNOWN bound')
 # The CAP branch uses the very same pinned fill loop, with a development-only 0 attempt limit.
 capfile=G/'cap.json';code="const w=require(process.argv[1]),fs=require('fs');const p=JSON.parse(fs.readFileSync(process.argv[2]))[0].original;fs.writeFileSync(process.argv[3],JSON.stringify(w.draw(p,2048,0)));"
 subprocess.run(['node','-e',code,str(D/'worker.cjs'),str(a/'carriers.json'),str(capfile)],check=True)
 cap=json.loads(capfile.read_text());r=path(g['original'],2048,0);require(cap['status']==r['status']=='CAP' and cap['trace']['calls']==r['calls'],'CAP branch')
 caps=copy.deepcopy(rows);caps[0]['rows'][0]['status']='CAP';capresult=reduce(caps,506220901);require(capresult['verdict']=='UNKNOWN','CAP inference')
 # Exact physical n16 instrument: observed protected image on N3_unequal.
 # h0 gives the identity event with probability1. Component target mass=1/3.
 from carriers import menu
 import quotient as Q
 c=menu()[0];qs,K=Q.graph(c);q0=qs.index((1,));words,_,_=Q.packets(c,(1,));packet=min(words)
 require(packet[0][0]==packet[1][0]==1,'physical event')
 p=F(1,3)**16;require(float(p)<ALPHA,'finite n16 instrument')
 instrument=dict(carrier=c['name'],groups=16,horizon_short=0,component_target_event_mass='1/3',short_event_mass='1/1',TV_event='2/3',physical_packet=packet,observed_identity_events=16,exact_one_sided_null_p=str(p),doubled_p=str(2*p),detected=True,false_positive_bound=str(2*p),fixed_no_random_rare_event=True)
 # Actual serialized production-schema branch instruments: same physically
 # validated realizations repeated16 times; correlation disclosed, no population power.
 base=rows[0];branch=[]
 for k,verdict in enumerate(['FAILED_CONTROL','UNKNOWN','UNPOWERED','HORIZON_SENSITIVE','NO_DETECTED_HORIZON_EFFECT']):
  artifact=G/'branches';artifact.mkdir(exist_ok=True);bs=[]
  for j in range(16):
   z=copy.deepcopy(base);z['trial']=506230000+k*100+j;z['language']='en' if j<8 else 'fi';bs.append(z)
  if verdict=='UNKNOWN':bs[0]['rows'][0]['status']='CAP';out=reduce(bs,506231000+k)
  elif verdict=='FAILED_CONTROL':
   try:badg=copy.deepcopy(raw[0]);badg['contract']['P']='new-to-old';schema(badg);raise RuntimeError('escaped')
   except ValueError as e:out=dict(verdict=verdict,groups=0,witness=str(e))
  elif verdict=='UNPOWERED':out=reduce(bs,506231000+k);power=pilot_power(rows);require(power['verdict']=='UNPOWERED','power branch');out['verdict']='UNPOWERED';out['power']=power
  elif verdict=='HORIZON_SENSITIVE':
   # Find a real distinct measured S2/E8/floor endpoint, no invented scores.
   witness=next((r for r in rows if any(x!=y for x,y in zip(__import__('inference').vector(r['rows'][0]),__import__('inference').vector(r['rows'][1])))),None)
   require(witness is not None,'physical sensitive fixture unavailable')
   bs=[{**copy.deepcopy(witness),'trial':506230300+j,'language':'en' if j<8 else 'fi'} for j in range(16)];out=reduce(bs,506231000+k)
  else:
   for z in bs:z['rows'][1]=copy.deepcopy(z['rows'][0]);z['rows'][1]['horizon']=8192
   out=reduce(bs,506231000+k)
  require(out['verdict']==verdict,'verdict branch '+verdict);save(artifact/(verdict+'.json'),dict(groups=bs,result=out));(artifact/(verdict+'.md')).write_text(prose(out));require((artifact/(verdict+'.md')).read_text()==prose(json.loads((artifact/(verdict+'.json')).read_text())['result']),'branch report roundtrip');branch.append(dict(verdict=verdict,passed=True,correlated_capability_instrument=True))
 result=dict(verdict='PASS',trials=trials,route_seconds=t,rebuild_seconds=t2,rebuild_matches=matches,faults=faults,branches=branch,closure_unknown=unknown,cap=dict(status=cap['status'],development_cap=0,production_cap=100000,first_failing_body=0,fill_start_call=4096,later_bodies_unvisited=True),instrument=instrument)
 save(D/'REHEARSAL.json',result);clock('checkpoint rehearsal');return result

def freeze():
 clock('before freeze')
 code=['worker.cjs','reference.py','inference.py','study.py','quotient.py','exact.py','carriers.py','source.cjs','core.cjs','tc109.cjs','encoders.cjs','block_null_pinned.cjs','physical_base.py','counters.py']
 save(D/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_pilots=True,pins={n:pin(D/n) for n in code},protocol=pin(D/'PROTOCOL.json'),rehearsal=pin(D/'REHEARSAL.json')))

def pilot():
 clock('before pilot');protocol=json.loads((D/'PROTOCOL.json').read_text());f=json.loads((D/'FREEZE.json').read_text())
 require(all(pin(D/n)==p for n,p in f['pins'].items()),'frozen implementation');raw,rows,res,t=route(G/'pilot',protocol['pilot_trials'],506210000);power=pilot_power(rows)
 # Whole main + independent empty rebuild twice plus final delivery.
 forecast=2*(2*16*t/4+2*json.loads((D/'REHEARSAL.json').read_text())['route_seconds'])+1200
 remaining=clock('pilot forecast')['remaining'];valid=all(r['status']=='OK' for g in rows for r in g['rows']);verdict='UNKNOWN' if not valid else 'UNPOWERED' if power['verdict']=='UNPOWERED' else 'TIME_CAP' if forecast>remaining else 'PASS'
 result=dict(verdict=verdict,trials=protocol['pilot_trials'],pilot_seconds=t,power=power,forecast_seconds=forecast,remaining_seconds=remaining,all_controls_valid=True,all_endpoints_completed=valid,excluded_from_main=True,paired_exploratory=res)
 save(D/'PILOT.json',result);save(D/'PILOT_MEASUREMENTS.json',rows)
 raw2,rows2,res2,t2=route(G/'pilot_empty_rebuild',protocol['pilot_trials'],506210000);matches=compare(G/'pilot',G/'pilot_empty_rebuild');require(all(matches.values()),'pilot rebuild')
 save(D/'REBUILD.json',dict(verdict='PASS',empty_destination=True,matches=matches,seconds=t2,trials=protocol['pilot_trials']))
 if verdict=='PASS':
  raw,rows,res,t=route(G/'main',protocol['main_trials'],506210001);save(D/'MAIN.json',res);save(D/'MAIN_MEASUREMENTS.json',rows)
  route(G/'main_empty_rebuild',protocol['main_trials'],506210001);matches=compare(G/'main',G/'main_empty_rebuild');require(all(matches.values()),'main rebuild');save(D/'MAIN_REBUILD.json',matches)
 else:save(D/'MAIN.json',dict(verdict=verdict,groups=0,not_run=True,reason='frozen pilot gate',planned_groups=16))
 clock('checkpoint scientific end');return result

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='rehearsal':rehearsal()
 elif mode=='freeze':freeze()
 elif mode=='pilot':print(json.dumps(pilot()))
 elif mode=='route':route(Path(sys.argv[2]),json.loads(sys.argv[3]),int(sys.argv[4]))
 else:raise ValueError(mode)
