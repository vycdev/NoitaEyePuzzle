"""Frozen bilingual form-menu cap ladder; all solver inputs are synthetic."""
from cj1220_runtime import *
from cj1220_model import config,draw,encode,replay,legal,result_key,check
from cj1220_sources import source_packet
from cj1220_prefilter import prefilter

# Final BANK1193 law, including its conservative repeated-history condition.
defs(ROOT/'scripts/m104_1193_bank.py',{'errors','history_collisions','segment_shuffle'},globals())

def freeze():
 # Supplement changes only the cap ladder. Seeds, plants, decoys, decoder,
 # carry-forward, source and success rules remain those pushed in 1218.
 clock('stage1_freeze_write')
 original=ROOT/'results/cribjob_1218_20261109/PILOT_FREEZE1218.json'
 f=read(original);f['cap_ladder']=[120,300,600,1200]
 f['start_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
 f['supplement']=dict(original=pin(original),change='Add a fourth 1200second rung only. Same plants, decoys and success rule. This run supersedes all NOT_RUN1218 rungs; those administrative records remain preserved.',storage='Copied cj1220 modules change import/storage paths only; original functions and model unchanged. Sources read directly from the preserved SOURCES1218 paths. Original seeds are unchanged.',stage_budget='Original5400secondbudget retained within the new at-most6000secondStage1 allocation.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('cj1220_*.py'))])
 write(R/'PILOT_FREEZE1220.json',f)
 checkpoint('stage1 PILOT_FREEZE1220 adds1200s rung before any plant')

def build():
 assert (R/'PILOT_FREEZE1220.json').exists()
 if (R/'PILOT_INPUT_SEAL1220.json').exists():return read(G/'inputs/pilot_specs.json')
 cfg=config(6);bank=[json.loads(s)for s in (ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl').read_text().splitlines()];specs=[];packets=[]
 for i,seed in enumerate(range(1218500000,1218500004)):
  lang='EN'if i%2==0 else'FI';pt,prov=source_packet(lang,seed)
  candidates=[(j,e)for j,e in enumerate(bank)if (e['persona']=='LETTER')==(lang=='FI')]
  index,e=random.Random(seed+50000).choice(candidates);opening=e['letters']
  assert not errors(opening) and not history_collisions(opening)
  for row,s in zip(pt,opening):row[:12]=[ABC.index(c)for c in s]
  assert all(next(t for t,(a,b)in enumerate(zip(pt[u],pt[v]))if a!=b)==k for u,v,k in TREE)
  assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
  key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
  ap=G/f'answers/plant{i}.json';write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang,bank_index=index,entry_id=e['id']))
  entries=[dict(id='TRUE',letters=opening)]
  for j in range(3):
   dseed=1218550000+100*i+j;ss,tries=segment_shuffle(opening,dseed);entries.append(dict(id=f'D{j}',letters=ss,seed=dseed,tries=tries))
  for j,entry in enumerate(entries):
   start=time.monotonic();f=prefilter(ct,[[ABC.index(c)for c in s]for s in entry['letters']]);seconds=time.monotonic()-start
   if j==0:assert f['status']=='SURVIVES'
   specs.append(dict(plant=i,entry_index=j,entry=entry,config=cfg,ct=ct,crib=fullcrib(entry['letters']),filter=f,prefilter_seconds=seconds))
  packets.append(dict(plant=i,language=lang,bank_index=index,entry_id=e['id'],answer=pin(ap),all_decoys_exact_body_bags=all(all(collections.Counter(x)==collections.Counter(y)for x,y in zip(opening,v['letters']))for v in entries[1:])))
 write(G/'inputs/pilot_specs.json',specs);write(R/'PILOT_INPUT_SEAL1220.json',dict(packets=packets,specs=pin(G/'inputs/pilot_specs.json'),entries=16,true=4,decoy=12,prefilter_rejections=sum(s['filter']['status']=='UNSAT'for s in specs),prefilter_seconds=sum(s['prefilter_seconds']for s in specs)))
 return specs

def grade(specs,outs):
 from cj1220_readability import score
 grades=[];true=[];decoys=[]
 for n,(s,o)in enumerate(zip(specs,outs)):
  if o is None:grades.append(dict(index=n,status='UNRUN'));continue
  check(o,s['config'],s['ct']);a=read(G/f'answers/plant{s["plant"]}.json');status=o['status'];equiv=False;correct=None;readable=False
  if status=='SAT':
   correct=sum(x==y for r,q in zip(o['plaintext'],a['plaintext'])for x,y in zip(r,q));equiv=legal(s['config'],result_key(o),o['sigma'])and replay(s['config'],result_key(o),o['sigma'],o['plaintext'])==a['ciphertext']and replay(s['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];readable=bool(score(o['plaintext'])['accepted_v3'])
  success=correct is not None and correct>=1007 and equiv
  g=dict(index=n,plant=s['plant'],which=s['entry']['id'],status=status,seconds=o.get('seconds',o.get('wall_seconds',s['prefilter_seconds'])),wall_seconds=o.get('wall_seconds',s['prefilter_seconds']),correct=correct,equivalence_certified=equiv,success=success,readable=readable,output=o.get('output'),resource=o.get('resource'),prefilter=s['filter']['status'])
  grades.append(g)
  if s['entry_index']==0:true.append(g)
  else:decoys.append(g|dict(qualifying=equiv and (success or readable)))
 return dict(rows=grades,true=true,decoys=decoys,true_success=sum(v['success']for v in true),decoy_qualifying=sum(v['qualifying']for v in decoys),decoy_statuses=dict(collections.Counter(v['status']for v in decoys)),failed_control=any(v['status']=='UNSAT'for v in true))

def main():
 if not (R/'PILOT_FREEZE1220.json').exists():freeze()
 if '--freeze-only' in sys.argv:return
 guard('stage2_before_synthetic_preparation')
 from cj1220_readability import prepare
 for bid in (11,84):
  src=ROOT/f'generated/m104_1193/books/TRAIN{bid}.txt'
  if not src.exists():src=ROOT/f'generated/cb1183/books/TRAIN{bid}.txt'
  assert src.exists();(G/f'books/TRAIN{bid}.txt').write_bytes(src.read_bytes())
 prepare()
 f=read(R/'PILOT_FREEZE1220.json');end=dt.datetime.fromisoformat(f['start_utc'])+dt.timedelta(seconds=5400)
 specs=build();statepath=G/'pilot_state.json';state=read(statepath)if statepath.exists()else dict(outs=[None]*16,rungs=[],next_rung=0)
 workers=int(os.environ.get('CJ1220_WORKERS','2'));assert 1<=workers<=2
 for cap in f['cap_ladder'][state['next_rung']:]:
  clock('pilot_rung_begin',rung=cap);outs=state['outs'];todo=[]
  for n,s in enumerate(specs):
   if outs[n]is not None and outs[n]['status']!='CAPPED':continue
   if s['filter']['status']=='UNSAT':outs[n]=dict(status='UNSAT',source='prefilter',seconds=s['prefilter_seconds'])
   else:todo.append(n)
  active={};unrun=[];rungstart=time.monotonic();lastdisk=time.monotonic();stage_exhausted=False
  def preflight(tag,outer):
   guard('pilot_child_before',outer,reserve=1200)
   assert (end-dt.datetime.now(dt.timezone.utc)).total_seconds()>outer+3,'PILOT_STAGE_BUDGET'
  try:
   while todo or active:
    while todo and len(active)<workers:
     n=todo[0]
     if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+8:
      stage_exhausted=True;unrun=todo[:];todo.clear();break
     todo.pop(0);tag=f'pilot_{n:02d}_{cap}';s=specs[n];active[n]=Native(dict(config=s['config'],ct=s['ct'],crib=s['crib']),cap,tag,preflight=preflight)
    for n,c in list(active.items()):
     if c.poll():
      outs[n]=c.output;del active[n];state['outs']=outs;write(statepath,state)
      with(R/'CHILDREN1220.jsonl').open('a')as fp:fp.write(json.dumps(c.resource)+'\n')
      print(json.dumps(dict(event='pilot_call_done',index=n,cap=cap,status=outs[n]['status'],seconds=outs[n].get('seconds'),wall_seconds=outs[n]['wall_seconds'])),flush=True)
    if time.monotonic()-lastdisk>=600:
     guard('pilot_ten_minute_disk');lastdisk=time.monotonic()
    if active:time.sleep(.5)
  finally:
   for c in active.values():c.stop()
  seal=G/f'outputs/rung_{cap}_seal.json';write(seal,outs);write(R/f'PILOT_OUTPUT_SEAL1220_{cap}.json',dict(outputs=pin(seal),before_answers=True,unrun_at_this_rung=unrun,complete=not stage_exhausted))
  g=grade(specs,outs);powered=not stage_exhausted and not g['failed_control']and g['true_success']>=3 and g['decoy_qualifying']==0
  rung=dict(cap_seconds=cap,status='POWERED'if powered else'PILOT_INCOMPLETE1220'if stage_exhausted else'MENU_UNPOWERED1220',elapsed_seconds=time.monotonic()-rungstart,calls_run=sum(1 for n in range(16)if (G/f'logs/pilot_{n:02d}_{cap}.resource.json').exists()),unrun_at_this_rung=unrun,**g)
  state['rungs'].append(rung);state['next_rung']+=1;write(statepath,state);write(R/f'PILOT_RUNG1220_{cap}.json',rung);write(R/'PILOT1220.json',dict(status='POWERED'if powered else'MENU_UNPOWERED1220',powered_cap=cap if powered else None,rungs=state['rungs'],elapsed_seconds=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(f['start_utc'])).total_seconds(),decoy_caps_are_UNKNOWN=True,Eye_bytes_read=False))
  clock('pilot_rung_complete',rung=cap,status=rung['status'],true_success=g['true_success'],decoy_qualifying=g['decoy_qualifying']);checkpoint(f'stage2 sealed{cap}s pilot rung {rung["status"]}')
  if powered or stage_exhausted or g['failed_control']:break
 clock('stage2_complete');checkpoint('stage2 pilot final verdict')
if __name__=='__main__':main()
