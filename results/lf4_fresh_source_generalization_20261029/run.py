import os,sys,json,subprocess,time,hashlib,math,datetime,collections,shutil
from pathlib import Path
from fractions import Fraction
from scipy.stats import binom, beta
from instrument import gather,scatter
from counts import check
import pipeline
O=Path(__file__).resolve().parent;R=O.parents[1];G=O/'generated';START=datetime.datetime.fromisoformat('2026-10-29T22:22:48+00:00');FAMS=['contiguous','unigram','markov']; ARMS=['LF4','K0']; LENGTHS=[98,102,117,101,136,123,118,119,113]; PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def clock(stage,reserve=1200):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds();print(stage,now.isoformat(),'charged',round(used,2),flush=True)
 with (G/'clock.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'charged':used})+'\n')
 if used+reserve>=10800:raise RuntimeError('deadline reserve')
def ids(fam,start,n):
 k=FAMS.index(fam);return [(start+k*1000+2*i+j,['en','fi'][j],([0,1,2] if j==0 else [3,4,5,6,7,8])[i%(3 if j==0 else 6)]) for i in range(n//2) for j in range(2)]
def sha(p):
 b=Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def packet(fam,trial,lang,book):
 env={**os.environ,'NOITA_DATA_ROOT':str(R),'UV_THREADPOOL_SIZE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','TMPDIR':str(G),'XDG_CACHE_HOME':str(G),'PYTHONDONTWRITEBYTECODE':'1'}
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),fam,str(trial),str(book)],env=env,capture_output=True,check=True,timeout=120);x=json.loads(p.stdout);assert x['language']==lang and x['family']==fam
 k=x['key8'];out={'trial':trial,'language':lang,'family':fam,'book':x['book'],'arms':{}}
 for arm in ARMS:
  S=[]
  for pt in x['pt']:
   c,g=gather(k,pt,arm);q,h=scatter(k,pt,arm);assert c==q and g==h and scatter(k,c,arm,True)[0]==pt and gather(k,c,arm,True)[0]==pt
   assert not any(a==b for a,b in zip(c,c[1:]));S.append(c)
  assert list(map(len,S))==LENGTHS and [pipeline.prefix(S[i],S[j]) for i in range(9) for j in range(i+1,9)]==PREFIX
  out['arms'][arm]={'S':S,'measurement':check(S)}
 return out
# prefix is supplied by the detector module
pipeline.prefix=__import__('detector_audit').prefix
def draw(fam,start,n,path):
 rows=[]
 with path.open('x') as f:
  for trial,lang,book in ids(fam,start,n):
   g=packet(fam,trial,lang,book);f.write(json.dumps(g,separators=(',',':'))+'\n');f.flush();rows.append(g)
 return rows
def checked(path,expected,fam):
 rows=pipeline.validate(path,[(t,a,c) for t,_,_ in expected for a in ARMS for c in (False,True)])
 book_ids=[1400,1342,5186,11940,13691,13920,36190,7000,45046];allowed={t:(lang,book_ids[book]) for t,lang,book in expected}
 for row in rows:
  if row['language']!=allowed[row['trial']][0] or row['family']!=fam or row['book']!=allowed[row['trial']][1]:raise ValueError('source family, language or book')
 return rows
def power(s):
 total=s['decreases']+s['increases']+s['ties']+s['missing'];q=(s['decreases']+s['increases'])/total
 if not q:return 0.
 a=s['decreases']/(s['decreases']+s['increases']); p=0.
 for n in range(33):
  for k in range(n+1):
   if binom.sf(k-1,n,.5)<.01/3:p+=binom.pmf(n,32,q)*binom.pmf(k,n,a)
 return p
def fullrun(S):
 n=0
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];end=min(len(a),len(b));d=pipeline.prefix(a,b)
   if not 0<d<end:continue
   active=0
   for t in range(d+1,end):
    if a[t]==b[t]:active+=1
    else:
     if active>=13:n+=1
     active=0
   if active>=13:n+=1
 return n
def aggregate(rows):
 out=pipeline.summarize(rows)
 for key,cell in out.items():
  arm,typ,lang=key.split('/');v=[r for r in rows if r['arm']==arm and r['control']==(typ=='null') and (lang=='pooled' or r['language']==lang)]
  cell['full_suffix_runs13']=sum(fullrun(r['S']) for r in v);cell['full_suffix_groups13']=sum(fullrun(r['S'])>0 for r in v)
  cell['zero_run_group_upper95']=(1-.05**(1/len(v))) if not cell['full_suffix_groups13'] else None;cell['zero_mask_group_upper95']=(1-.05**(1/len(v))) if not cell['groups_with_template'] else None
 return out
def dump(path,x):path.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def stage(fam,start,n,tag,dest=G):
 exp=ids(fam,start,n);raw=dest/(tag+'_raw.jsonl');closed=dest/(tag+'_closed.jsonl');tic=time.monotonic();groups=draw(fam,start,n,raw);pipeline.create(groups,closed,True);seal={'raw':sha(raw),'closed':sha(closed),'n':n,'elapsed_seconds':time.monotonic()-tic};dump(dest/(tag+'_seal.json'),seal);rows=checked(closed,exp,fam);return rows,seal
