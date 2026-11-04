import sys;sys.dont_write_bytecode=True
from cl1035_calls import *

def prepare():
 clock('stage4_queue_freeze');gate=read(R/'GATE1035.json');assert gate['status']=='PASS';c=read(R/'EYE_CENSUS1035.json');rung=c['l_eye'];assert rung is not None
 row=next(r for r in c['rungs']if r['rung']==rung);records=[json.loads(s)for s in Path(row['full_survivor_list']['path']).read_text().splitlines()];alive={r['entry']for r in records if r['kind']=='parent'and r['surviving_keyword_count']}
 queue=[r for r in records if r['entry']in alive and r['kind']!='parent']+[r for r in records if r['entry']in alive and r['kind']=='parent']
 calls=[]
 for r in queue:
  i=-1 if r['kind']=='parent'else int(r['kind'][4:]);p=historical(G/'inputs'/f'census_{rung}_{r["entry"]}_{i}.in');p.update(cap=300,limit=1);name=f'eye_fit_{r["entry"]}_{i}';write(G/f'{name}_packet.json',p);calls.append(dict(name=name,entry=r['entry'],kind=r['kind'],ids=r['ids'],survivor_ids=r['surviving_keyword_ids'],seed=1035800000+4*r['entry']+(i if i>=0 else 3),packet=pin(G/f'{name}_packet.json')))
 write(R/'EYE_RUN_PROTOCOL1035.json',dict(status='FROZEN_BEFORE_FITTED_EYE_RUN',gate=pin(R/'GATE1035.json'),ladder=pin(R/'LADDER1035.json'),binary=pin(G/'portfolio'),model=pin(H13/'generated/models/A27_order5.bin'),calls=calls,cap_seconds=300,machine_budget_seconds=2400,order='all matched nulls for Eye survivors first;Eye queue only after every null finishes with zero readable text;unrun calls to request draft',stop='any emitted Eye witness stops remaining Eye work,full text/key/v3/physical replay recorded;readable output startsTier2,never called solved',resume='only next untouched call;interrupted calls UNKNOWN and never retried;no tuning;no external job submitted',readability_rules_sha256=read(R/'PINS1035.json')['score_sha256'],prior_all_nine_information='known framing,opening relationships and protected isomorphs;not held-outmessage9validation'))

def scorer():
 # Copied equations use only pinned1013model/text assets; no excluded path.
 source=(ROOT/'scripts/lg1013_v3.py').read_text();source=source.replace('from lg1013_common import *',"from cl1035_common import *\nimport collections\nALPH={27:'abcdefghijklmnopqrstuvwxyz '};L=[98,102,117,101,136,123,118,119,113]")
 source=source.replace("G/'books'","H13/'generated/books'").replace("G/'lm27.npy'","H13/'generated/lm27.npy'")
 path=ROOT/'scripts/cl1035_v3.py';path.write_text(source);ns={};exec(compile(source,str(path),'exec'),ns);return ns

def run():
 clock('stage4_survivors_start');f=read(R/'EYE_RUN_PROTOCOL1035.json');assert sha(G/'portfolio')==f['binary']['sha256'];v3=scorer();rows=[];used=0.;blocked=False;start=time.monotonic()
 for j,c in enumerate(f['calls']):
  clock('stage4_call_check',index=j,used_machine_seconds=used)
  if used+330>2400 or 2*(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+660>260*60:break
  if c['kind']=='parent'and blocked:break
  p=read(c['packet']['path']);hs,s=call(c['name'],p,4,c['seed']);used+=s['wall_seconds'];emissions=[]
  for h in hs:
   score=v3['features'](h['text']);ind=v3['independent_features'](h['text'])
   assert all(score[k]==ind[k]if isinstance(score[k],bool)else abs(score[k]-ind[k])<1e-7 for k in score)
   emissions.append(dict(key=h,text=[''.join(ALPH[x]for x in b)for b in h['text']],readability=score,independent_readability=ind,full_physical_reencryption=True))
  row=dict(**c,summary=s,emissions=emissions);rows.append(row)
  write(R/'EYE_RUN1035.json',dict(status='RUNNING',rows=rows,charged_machine_seconds=used))
  if c['kind']!='parent'and any(x['readability']['accepted_v3']for x in emissions):blocked=True;break
  if c['kind']=='parent'and emissions:
   readable=any(x['readability']['accepted_v3']for x in emissions);write(R/'EYE_WITNESS1035.json',dict(call=row,readable=readable,rule='CL A27,read3a,bodyreset,letterselectsw[a mod4],commonfree83cardnaming',protocol_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),null_rows=[r for r in rows if r['kind']!='parent']))
   if readable:write(R/'TIER2_STOP1035.json',dict(reason='Readable Eye text under frozenv3',witness=pin(R/'EYE_WITNESS1035.json'),required_next='freeze exact candidate;independent prediction checks;independent review;lane1research-map handoff;never call solved'))
   blocked=True;break
 nextindex=len(rows);remaining=f['calls'][nextindex:];write(R/'REQUEST_DRAFT_1035.json',dict(submitted=False,remaining_calls=remaining,protocol=pin(R/'EYE_RUN_PROTOCOL1035.json'),completed=len(rows),remaining=len(remaining),call_cap_seconds=300,price_seconds=300*len(remaining),kill_resume=f['resume'],reason='frozen40machine minute survivor queue limit or first witness stop',binary=pin(G/'portfolio')))
 write(R/'EYE_RUN1035.json',dict(status='STOPPED_WITNESS_OR_NULL_ALERT'if blocked else'COMPLETE'if not remaining else'BUDGET_REQUEST_DRAFT',rows=rows,charged_machine_seconds=used,remaining=len(remaining),eye_fitted_calls=sum(r['kind']=='parent'for r in rows),null_fitted_calls=sum(r['kind']!='parent'for r in rows)))
 clock('stage4_complete',calls=len(rows),remaining=len(remaining))
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
