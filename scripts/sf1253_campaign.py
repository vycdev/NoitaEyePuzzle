"""Frozen conditional ladder; no practice answer is read before the output seal."""
from sf1253_run import *

def specification():
 cases={}
 for rung,s in [('B_s2',2),('B_s4',4),('B_s8',8),('unknownB_s2',2)]:
  offset={'B_s2':0,'B_s4':100,'B_s8':200,'unknownB_s2':300}[rung]
  for kind,base,langs in [('pilot',1253001000000+offset,['EN','FI']),('cohort',1253002000000+offset,['EN','FI','EN','FI'])]:
   cases[rung+'_'+kind]=[dict(tag=f'{rung}_{kind}_{i}',language=lang,seed=base+[0,1,3,4][i],s=s)for i,lang in enumerate(langs)]
 return dict(utc=utc(),cases=cases,budgets=dict(supplied_pilot=300,unknown_pilot=600,cohort=600),emission_order='short prefixes interleaved by time then body index; all1027 endpoint equations',branch_order='first changed unassigned row on failed path; all legal alternative values, single-hit endpoint successes first, numeric tie break; earlier rows fixed to parent completion',completion='close each partial directed chain; other rows identity; exact permutation legality and moved-site union cap',rule='pilot2/2 certified; full cohort>=3/4 certified and0/2 legal null outputs; independent exact replay of all nine bodies; no original-key equality requirement',stop='Stop whole ladder after a failed B-supplieds2 pilot/cohort. At s4/s8 stop expansion on failed pilot and cohort highest passing s. Unknown B conditional on Stage2 passing. Check total time/disk before every call; reserve900s for closeout.',information='Whole text and initial card names supplied. B supplied is a sub-case with more given than the family allows. These tests do not qualify an Eye run or unknown-text recovery gate.',inputs='1250 exact-support generator andS3 prose projection, A27, no-double off, current reserved works',null='1250 matched24 within-body ciphertext swaps outside protected first49/copy-window borders; preserve histograms and source masks',workers=1,code=[pin(p)for p in sorted((ROOT/'scripts').glob('sf1253_*'))],binary=pin(G/'swapfind'))

def cohort(rung,kind):
 clock('stage_'+rung+'_'+kind);freeze=read(R/'FREEZE1253.json');cases=freeze['cases'][rung+'_'+kind];jobs=[]
 seconds=600 if kind=='cohort' or rung.startswith('unknown')else 300
 # Generate every input in this batch before starting a solver. Keep answers separate.
 for c in cases:
  p,a=plant(c['language'],c['seed'],c['s']);B=None if rung.startswith('unknown')else a['key']['B']
  tag=c['tag'];ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists()and not ap.exists()
  write(ip,dict(packet=p,B=B));write(ap,a);jobs.append(dict(c,kind='plant',input=pin(ip),answer=pin(ap)))
  if kind=='cohort'and len(jobs)<4:
   null,nr=matched_null(p,c['seed']+900000);nt=tag+'_null';nip=G/'inputs'/(nt+'.json');write(nip,dict(packet=null,B=B));jobs.append(dict(c,tag=nt,kind='null',input=pin(nip),null_recipe=nr))
 dump('INPUTS_'+rung+'_'+kind,dict(utc=utc(),jobs=jobs))
 records=[]
 for job in jobs:
  elapsed=clock('before_'+job['tag'])
  if elapsed+seconds+900>=12600:raise RuntimeError('TIME_LIMIT: insufficient full call plus closeout reserve')
  d=read(ROOT/job['input']['path']);r=solve(d['packet'],d['B'],seconds,job['tag']);op=G/'outputs'/(job['tag']+'.json');write(op,r)
  records.append(dict(tag=job['tag'],kind=job['kind'],output=pin(op),inclusive_seconds=r.get('seconds_inclusive',r.get('seconds'))))
  dump('CALL_'+job['tag'],dict(utc=utc(),**records[-1]))
 # The seal comes BEFORE opening any batch answer for grading.
 dump('SEAL_'+rung+'_'+kind,dict(utc=utc(),outputs=records,code_revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),procedural_only=True))
 grades=[]
 for job,record in zip(jobs,records):
  p=read(ROOT/job['input']['path'])['packet'];r=read(ROOT/record['output']['path']);valid=False
  if r.get('key'):valid=replay(p,r['key'])
  if job['kind']=='plant':
   a=read(ROOT/job['answer']['path']);assert a['plaintext']==p['crib'];assert verify(p,a['key'])
  grades.append(dict(tag=job['tag'],kind=job['kind'],valid=bool(valid),status=r['status'],seconds=record['inclusive_seconds'],anatomy={k:v for k,v in r.items()if k not in ('key','keys')}))
 plants=[g for g in grades if g['kind']=='plant'];nulls=[g for g in grades if g['kind']=='null']
 passed=sum(g['valid']for g in plants)>=(2 if kind=='pilot'else 3)and not any(g['valid']for g in nulls)
 result=dict(utc=utc(),rung=rung,kind=kind,passed=passed,plant_successes=sum(g['valid']for g in plants),plants=len(plants),legal_nulls=sum(g['valid']for g in nulls),nulls=len(nulls),grades=grades)
 dump('GRADE_'+rung+'_'+kind,result);clock('complete_'+rung+'_'+kind);checkpoint(rung+' '+kind+' sealed and certified');return result

def main():
 if len(sys.argv)>1 and sys.argv[1]=='freeze':
  clock('freeze_before_fresh_pilots');assert read(R/'EXHAUSTIVE1253.json')['all_pass'];dump('FREEZE1253',specification());checkpoint('freeze exact first-hit solver and ladder before fresh plants');return
 if len(sys.argv)>1:cohort(sys.argv[1],sys.argv[2]);return
 p=cohort('B_s2','pilot')
 if not p['passed']:
  dump('LADDER1253',dict(utc=utc(),stage2='pilot failed; stop ladder',tracked_known_letters=None,no_later_rungs=True));checkpoint('failed supplied-B s2 pilot stops ladder');return
 c=cohort('B_s2','cohort')
 if not c['passed']:
  dump('LADDER1253',dict(utc=utc(),stage2='cohort failed; stop ladder',tracked_known_letters=None,no_later_rungs=True));checkpoint('supplied-B s2 cohort stops ladder');return
 highest=None
 for rung in ('B_s4','B_s8'):
  if cohort(rung,'pilot')['passed']:highest=rung
  else:break
 if highest:cohort(highest,'cohort')
 if cohort('unknownB_s2','pilot')['passed']:cohort('unknownB_s2','cohort')
 dump('LADDER1253',dict(utc=utc(),stage2='passed',highest_supplied_pilot=highest,L100='Requires whole-text unknown-B cohort pass and a prospective frozen unknown-letter extension; no such extension is part of this implementation.',tracked_known_letters=None));checkpoint('conditional ladder complete')

if __name__=='__main__':main()
