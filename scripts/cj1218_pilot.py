"""Frozen bilingual form-menu cap ladder; all solver inputs are synthetic."""
from cj1218_runtime import *
from cj1218_model import config,draw,encode,replay,legal,result_key,check
from cj1218_sources import source_packet
from cj1218_prefilter import prefilter

# Final BANK1193 law, including its conservative repeated-history condition.
defs(ROOT/'scripts/m104_1193_bank.py',{'errors','history_collisions','segment_shuffle'},globals())

def freeze():
 # Writing this compact protocol launches no numerical child and reads no answer.
 clock('stage2_freeze_write')
 f=dict(start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),stage_budget_seconds=5400,cap_ladder=[120,300,600],workers=2,threads_per_child=1,memory_bytes=6*1024**3,model=config(6),model_code=pin(ROOT/'scripts/cj1218_model.py'),engine=pin(ROOT/'generated/cd1186/cd1186_solver'),gate=pin(ROOT/'results/coldecay_1186_20261108/GATE_FREEZE1186.json'),owner_gate=pin(ROOT/'results/coldecay_1186_20261108/OWNER_GATE1186.json'),bank=pin(ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl'),decoys=pin(ROOT/'results/marathon104_1193_20261108/DECOYS1193.jsonl'),sources=pin(R/'SOURCES1218.json'),reservations=pin(R/'RESERVATIONS1218.json'),seeds=list(range(1218500000,1218500004)),decoy_seeds=[[1218550000+100*i+j for j in range(3)]for i in range(4)],construction='1193 segmented word-boundary bodies, exact tree/mask/copied cores from fresh books. As requested for this form-menu pilot, replace first12 in every body by a fresh-seed uniform BANK1193 entry: LETTER for Finnish, non-LETTER for English. Full key newly drawn under frozen1186M1-6law. Exactly3decoys per plant from finalBANK1193 segment_shuffle/errors/history_collisions. This adds literal BANK form openings to1193 power source; the historical1193pilot used its original natural C12 strings and pre-correction shuffle.',call_order='plant0 EN,1 FI,2 EN,3 FI; true then three paireddecoys; at most2nativechildren; no truth/sigma/key provided to solver',carry_rule='At higher cap rerun only CAPPED; completed SAT/UNSAT carry unchanged. Rung complete only when every scheduled call returned. Stop at firstPOWERED.',success_rule='At least3of4trueentries return legal exact9bodyreencryption and>=1007of1027correct; planted and alternative exact witnesses certify every residual. No decoy qualifies: exactSAT plus either same98%equivalence rule or frozenA27v3 acceptance. Decoy caps remainUNKNOWN, not rejections; report their count. UNSAT on a legal true plant is FAILED_CONTROL.',readability_rule=RULE,sealing='Seal every16entryrung output set before loading any answer file or grading correctness; singleexecutor procedural separation, not independent or OS-enforced blindness.',budget_rule='Check stage and step clock and5GiB floor before every nativechild; do not launch a full cap that would exceed5400s or1200sstepcloseoutreserve; uncompleted rung=PILOT_INCOMPLETE1218, notPOWERED.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('cj1218_*.py'))])
 write(R/'PILOT_FREEZE1218.json',f);checkpoint('stage2 freeze120300600s bilingual form-menu pilot before fresh plants')

def build():
 assert (R/'PILOT_FREEZE1218.json').exists()
 if (R/'PILOT_INPUT_SEAL1218.json').exists():return read(G/'inputs/pilot_specs.json')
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
 write(G/'inputs/pilot_specs.json',specs);write(R/'PILOT_INPUT_SEAL1218.json',dict(packets=packets,specs=pin(G/'inputs/pilot_specs.json'),entries=16,true=4,decoy=12,prefilter_rejections=sum(s['filter']['status']=='UNSAT'for s in specs),prefilter_seconds=sum(s['prefilter_seconds']for s in specs)))
 return specs

def grade(specs,outs):
 from cj1218_readability import score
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
 if not (R/'PILOT_FREEZE1218.json').exists():freeze()
 if '--freeze-only' in sys.argv:return
 guard('stage2_before_synthetic_preparation')
 from cj1218_readability import prepare
 for bid in (11,84):
  src=ROOT/f'generated/m104_1193/books/TRAIN{bid}.txt'
  if not src.exists():src=ROOT/f'generated/cb1183/books/TRAIN{bid}.txt'
  assert src.exists();(G/f'books/TRAIN{bid}.txt').write_bytes(src.read_bytes())
 prepare()
 f=read(R/'PILOT_FREEZE1218.json');end=dt.datetime.fromisoformat(f['start_utc'])+dt.timedelta(seconds=5400)
 specs=build();statepath=G/'pilot_state.json';state=read(statepath)if statepath.exists()else dict(outs=[None]*16,rungs=[],next_rung=0)
 workers=int(os.environ.get('CJ1218_WORKERS','2'));assert 1<=workers<=2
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
      with(R/'CHILDREN1218.jsonl').open('a')as fp:fp.write(json.dumps(c.resource)+'\n')
      print(json.dumps(dict(event='pilot_call_done',index=n,cap=cap,status=outs[n]['status'],seconds=outs[n].get('seconds'),wall_seconds=outs[n]['wall_seconds'])),flush=True)
    if time.monotonic()-lastdisk>=600:
     guard('pilot_ten_minute_disk');lastdisk=time.monotonic()
    if active:time.sleep(.5)
  finally:
   for c in active.values():c.stop()
  seal=G/f'outputs/rung_{cap}_seal.json';write(seal,outs);write(R/f'PILOT_OUTPUT_SEAL1218_{cap}.json',dict(outputs=pin(seal),before_answers=True,unrun_at_this_rung=unrun,complete=not stage_exhausted))
  g=grade(specs,outs);powered=not stage_exhausted and not g['failed_control']and g['true_success']>=3 and g['decoy_qualifying']==0
  rung=dict(cap_seconds=cap,status='POWERED'if powered else'PILOT_INCOMPLETE1218'if stage_exhausted else'MENU_UNPOWERED1218',elapsed_seconds=time.monotonic()-rungstart,calls_run=sum(1 for n in range(16)if (G/f'logs/pilot_{n:02d}_{cap}.resource.json').exists()),unrun_at_this_rung=unrun,**g)
  state['rungs'].append(rung);state['next_rung']+=1;write(statepath,state);write(R/f'PILOT_RUNG1218_{cap}.json',rung);write(R/'PILOT1218.json',dict(status='POWERED'if powered else'MENU_UNPOWERED1218',powered_cap=cap if powered else None,rungs=state['rungs'],elapsed_seconds=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(f['start_utc'])).total_seconds(),decoy_caps_are_UNKNOWN=True,Eye_bytes_read=False))
  clock('pilot_rung_complete',rung=cap,status=rung['status'],true_success=g['true_success'],decoy_qualifying=g['decoy_qualifying']);checkpoint(f'stage2 sealed{cap}s pilot rung {rung["status"]}')
  if powered or stage_exhausted or g['failed_control']:break
 clock('stage2_complete');checkpoint('stage2 pilot final verdict')
if __name__=='__main__':main()
