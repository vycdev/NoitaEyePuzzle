#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,pathlib,time,hashlib,collections,shutil,subprocess
from instrument694 import counts,terms,oracle,match,dump
from report694 import report
from rebuild694 import reconstruct,compare
import numpy as np
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';MAIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');SRC=MAIN.parent

def scan(filename):
 with (MAIN/filename).open() as f:
  for line in f:yield json.loads(line)
def sha(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def codec(k,seq,dec=False):
 deck=k['deck'][:];queue=[None]*k['d']; last=None; out=[];guards=selected=0
 for value in seq:
  shift=0 if k['kind']=='K0' else sum(a+1 for a in queue if a is not None)
  sites=[2*((a+shift)%41) if k['kind']=='RAIL' else k['read'][(a+shift)%len(k['read'])] for a in range(len(k['read']))]
  guarded=next((i for i,s in enumerate(sites) if last is not None and deck[s]==last),None) if k['guard'] else None
  if guarded is not None:sites[guarded]=k['spare'];guards+=1
  if dec:
   a=next(i for i,s in enumerate(sites) if deck[s]==value); out.append(a); c=value
  else:
   a=value;c=deck[sites[a]];out.append(c)
  selected+=int(guarded==a) if guarded is not None else 0
  old=queue.pop(0) if queue else a; action=k['S'] if old is None else k['actions'][old];deck=[deck[i] for i in action]
  if k['d']:queue.append(a)
  last=c
 return out,guards,selected

def physical(p):
 guards=selected=0
 for plain,cipher in zip(p['pt'],p['S']):
  enc,g,s=codec(p['key'],plain);dec,_,_=codec(p['key'],cipher,True)
  assert enc==cipher and dec==plain
  guards+=g;selected+=s
 assert guards==p['guards'] and selected==p['selected_guards']

def select():
 by={}
 for r in scan('rows.jsonl'):
  if r['id']=='R_6_3' and not r['control']:
   by[r['trial']]=r
 selected=[]
 for lang in ('en','fi'):
  rows=sorted((r for r in by.values() if r['language']==lang),key=lambda r:r['trial']);seen=set();chosen=[]
  for r in rows:
   if r['book']['id'] not in seen:chosen.append(r);seen.add(r['book']['id'])
  for r in rows:
   if len(chosen)>=9:break
   if r not in chosen:chosen.append(r)
  selected+=chosen
 assert len(selected)==18 and len({r['book']['id'] for r in selected})==9
 return [r['trial'] for r in selected]

def replay(ids,packets):
 dest=G/'replay';dest.mkdir(exist_ok=True)
 closure=pathlib.Path('results/r63_held_out_card_20261030');shutil.copy2(closure/'worker621.cjs',dest/'worker621.cjs');shutil.copytree(closure/'reused611',dest/'reused611',dirs_exist_ok=True)
 for x in json.loads((D/'AUTHENTICATION.json').read_text())['files'][3:]:
  rel=pathlib.Path(x['path']).relative_to('results/r63_held_out_card_20261030/generated/public');target=dest/'public'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/x['path'],target)
 jobs=[x for x in json.loads((MAIN/'jobs.json').read_text()) if x['trial'] in ids and x['id'] in ('R_6_3','K0')];run=dest/'pilot';run.mkdir(exist_ok=False);(run/'jobs.json').write_text(json.dumps(jobs))
 env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(dest/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(dest/'worker621.cjs'),str(run/'jobs.json'),str(run/'packets.jsonl'),str(int(time.time()+3000))],env=env,check=True)
 got=[json.loads(s) for s in (run/'packets.jsonl').open() if not json.loads(s)['control']]; lookup={(p['trial'],p['id']):p for p in packets}; assert len(got)==2*len(ids)
 for p in got:assert p==lookup[p['trial'],p['id']]
 return len(got)

