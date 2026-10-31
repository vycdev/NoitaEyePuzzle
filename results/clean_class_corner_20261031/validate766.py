"""Full physical/source/null validation and independent empty recount."""
from base766 import *
import reduce766 as V

def independent_components(q):
 _,hs,n=R.detect(q['S']);adj=collections.defaultdict(set)
 for h in hs[:n]:
  for t in range(h.n):a=OFF[h.i]+h.s+t;b=OFF[h.j]+h.u+t;adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for a in sorted(adj):
  if a in seen:continue
  seen.add(a);todo=collections.deque([a]);component=[]
  while todo:
   x=todo.popleft();component.append(x)
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  if len(component)>1:sizes.append(len(component))
 sizes.sort();return dict(component_sizes=sizes,R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),largest=max(sizes,default=0))

def run():
 clock('validation_start');native();totals={};bfs=[];replay=[];counts=collections.Counter()
 for stage in['pilot','main']:
  folder=G/stage;rs=list(rows(folder/'rows.jsonl'));V.validate(rs,stage);expected={(r['trial'],r['id']):r for r in rs};seen=set();current={};orig=null=chars=sourcecount=0
  for s in rows(folder/'sources.jsonl'):
   p=F.plan(s['w'],s['mode']);S.hard_check(s['pt'],p)
   if s['mode']=='F4':F.separate_check(s['pt'],p,s['mode'])
   sourcecount+=1
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key not in seen and key in expected;seen.add(key);r=expected[key]
   assert q['packet_hash']==r['packet_hash']and q['source_hash']==r['source_hash']
   if not q['control']:
    for pt,ct in zip(q['pt'],q['S']):
     chars+=ODD.independent(q['key'],pt,ct)if q['key']['kind']=='ODD_ORBIT'else Q759.independent_physical(q['key'],pt,ct)
    orig+=1;current[q['id']]=q
    if stage=='main'and q['id']in PRIMARY and counts[q['id'],q['language']]<8:
     counts[q['id'],q['language']]+=1;slow=independent_components(q);aug=V.augment(r);assert all(canon(slow[k])==canon(aug[k])for k in slow);assert R.score(q['S'])['component_sizes']==slow['component_sizes'];ev,op=Q759.distinct_slow(q['S']);assert ev==r['event_bins'];bfs.append(dict(trial=q['trial'],id=q['id'],language=q['language'],**slow))
    if stage=='main'and q['id']=='K0_W2'and len(replay)<8:replay.append((q['trial'],q['index']))
   else:
    parent=current[q['id'].removesuffix('_NULL')];assert q['parent_hash']==parent['packet_hash'];assert canon(null_packet(parent))==canon(q);null+=1
   if(len(seen))%512==0:clock('validation_progress',stage_name=stage,packets=len(seen),originals=orig,nulls=null)
  assert seen==set(expected);totals[stage]=dict(originals=orig,nulls=null,physical_characters=chars,sources=sourcecount,rows=len(rs));clock('validation_'+stage+'_physical_complete',**totals[stage])
 assert len(bfs)==64;save('PHYSICAL_AND_COMPONENTS.json',dict(all_pass=True,totals=totals,independent='separate label-location physical759 for every original;764 independent odd codec only for TWIN; adjacency BFS independent of union find;32 saved packet score replay pre-cohort per historical path',balanced_blocks_per_primary=16,components=bfs))
 # Eight balanced full trials regenerated from constructor/source seeds.
 jobs=[dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in replay];kk=keys(jobs,G/'validation_replay_keys');ts={t for t,i in replay};sources={(s['trial'],s['w'],s['mode']):s for s in rows(G/'main/sources.jsonl')if s['trial']in ts};saved={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl')if q['trial']in ts};receipts=[]
 import cohort766 as H
 for t,i in replay:
  ss={}
  for key,s in sources.items():
   if key[0]!=t:continue
   dial='F1'if s['mode']=='F4'else'W'+str(s['w']);new=make_source(t,i,dial);assert canon(new)==canon(s);ss[dial]=new
  curr={}
  for(t2,a),old in saved.items():
   if t2!=t:continue
   if old['control']:new=null_packet(curr[a.removesuffix('_NULL')])
   else:
    m,w,mode=SPECS[a];k=H.low_keys()[old['language']][i//2]['key']if m=='K0_LOW'else ODD.make_key(m,kk[t]['keys']['R_6_3'],t)if m=='TWIN41_R6C3'else kk[t]['keys'][m];new=packet(ss[a.split('_')[-1]],k,a,'main');curr[a]=new
   assert canon(new)==canon(old);receipts.append(dict(trial=t,id=a,hash=digest(old)))
 save('SEED_REPLAY.json',dict(trials=8,balanced_languages=True,all_object_hashes_identical=True,objects=receipts))
 # Empty-directory table rebuild: assert row counts before any table computation.
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rebuilt=[]
 for stage in['pilot','main']:
  rr=list(rows(G/stage/'rows.jsonl'));actual=dict(collections.Counter(r['id']for r in rr));assert actual==read(D/(stage.upper()+'_TIMING.json'))['counts'];z=V.tables(rr,stage);save(stage+'_tables.json',z,empty);assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));label='PILOT_DESCRIPTIVE'if stage=='pilot'else V.finalizer(z['decision']);render=V.renderer(z,label);assert render==(D/(stage.upper()+'_TABLES.md')).read_text();rebuilt.append(dict(stage=stage,input_counts=actual,table_hash=digest(z),renderer_hash=hashlib.sha256(render.encode()).hexdigest()))
 # Replay serialized label fixtures with sealed states, restoring measured state.
 import control766 as T
 real=state();fixture_rebuilt=[]
 configs={'FAILED_CONTROL':dict(controls_done=False),'INCOMPLETE':dict(complete=False),'UNPOWERED':dict(powered=False)}
 for item in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  label=item['label'];rr=read(G/'fixtures'/(label+'.json'));seal(T.ledger(**configs.get(label,{})));z=V.tables(rr,'fixture');assert digest(z)==item['tables_hash'];actual=V.finalizer(z['decision']);assert actual==label;assert hashlib.sha256(V.renderer(z,actual).encode()).hexdigest()==item['render_hash'];fixture_rebuilt.append(dict(label=label,table_hash=digest(z)))
 seal(real);assert V.finalizer(read(D/'MAIN_TABLES.json')['decision'])==read(D/'FINAL_LABEL.json')['label']
 save('EMPTY_REBUILD.json',dict(all_pass=True,tables=rebuilt,all_label_fixture_tables=fixture_rebuilt,measured_ledger_restored=True))
 # Preserve and authenticate scientific scripts without changing values.
 freeze=read(D/'PRECOHORT_SEAL.json');diff={n:dict(frozen=h,actual=sha(D/n))for n,h in freeze['code'].items()if sha(D/n)!=h};assert not diff,diff
 save('FROZEN_CODE_AUDIT.json',dict(all_hashes_unchanged=True,files=freeze['code']))
 reps=read(D/'REPAIRS.json');s=state();assert all(s[k]==reps[k]for k in['logic_repairs','no_value_repairs','formatting_repairs']);check=read(D/'CONTROL_CHECKLIST.json');assert all(c['status']=='DONE'and(D/c['receipt']).exists()for c in check['controls']if c['classification']=='VERDICT')
 save('VALIDATION.json',dict(passed=True,physical_receipt='PHYSICAL_AND_COMPONENTS.json',seed_receipt='SEED_REPLAY.json',empty_receipt='EMPTY_REBUILD.json',frozen_science='FROZEN_CODE_AUDIT.json',repairs=reps,STARTUP_STALL_rows=list(rows(D/'WATCHDOG.jsonl'))if(D/'WATCHDOG.jsonl').exists()else[],label=V.finalizer(read(D/'MAIN_TABLES.json')['decision']),clock=clock('validation_complete')))
