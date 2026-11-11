"""Conditional synthetic-only TCCHRON2 warm comparison and full pilot."""
from tc1309_run import *
import statistics

def cell_lift(rows,lang,comparison='NONE',fraction=.25):
 true=[r for r in rows if r['language']==lang and r['arm']=='TRUE'and r['fraction']==fraction]
 other=[r for r in rows if r['language']==lang and r['arm']==comparison and r['fraction']==fraction]
 assert len(true)==len(other)==2
 return sum(r['success']for r in true)>sum(r['success']for r in other)or statistics.median(r['correct']for r in true)>=statistics.median(r['correct']for r in other)+150

def run_tags(tags,mode='full',reserve=180):
 done=[]
 estimate=1300 if mode=='full'else 140
 for i in range(0,len(tags),2):
  if LIMIT-clock('conditional_budget',solver=True)<estimate+reserve:
   dump('TIME_LIMIT',dict(utc=utc(),unrun=tags[i:],mode=mode,blocker='12600-second measured-awake cap leaves insufficient time for a complete fixed-work pair and closeout.'));break
  batch(tags[i:i+2],mode);done+=tags[i:i+2]
 return grade(done)if done else[]

def warm_only():
 assert read(R/'STAGE1.json')['status']=='PASS';clock('stage2a_before')
 tags=[f'{lang}_{int(frac*100)}_{arm}_{seed}'for lang in ('fi','en')for frac in (.25,.1,0)for arm in ('NONE','TRUE','SHUFFLED')for seed in (1309001,1309002)]
 # At0% no prefix is available; its frozen work allocation transfers to
 # an equal second block of chronological sweeps, keeping about120s warm work.
 rows=run_tags(tags,'warm');dump('STAGE2A',dict(rows=rows,status='COMPLETE'if len(rows)==len(tags)else'TIME_LIMIT',zero_prefix_note='At0% no prefix phase: twice the frozen chronological sweeps, decided before any graded output.'))
 clock('stage2a_checkpoint',calls=len(rows));print('STAGE2A',len(rows),flush=True)

def pilot():
 assert read(R/'STAGE2A.json')['status']=='COMPLETE';clock('stage2b_before')
 # Preserve the warm-only sealed outputs before full calls reuse the same
 # frozen inputs. Full calls have distinct output tags and identical seeds.
 tags=[]
 for lang in ('fi','en'):
  for seed in (1309001,1309002):
   for arm in ('NONE','TRUE'):
    src=f'{lang}_25_{arm}_{seed}';tag=src+'_full'
    write(G/'inputs'/(tag+'.json'),read(G/'inputs'/(src+'.json')));write(G/'answers'/(tag+'.json'),read(G/'answers'/(src+'.json')));tags.append(tag)
 rows=run_tags(tags)
 lifts={lang:cell_lift(rows,lang)for lang in ('fi','en')if sum(r['language']==lang for r in rows)==4}
 dump('STAGE2B',dict(rows=rows,lift=lifts,status='COMPLETE'if len(rows)==8 else'TIME_LIMIT'));clock('stage2b_checkpoint',lift=lifts);print('STAGE2B',lifts,flush=True)

def extension():
 s=read(R/'STAGE2B.json');clock('stage3_before');lifted=[lang for lang,v in s['lift'].items()if v];rows=[];structural={};lowest={}
 if not lifted:dump('STAGE3',dict(status='NOT_RUN_NO_LIFT',rows=[],structural={}));return
 tags=[]
 for lang in lifted:
  for seed in (1309001,1309002):
   src=f'{lang}_25_SHUFFLED_{seed}';tag=src+'_full';write(G/'inputs'/(tag+'.json'),read(G/'inputs'/(src+'.json')));write(G/'answers'/(tag+'.json'),read(G/'answers'/(src+'.json')));tags.append(tag)
 rows+=run_tags(tags)
 for lang in lifted:
  if sum(r['language']==lang for r in rows)==2:structural[lang]=cell_lift(s['rows']+rows,lang,'SHUFFLED')
 alive=lifted[:]
 for lang in lifted:
  if any(r['language']==lang and r['arm']=='TRUE'and r['success']for r in s['rows']):lowest[lang]=.25
 for frac in (.1,0):
  if not alive or(R/'TIME_LIMIT.json').exists():break
  tags=[f'{lang}_{int(frac*100)}_TRUE_{seed}_full'for lang in alive for seed in (1309001,1309002)]
  for tag in tags:
   src=tag[:-5];write(G/'inputs'/(tag+'.json'),read(G/'inputs'/(src+'.json')));write(G/'answers'/(tag+'.json'),read(G/'answers'/(src+'.json')))
  rr=run_tags(tags);rows+=rr
  alive=[lang for lang in alive if any(r['language']==lang and r['success']for r in rr)]
  for lang in alive:lowest[lang]=frac
  dump('STAGE3_RUNG_'+str(int(frac*100)),dict(rows=rr,lowest=lowest))
 if not(R/'TIME_LIMIT.json').exists():
  shutil.copyfile(OLD/'SOURCES.json',R/'SOURCES.json');tags=[]
  for lang,frac in lowest.items():
   for seed in (1309001,1309002):
    src=f'{lang}_{int(frac*100)}_DETECTED_{seed}';tag=src+'_full';write(G/'inputs'/(tag+'.json'),read(G/'inputs'/(src+'.json')));write(G/'answers'/(tag+'.json'),read(G/'answers'/(src+'.json')));tags.append(tag)
   tag=f'null_{lang}_{int(frac*100)}';p=make(tag,29,lang,1309020000+(lang=='fi'),kind='shuffled',fraction=frac)
   p.update(ties=read(G/'ties/TRUE.json')['groups'],arm='TRUE_NULL',fraction=frac,seed=1309001);write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
  dump('STAGE3_FINAL_FREEZE',dict(utc=utc(),inputs=[pin(G/'inputs'/(t+'.json'))for t in tags]));rows+=run_tags(tags)
 dump('STAGE3',dict(status='TIME_LIMIT'if(R/'TIME_LIMIT.json').exists()else'COMPLETE',rows=rows,structural=structural,lowest_TRUE=lowest));clock('stage3_checkpoint')

if __name__=='__main__':
 if sys.argv[1]=='warm':warm_only()
 elif sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='extension':extension()
