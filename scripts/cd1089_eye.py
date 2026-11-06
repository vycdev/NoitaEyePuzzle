"""One frozen opening-menu run per freshly gated parity-deck recipe."""
from cd1089_menus import *
from cd1089_solver import solve

def locate_exact(relative):
 paths=[ROOT/relative,ROOT.with_name('NoitaEyePuzzle')/relative]
 return next((p for p in paths if p.exists()),None)

def frozen_nulls():
 # Freezing a deterministic child binds it before materializing its parent.
 # There is no outcome-dependent null choice, redraw, or seed replacement.
 kernel=pin(ROOT/'scripts/m86_1084_nulls.py');detector=pin(ROOT/'scripts/rt1065_native.cpp');rows=[]
 for j in range(4):
  spec=dict(i=j,seed=1089400000+j,parent_sha256=PACKET_SHA,kernel=kernel,detector=detector,detector_binary=pin(G/'independent.dylib'),max_attempts=10000,truth=None)
  rows.append(dict(**spec,construction_sha256=hashlib.sha256(canon(spec).encode()).hexdigest()))
 return dict(nulls=rows,law=kernel,commitment='Four fresh1089seeded strict1084nulls are frozen as deterministic constructions of the fixed933packet SHA. Parent hash, source/binary hashes and seed uniquely determine each child or a frozen generation failure. No Eye or null packet bytes are accessed here. Child byte hashes are sealed after parent materialization and before any fitted call; no outcome conditioning or replacement is allowed.')

def prepare():
 clock('stage3_freeze_before');ladder=read(R/'LADDER1089.json');gated=ladder['gated'];assert gated and ladder.get('gate_phase')=='freshgate','Original gates are nonfresh diagnostics, not authorization'
 assert not(R/'EYE_ACCESS1089.json').exists()
 nullmeta=frozen_nulls();books=sources(5,'decoy');projections=read(R/'MENU_PROJECTIONS1089.json')['rows'];rows=[]
 remaining=max(0,10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-180)
 budget=min(3600,remaining*2/max(1,len(gated)))
 for name in gated:
  state=read(R/f'STATUS_{name}1089.json');assert state.get('gate_phase')=='freshgate';rung=state['rung'];menu=projections[rung];dp=decoys(SHAPES[rung],menu['entries'],books,f'rung{rung}');price=read(R/f'REFUTATION_{name}1089.json')['p95_seconds']
  prefix=min(menu['entries'],max(1,int(max(0,budget-300)/(10*price))))
  rows.append(dict(recipe=name,rung=rung,shape=SHAPES[rung],real=menu['menu'],decoy=dp,menu_entries=menu['entries'],prefix_entries=prefix,unsubmitted_remainder=menu['entries']-prefix,p95_seconds=price,calls_per_entry=10,worker_seconds_budget=budget,gate=state['gate']))
 freeze=dict(before_Eye_or_null_packet_access=True,recipes=rows,nulls=nullmeta,scorer=pin(R/'SCORER1089.json'),decoder=pin(R/'DECODER_QUALIFICATION1089.json'),packet_sha256=PACKET_SHA,cap_seconds=300,workers=2,threads_per_worker=1,order='Entry index ascending. For each entry: four real-menu null calls, four decoy-menu null calls, real parent, decoy parent. Full legal witness texts are printed and sealed before continuation. A task-owned STOP_REVIEW marker makes all workers finish their current call and stop before another; only a same-menu resume after full-text review is allowed. No menu or settings are changed after access.',prefix='Frozen first-occurrence order from MENU_PROJECTIONS1089. Remaining entries are REQUEST_DRAFT_1089_READY, unsubmitted. Each recipe stops at its worker-seconds budget or Stage3 deadline; any interrupted prefix is reported literally.',A27_v3='report-only; no language objective or legality pruning; any substantive readable Eye continuation stops every search.',known_information='All nine published lengths, opening tree/mask and relabelled passages are already public; no fresh held-out structural prediction is claimed.')
 write(R/'EYE_FREEZE1089.json',freeze);clock('stage3_freeze_complete',gated=gated);checkpoint('freeze Eye menus four deterministic fresh nulls decoys order and caps before access')

def load_eye():
 # This function is never called by Stages0–2 or by pre-access preparation.
 candidates=['generated/fs1076/inputs/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for rel in candidates:
  p=locate_exact(rel)
  if p is not None:
   assert sha(p)==PACKET_SHA;return read(p)['ciphertext'],dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
 raw=ROOT/'data/derived/messages.json';x=read(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:]for n in names];p=G/'inputs/canonical933.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA;return ct,pin(p)

