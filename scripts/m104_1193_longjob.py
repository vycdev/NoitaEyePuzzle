"""Unsubmitted serial continuation; enforce frozen consumer power eligibility.

Only the long-job runner may invoke this later from the reviewed request.
No scheduling/submission API, active-job files or external messages are used.
"""
import os,sys,json,datetime as dt
sys.dont_write_bytecode=True
from pathlib import Path
import m104_1193_common as c
os.chdir(c.ROOT)
request=c.read(c.R/'REQUEST_DRAFT_1193_READY.json')
assert request['eligible']and c.read(c.R/'MENU_POWER1193.json')['status']=='PASS','MENU_UNPOWERED: new-bank Eye continuation prohibited'
assert c.pin(Path(__file__))==request['runner']
assert request['max_hours']<=48 and request['workers']==1
freeze=c.read(c.R/'FREEZE1193.json')
for x in freeze['code']+freeze['null_sources']+[freeze['engine'],freeze['bank'],freeze['decoys']]:assert c.pin(c.ROOT/x['path'])==x
jobs=c.read(sys.argv[1]);assert c.pin(Path(sys.argv[1]))==request['job_file']
original_G=c.G;original_R=c.R
run=original_G/'longjob'/dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
c.G=run;c.R=run/'receipts';c.START=dt.datetime.now(dt.timezone.utc);c.DEADLINE=c.START+dt.timedelta(hours=request['max_hours'])
for p in(c.G,c.R,*[c.G/s for s in('inputs','outputs','logs','tmp','cache','books')]):p.mkdir(parents=True,exist_ok=True)
for k in('TMPDIR','TMP','TEMP'):os.environ[k]=str(c.G/'tmp')
os.environ['XDG_CACHE_HOME']=str(c.G/'cache')
from m104_1193_harness import call,child
from m104_1193_model import config,check
ct=c.read(original_G/'inputs/eye_once.json');ct=ct.get('ct',ct.get('ciphertext'))
cfg=config(6);rows=[]
for n,j in enumerate(jobs):
 if(c.DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<j['cap']+600:break
 e=j['entry'];texts=e.get('letters',e.get('prefixes'));crib=[[c.ABC.index(ch)for ch in s[:12]]+[-1]*(L-12)for s,L in zip(texts,c.L)]
 o=call(dict(config=cfg,ct=ct,crib=crib),j['cap'],f'LJ_{n:05d}');check(o,cfg,ct)
 row=dict(job=n,which=j['which'],bank=j['bank'],index=j['index'],status=o['status'],output=o.get('output'),independent_physical_replay=o['status']=='SAT')
 rows.append(row);c.write(c.G/'rows.json',rows)
 if o['status']=='SAT':
  # A returned key is sealed and independently replayed immediately. Full
  # matched-parent/readability review must precede any scientific claim;
  # stop rather than silently publish a candidate from a background job.
  c.write(c.G/'SAT_REVIEW_REQUIRED.json',dict(job=j,output=o['output'],exact_reencryption=True,followup='4frozen1193300000-3parentnulls, paireddecoy andA27v3reportonly'))
  break
c.write(c.G/'FINISH.json',dict(returned=len(rows),planned=len(jobs),all_calls_reaped=True,unsubmitted_request=request['status']))