def holm(ps):
 ordered=sorted(ps,key=ps.get);out={};mx=0
 for i,key in enumerate(ordered):mx=max(mx,min(1,(len(ps)-i)*ps[key]));out[key]=mx
 return out
def main():
 clock('pilot_precheck',reserve=3000)
 assert all((O/x).exists() for x in ('BARRIER.json','EXTRA_CONTROLS.json','NULL_FAULT_CONTROL.json','FIXTURE_REBUILD.json'))
 code=['factory.cjs','run.py','rebuild.py','fixture_rebuild.py','barrier.py','extra_controls.py','null_fault_control.py','pipeline.py','counts.py','instrument.py','floors.py','detector_audit.py','detect.cjs','block_null.py','card_counter.py','PROTOCOL.md','NULL_LAW.md','INPUTS.json','ALLOWLIST.json','BARRIER.json','EXTRA_CONTROLS.json','NULL_FAULT_CONTROL.json','FIXTURE_REBUILD.json','BOOK_MANIFEST.json']
 dump(O/'PREPILOT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':{x:sha(O/x) for x in code},'book_tables':sha(G/'book_tables.json')})
 pilot={};t=time.monotonic()
 for fam in FAMS:
  clock('pilot_'+fam,reserve=2500);rows,seal=stage(fam,341010000,12,'pilot_'+fam);sg=pipeline.signs(rows);pilot[fam]={'signs':sg,'power_n32':power(sg),'forecast_floor':2**-32,'seal':seal};dump(O/'PILOT_CHECKPOINT.json',pilot)
 elapsed=time.monotonic()-t
 cleanpilot=G/'pilot_clean';cleanpilot.mkdir(exist_ok=False);pilot_replay={}
 for fam in FAMS:
  clock('pilot_seed_replay_'+fam,reserve=1800);tag='pilot_'+fam;rr,_=stage(fam,341010000,12,tag,cleanpilot)
  assert all(sha(cleanpilot/(tag+x))==sha(G/(tag+x)) for x in ('_raw.jsonl','_closed.jsonl')) and pipeline.signs(rr)==pilot[fam]['signs']
  pilot_replay[fam]=True
 dump(O/'PILOT_REPLAY.json',pilot_replay)
 advanced=[f for f in FAMS if pilot[f]['power_n32']>=.8 and pilot[f]['forecast_floor']<.01/3];forecast=2*(elapsed/36)*(32*len(advanced)+36)+1200
 left=10800-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(); runtime_ok=forecast<left
 if not runtime_ok:advanced=[]
 dump(O/'PILOT.json',{'families':pilot,'elapsed':elapsed,'forecast_seconds_including_delivery':forecast,'remaining_seconds':left,'runtime_ok':runtime_ok,'advanced':advanced,'method':'exact multinomial category projection; pilot favorable/unfavorable/tie/missing empirical probabilities; one-sided .01/3'})
 clock('pilot_checkpoint',reserve=1200)
 dump(O/'MAIN_SEAL.json',{'advanced':advanced,'pins':{x:sha(O/x) for x in code},'pilot':sha(O/'PILOT.json'),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
 result={};allrows={}
 for fam in advanced:
  clock('main_'+fam,reserve=1200);rows,seal=stage(fam,341100000,32,'main_'+fam);allrows[fam]=(rows,seal)
 for fam,(rows,seal) in allrows.items():result[fam]={'signs':pipeline.signs(rows),'cells':aggregate(rows),'seal':seal}
 p={f:result[f]['signs']['p'] if f in advanced else 1 for f in FAMS};adjusted=holm(p)
 for f in advanced:result[f]['holm_p']=adjusted[f]
 dump(O/'MAIN.json',result);clock('main_inference_checkpoint',reserve=1200)
 # Fresh-directory complete generation, validation, nulls and byte-comparison.
 clean=G/'clean';clean.mkdir(exist_ok=False);replay={}
 for stage_name,start,n,fs in [('main',341100000,32,advanced)]:
  for fam in fs:
   clock('rebuild_'+stage_name+'_'+fam,reserve=1200);tag=stage_name+'_'+fam;rows,seal=stage(fam,start,n,tag,clean)
   for suffix in ('_raw.jsonl','_closed.jsonl'):
    assert sha(clean/(tag+suffix))==sha(G/(tag+suffix))
   if stage_name=='main':
    assert pipeline.canon(aggregate(rows))==pipeline.canon(result[fam]['cells']) and pipeline.signs(rows)==result[fam]['signs']
   replay[tag]={'raw_and_closed_identical':True,'records':len(rows)}
 dump(O/'REBUILD.json',replay);clock('rebuild_checkpoint',reserve=0)
if __name__=='__main__':main()