def pilot():
 start=time.monotonic();ids=select();T={'selection_scan':time.monotonic()-start};ps=[];rows={};t=time.monotonic()
 for r in scan('rows.jsonl'):
  if r['trial'] in ids and r['id'] in ('R_6_3','K0') and not r['control']:
   k=(r['trial'],r['id']);assert k not in rows;rows[k]=r
 for p in scan('packets.jsonl'):
  if p['trial'] in ids and p['id'] in ('R_6_3','K0') and not p['control']:ps.append(p)
 T['input_scan']=time.monotonic()-t;assert len(ps)==36 and len(rows)==36
 for trial in ids:
  r,k=[next(p for p in ps if p['trial']==trial and p['id']==a) for a in ('R_6_3','K0')];assert r['pt']==k['pt'] and r['source_hash']==k['source_hash'] and r['book']==k['book'] and r['language']==k['language'] and r['key']['deck']==k['key']['deck']
 own=[];t=time.monotonic()
 for p in ps:
  assert sha(p['pt'])==p['source_hash'] and sha(p['key'])==p['key_hash'];v=terms(counts(p['S']));assert match(v,oracle(counts(p['S'])));r=rows[p['trial'],p['id']];own.append({'trial':p['trial'],'arm':'R' if p['id']=='R_6_3' else 'K','corner':r['group_corner'],'language':p['language'],'book':p['book']['id'],'value':v,'counts':counts(p['S']).tolist()})
 T['pilot_count_and_rational']=time.monotonic()-t;t=time.monotonic()
 for p in ps:physical(p)
 T['pilot_physical']=time.monotonic()-t;t=time.monotonic();n=replay(ids[:4]+ids[9:13],[p for p in ps if p['trial'] in ids[:4]+ids[9:13]]);T['seed_replay_8']=time.monotonic()-t
 # Expand actual pilot groups to full shape for planned consumer timing.
 big=[dict(r,trial=900000000+i) for i in range(4096) for r in own[(i%18)*2:(i%18)*2+2]]
 t=time.monotonic();summary=report(big,G/'pilot_full',2000);T['full_shape_reporting']=time.monotonic()-t
 t=time.monotonic();check=reconstruct(big,G/'pilot_rebuild',2000);compare(summary,check);assert (G/'pilot_full/details.md').read_bytes()==(G/'pilot_rebuild/details.md').read_bytes();T['independent_rebuild']=time.monotonic()-t
 base=np.array(own[0]['counts']);local=base.copy();source=next(a for a in range(83) if local[0,a]);target=(source+1)%83;local[0,source]-=1;local[0,target]+=1
 aligned=base.copy();aligned[1]=np.roll(aligned[1],17);assert np.allclose(terms(base)['self'],terms(aligned)['self']);assert not np.allclose(terms(base)['pairs'],terms(aligned)['pairs'])
 shifts={};t=time.monotonic()
 for name,k in [('zero',base),('local',local),('alignment',aligned)]:
  plant=[dict(r,counts=(base if r['arm']=='R' else k).tolist(),value=terms(base if r['arm']=='R' else k)) for r in big]; result=report(plant,G/('plant_'+name),2000);ar=result['all/all']['arms']; delta=ar['K']['b']-ar['R']['b'];shifts[name]=delta
 assert shifts['zero']==0 and shifts['local']!=0 and shifts['alignment']!=0
 T['three_full_shape_plants']=time.monotonic()-t
 remaining=10800-(time.time()-int(os.environ.get('STEP694_START','1793361624')));forecast=T['input_scan']+T['pilot_count_and_rational']*4096/18+T['pilot_physical']*4096/18+T['seed_replay_8']+T['full_shape_reporting']+T['independent_rebuild']; decision=2*forecast+1200<=remaining
 dump(D/'PILOT.json',{'ids':ids,'timings':T,'packets':36,'seed_packets':n,'plant_b_differences':shifts,'remaining_seconds':remaining,'forecast_seconds':forecast,'twice_plus_reserve_seconds':2*forecast+1200,'hard_cap_fits':decision,'aim_90min_fits':2*forecast+1200<=5400-(time.time()-int(os.environ.get('STEP694_START','1793361624'))),'status':'PASS' if decision else 'INCOMPLETE_RUNTIME','note':'Forecast conservatively includes 4096/18 times full pilot rational oracle and full physical checks.'})
 assert decision
if __name__=='__main__':pilot()