def access():
 clock('stage3_access_before');f=read(R/'EYE_FREEZE1089.json');assert not(R/'EYE_ACCESS1089.json').exists()
 # Verify the entire scientific freeze is on origin before any packet bytes.
 subprocess.run(['git','fetch','origin','main'],check=True)
 frozen=subprocess.check_output(['git','show','origin/main:'+str((R/'EYE_FREEZE1089.json').relative_to(ROOT))]);assert hashlib.sha256(frozen).hexdigest()==sha(R/'EYE_FREEZE1089.json')
 ct,source=load_eye();ep=G/'inputs/EYE1089.json';write(ep,dict(ciphertext=ct));nulls=[]
 for j,row in enumerate(f['nulls']['nulls']):
  assert sha(ROOT/row['kernel']['path'])==row['kernel']['sha256']and sha(ROOT/row['detector']['path'])==row['detector']['sha256']and sha(ROOT/row['detector_binary']['path'])==row['detector_binary']['sha256']
  dest=G/f'inputs/EYE_NULL1089_{j}.json';child,cert=make_null(recipe(f['recipes'][0]['recipe']),ct,row['seed'],truth=None);write(dest,dict(ciphertext=child));cp=R/f'EYE_NULLCERT{j}_1089.json';write(cp,cert);nulls.append(pin(dest))
 write(R/'EYE_ACCESS1089.json',dict(source=source,packet=pin(ep),nulls=nulls,menus_frozen_and_pushed_before_access=True,parent_calls=0))
 checkpoint('seal the four precommitted deterministic strict null bytes before any fitted call')

def run_recipe(name):
 tick=time.monotonic();clock('stage3_recipe_before',recipe=name);f=read(R/'EYE_FREEZE1089.json');r=next(r for r in f['recipes']if r['recipe']==name);a=read(R/'EYE_ACCESS1089.json');ct=read(ROOT/a['packet']['path'])['ciphertext'];nulls=[read(ROOT/p['path'])['ciphertext']for p in a['nulls']];real=read(ROOT/r['real']['path']);decoy=read(ROOT/r['decoy']['path']);m=recipe(name);result=R/f'EYE_{name}1089.json';stream=G/f'eye_{name}_calls.jsonl'
 calls=[json.loads(line)for line in stream.read_text().splitlines()]if stream.exists()else[];done={(q['entry'],q['kind'])for q in calls};charged=sum(q['call']['seconds']for q in calls);prior_worker=read(result).get('worker_seconds',charged)if result.exists()else charged
 def worker_cost():return prior_worker+time.monotonic()-tick
 def persist(stop,**extra):
  kinds={}
  for q in calls:
   z=kinds.setdefault(q['kind'],dict(calls=0,empty=0,capped=0,legal=0));c=q['call'];z['calls']+=1;z['empty']+=c['status']=='COMPLETE'and c['classes']==0;z['capped']+=c['status']=='UNRESOLVED_TIME';z['legal']+=c['classes']
  write(result,dict(recipe=name,stream=pin(stream)if stream.exists()else None,calls_count=len(calls),kinds=kinds,charged_seconds=charged,worker_seconds=worker_cost(),stop=stop,prefix_entries=r['prefix_entries'],**extra))
 for i in range(r['prefix_entries']):
  jobs=[(f'real_null{j}',child,real[i]['crib'])for j,child in enumerate(nulls)]+[(f'decoy_null{j}',child,decoy[i]['crib'])for j,child in enumerate(nulls)]+[('real',ct,real[i]['crib']),('decoy',ct,decoy[i]['crib'])]
  for kind,packet,crib in jobs:
   if(i,kind)in done:continue
   if (G/'STOP_REVIEW1089.json').exists():persist('PAUSED_FOR_LEGAL_CLASS_REVIEW');return
   if worker_cost()+301>r['worker_seconds_budget']or(dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10500:
    persist('FROZEN_BUDGET');return
   o,c=solve(m,packet,f'eye_{name}_{i}_{kind}',cap=300,crib=crib);charged+=o['seconds'];q=dict(entry=i,kind=kind,call=c);calls.append(q)
   with stream.open('a')as out:out.write(canon(q)+'\n')
   if o['witnesses']:
    write(G/'STOP_REVIEW1089.json',dict(recipe=name,entry=i,kind=kind,call=c));rendered=[[''.join(ABC[v]for v in row)for row in w['text']]for w in o['witnesses']];print('LEGAL_CLASS_FULL_TEXT',name,i,kind,canon(rendered),flush=True);persist('LEGAL_CLASS_REVIEW',text=rendered);return
  persist('RUNNING')
 persist('FROZEN_PREFIX_COMPLETE')

if __name__=='__main__':
 if sys.argv[1]=='recipe':run_recipe(sys.argv[2])
 else:globals()[sys.argv[1]]()
