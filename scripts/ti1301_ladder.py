"""Conditional lower-known-letter and fresh synthetic stages, TCTIES1301."""
from ti1301_run import *

def mixed_batch(tags,grade_now=True):
 """Two timed controllers with the prescribed individual1200/1800s caps."""
 assert len(tags)<=2;cs=[]
 for tag in tags:
  cap=1800 if read(G/'inputs'/(tag+'.json'))['fraction']==0 else 1200
  assert 14400-clock('mixed_'+tag,solver=True)>cap+180
  fd=(G/'outputs'/(tag+'.log')).open('w');beg=time.monotonic()
  c=subprocess.Popen([PY,'-B',ROOT/'scripts/ti1301_run.py','solve',tag,str(cap)],stdout=fd,stderr=subprocess.STDOUT)
  event('CONTROLLERS',dict(event='launch',tag=tag,pid=c.pid,cap=cap));cs.append((tag,c,fd,beg,cap))
 try:
  for tag,c,fd,beg,cap in cs:
   rc=c.wait(timeout=max(1,cap+15-(time.monotonic()-beg)));fd.close()
   event('CONTROLLERS',dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True));assert rc==0,(tag,rc)
 finally:
  for tag,c,fd,beg,cap in cs:
   if c.poll()is None:c.terminate();c.wait(timeout=10)
   fd.close()
 dump('SEAL_'+'_'.join(tags),dict(utc=utc(),outputs=[pin(G/'outputs'/(tag+'.json'))for tag in tags]))
 return grade(tags)if grade_now else[]

def stage2():
 assert read(R/'STAGE1.json')['lift'];clock('stage2_before');rows=[]
 pilot=read(R/'STAGE1.json')['rows'];lowest={r['language']:r['fraction']for r in pilot if r['arm']=='TRUE'and r['success']}
 alive=[];tags=[]
 for lang,frac in [('fi',.1),('en',.25)]:
  tag=f'lower_{lang}_{int(frac*100)}';prepare_dev(tag,lang,frac,'TRUE');tags.append(tag)
 dump('STAGE2_INPUT_FREEZE',dict(utc=utc(),source=pin(Path(__file__)),inputs=[pin(G/'inputs'/(t+'.json'))for t in tags],settings=pin(R/'PROTOCOL.json')))
 rr=batch(tags);rows+=rr
 for r in rr:
  if r['success']:lowest[r['language']]=r['fraction'];alive.append(r['language'])
 dump('STAGE2_PROGRESS',dict(rows=rows,lowest=lowest));clock('stage2_first_checkpoint')
 tags=[]
 for lang in alive:
  tag=f'lower_{lang}_0';prepare_dev(tag,lang,0,'TRUE');tags.append(tag)
 if tags:
  rr=batch(tags,1800);rows+=rr
  for r in rr:
   if r['success']:lowest[r['language']]=0
 clock('stage2_TRUE_checkpoint');tags=[]
 for lang,frac in lowest.items():
  tag=f'detected_{lang}_{int(frac*100)}';prepare_dev(tag,lang,frac,'DETECTED');tags.append(tag)
 # Detected and matched-null calls are independent at the frozen lowest rung.
 for i,(lang,frac)in enumerate(lowest.items()):
  tag='null_TRUE_'+lang;p=make(tag,29,lang,1301020000+i,kind='shuffled',fraction=frac,book_index=i%2);p.update(ties=read(G/'ties'/f'{lang}_TRUE.json')['groups'],arm='TRUE_NULL',fraction=frac);write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
 dump('STAGE2_FINAL_INPUT_FREEZE',dict(utc=utc(),inputs=[pin(G/'inputs'/(t+'.json'))for t in tags]))
 for i in range(0,len(tags),2):rows+=mixed_batch(tags[i:i+2])
 clock('stage2_DETECTED_null_checkpoint')
 det={r['language']:r['fraction']for r in rows if r['arm']=='DETECTED'and r['success']};fresh=all(k in det for k in ('en','fi'))
 dump('STAGE2',dict(rows=rows,lowest_TRUE=lowest,lowest_DETECTED=det,stage3_authorized=fresh,nulls_legal=sum(r['certificate']for r in rows if r['arm']=='TRUE_NULL')));clock('stage2_checkpoint');print(json.dumps(read(R/'STAGE2.json')),flush=True)

def stage3():
 s=read(R/'STAGE2.json');assert s['stage3_authorized'];clock('stage3_before');specs=[]
 for lang in ('en','fi'):
  for j in range(4):specs.append(dict(tag=f'fresh_{lang}_{j}',language=lang,index=j,kind='plant',seed=1301030000000+(lang=='fi')*1000+j,fraction=s['lowest_DETECTED'][lang]))
 for j,lang in enumerate(('en','fi')):specs.append(dict(tag='fresh_null_'+lang,language=lang,index=j,kind='shuffled',seed=1301030001000+j,fraction=s['lowest_DETECTED'][lang]))
 cap=1800 if any(v==0 for v in s['lowest_DETECTED'].values())else 1200
 groups=[specs[i:i+2]for i in range(0,len(specs),2)]
 # Do not begin a cohort that cannot finish under the original hard deadline.
 required=sum(max(1800 if x['fraction']==0 else 1200 for x in group)+15 for group in groups)+180
 if 14400-clock('stage3_budget_check')<required:
  dump('STAGE3',dict(status='NOT_RUN_TIME_LIMIT',required_seconds=required,remaining_seconds=14400-clock('stage3_time_block'),external_blocker='Original four-hour measured-awake limit; insufficient remaining budget for the entire frozen cohort.'));return
 dump('FRESH_FREEZE',dict(utc=utc(),source=pin(Path(__file__)),solver=pin(G/'search.cpp'),protocol=pin(R/'PROTOCOL.json'),specs=specs,cap=cap,success='>=1007/1027 + independent exact all9 replay; no legal readable null',freshness='New seeds, original pinned1283 plant works; development/fresh separation procedural, no Eye gate claim.'))
 for x in specs:
  p=make(x['tag'],29,x['language'],x['seed'],kind=x['kind'],fraction=x['fraction'],book_index=x['index']%2);p.update(ties=read(G/'ties'/f'{x["language"]}_DETECTED.json')['groups'],arm='DETECTED'if x['kind']=='plant'else'DETECTED_NULL',fraction=x['fraction']);write(G/'inputs'/(x['tag']+'.json'),p)
 for group in groups:mixed_batch([x['tag']for x in group],grade_now=False)
 dump('FRESH_SEAL',dict(utc=utc(),outputs=[pin(G/'outputs'/(x['tag']+'.json'))for x in specs]));rows=grade([x['tag']for x in specs]);passed={lang:sum(r['success']for r in rows if r['arm']=='DETECTED'and r['language']==lang)for lang in ('en','fi')}
 dump('STAGE3',dict(status='COMPLETE',rows=rows,passes_out_of_four=passed,nulls_legal=sum(r['certificate']for r in rows if r['arm']=='DETECTED_NULL'),owner_gate_credit=0));clock('stage3_checkpoint');print(json.dumps(read(R/'STAGE3.json')),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='stage2':stage2()
 elif sys.argv[1]=='stage3':stage3()
