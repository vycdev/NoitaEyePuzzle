print('777_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
def slow_recount(q,lib):
 out=(C.c_int*(4096*6))();n=lib.slow769(R.ints(sum(q['S'],[])),out,4096);assert n>=0;hh=[list(out)[6*i:6*i+6]for i in range(n)];_,fast,nfast=R.detect(q['S']);fh=sorted([[h.i,h.j,h.s,h.t,h.u,h.v]for h in fast[:nfast]]);assert sorted(hh)==fh
 adj=collections.defaultdict(set)
 for i,j,a,b,u,v in hh:
  for k in range(b-a):x=OFF[i]+a+k;y=OFF[j]+u+k;adj[x].add(y);adj[y].add(x)
 seen=set();ss=[]
 for p in adj:
  if p in seen:continue
  todo=[p];seen.add(p);nn=0
  while todo:
   x=todo.pop();nn+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  ss.append(nn)
 hist=[dict(i=i,j=j,start=a,end=b,offset=u-a)for i,j,a,b,u,v in hh];merged=V770.slow_merge(hist);raw=[0]*5
 for i,j in itertools.combinations(range(9),2):
  f=next((t for t,(a,b)in enumerate(zip(q['S'][i],q['S'][j]))if a!=b),min(L[i],L[j]))
  for lag in range(1,65):
   t=f+lag
   if t<min(L[i],L[j])and q['S'][i][t]==q['S'][j][t]:raw[0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4]+=1
 return dict(R=sum(ss),J=len(ss),M=len(merged),M_graph=sum(ss)-len(ss),largest=max(ss,default=0),n5=ss.count(5),bins=raw,component_sizes=sorted(ss),passages=n)
def stage_tables(stage):
 folder=G/stage;rs=list(rows(folder/'rows.jsonl'))
 expected={a:64 for a in BUILT}if stage=='menu'else read(D/(stage.upper()+'_TIMING.json'))['expected'];validate(rs,expected,stage);return rs,expected
def physical(stage,lib):
 folder=G/stage;rs,expected=stage_tables(stage);by={(r['trial'],r['id']):r for r in rs};seen=set();current={};counts=collections.Counter();slow=[];chars=0;orig=nulls=0;sourcecounts=0
 for s in rows(folder/'sources.jsonl'):
  if s.get('settling')==3:
   with context(3):S.hard_check(s['pt'],plan(3))
  else:
   p=F.plan(s['w'],s['mode']);S.hard_check(s['pt'],p)
   if s['mode']=='F4':F.separate_check(s['pt'],p,s['mode'])
  assert no24(s)is None;sourcecounts+=1
 for q in rows(folder/'packets.jsonl'):
  k=q['trial'],q['id'];assert k not in seen and k in by;seen.add(k);r=by[k];assert q['packet_hash']==r['packet_hash']and q['source_hash']==r['source_hash']
  if not q['control']:
   for pt,ct in zip(q['pt'],q['S']):
    assert W.codec(q['key'],pt)==ct and W.codec(q['key'],ct,True)==pt;chars+=B.Q759.independent_physical(q['key'],pt,ct)
   current[q['id']]=q;orig+=1
   if counts[q['id'],q['language']]<8:
    counts[q['id'],q['language']]+=1;z=slow_recount(q,lib)
    for f,v in z.items():assert v==r[f],(stage,k,f,v,r[f])
    evv,op=B.Q759.distinct_slow(q['S']);assert evv==r['event_bins'];slow.append(dict(trial=q['trial'],id=q['id'],language=q['language'],**{f:z[f]for f in ['R','J','M','M_graph','largest','n5','bins']}))
  else:
   parent=current[q['id'].removesuffix('_NULL')];assert q['parent_hash']==parent['packet_hash'];new=B.null_packet(parent);new.update(settling=parent['settling'],back=parent['back'])
   if parent['id']in BUILT:new['fair_plan_hash']=parent['fair_plan_hash']
   assert digest(new)==digest(q),(stage,k);nulls+=1
  if len(seen)%512==0:clock('validation_physical_progress',dataset=stage,rows=len(seen),originals=orig,nulls=nulls)
 assert seen==set(by);assert all(v==8 for v in counts.values())
 return dict(originals=orig,nulls=nulls,characters=chars,sources=sourcecounts,slow_balanced16_per_cell=slow,all_pass=True)
def replay(stage):
 folder=G/stage;selected=[];langct=collections.Counter()
 for s in rows(folder/'sources.jsonl'):
  if s['trial']in {x[0]for x in selected}:continue
  if langct[s['language']]>=4:continue
  selected.append((s['trial'],s['index']));langct[s['language']]+=1
  if len(selected)==8:break
 ts={t for t,i in selected};sources=[s for s in rows(folder/'sources.jsonl')if s['trial']in ts];packets=[q for q in rows(folder/'packets.jsonl')if q['trial']in ts];kk=keys([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in selected],G/('replay_'+stage+'_'+str(min(ts))+'_keys'));ss={};out=[]
 for s in sources:
  if s.get('settling')==3:new,why=source(s['trial'],s['index'],3);assert why is None;dial='BACK3'
  else:dial='F1'if s['mode']=='F4'else'W'+str(s['w']);new=B.make_source(s['trial'],s['index'],dial)
  assert digest(new)==digest(s);ss[s['trial'],dial]=new
 current={}
 for q in packets:
  t,a=q['trial'],q['id']
  if not q['control']:
   dial='BACK3'if a in BUILT else a.split('_')[-1];k=make_key(a,kk[t]['keys']['R_6_3'],t)if a in BUILT else kk[t]['keys']['R_6_3'if a=='R_6_3_W2'else'K0']
   if stage=='menu':new=B.packet(ss[t,dial],k,a,stage);new.update(settling=3,fair_plan_hash=ss[t,dial]['fair_plan_hash'])
   else:new=packet_for(ss[t,dial],k,a,stage)
   current[a]=new
  else:
   parent=current[a.removesuffix('_NULL')];new=B.null_packet(parent);new.update(settling=parent['settling'],back=parent['back'])
   if parent['id']in BUILT:new['fair_plan_hash']=parent['fair_plan_hash']
  assert digest(new)==digest(q),(stage,t,a);out.append(dict(trial=t,id=a,object_hash=digest(q)))
 return dict(trials=8,balanced=True,objects=out)
def rebuild(stage,empty):
 rr,expected=stage_tables(stage)
 if stage=='menu':
  from stage3_777 import summary as menusummary
  z=dict(stage='menu',groups={a+'/'+lang:menusummary([r for r in rr if r['id']==a and(lang=='all'or r['language']==lang)])for a in BUILT for lang in ['all','en','fi']})
 else:z=tables(rr,expected,stage)
 old=read(D/(stage.upper()+'_TABLES.json'));assert canon(z)==canon(old),(stage,'table mismatch');save(stage+'_tables.json',z,empty)
 return dict(stage=stage,input_counts=expected,table_hash=digest(z))
def main():
 clock('validation_before');native();lib=C.CDLL(str(G/'slow777.dylib'));lib.slow769.argtypes=[C.c_void_p,C.c_void_p,C.c_int];stages=['menu','pilot']+(['main']if(G/'main/rows.jsonl').exists()else[]);physical_tables={};replays={};tables_rebuilt=[]
 for stage in stages:physical_tables[stage]=physical(stage,lib);clock('validation_physical_stage_complete',dataset=stage,originals=physical_tables[stage]['originals'],nulls=physical_tables[stage]['nulls'])
 for stage in ['menu',stages[-1]]:replays[stage]=replay(stage);clock('validation_replay_complete',dataset=stage)
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False)
 for stage in stages:tables_rebuilt.append(rebuild(stage,empty))
 old=state();fixture_rebuilt=[]
 for item in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  rr=read(G/'fixtures'/(item['label']+'.json'));assert dict(collections.Counter(r['id']for r in rr))==item['input_counts'];seal(item['state']);z=tables(rr,item['input_counts'],'fixture');label=finalizer(z,'A');render=renderer(z,{'A':label});assert label==item['label']and digest(z)==item['table_hash']and hashlib.sha256(render.encode()).hexdigest()==item['render_hash'];save('fixture_'+label+'.json',z,empty);fixture_rebuilt.append(label)
 seal(old)
 if 'main'in stages:
  measured=read(D/'VERDICT.json')['cells'];z=read(D/'MAIN_TABLES.json');labels={a:finalizer(z,a)for a in measured};assert labels==measured;assert renderer(z,labels)==(D/'MAIN_TABLES.md').read_text()
 assert FAMILY_SEAL==read(D/'FIRST_STAGE5_BLOCK.json')['family_hash']
 frozen=read(D/'FIRST_STAGE5_BLOCK.json');diff={n:dict(frozen=h,current=sha(D/n))for n,h in frozen['code'].items()if sha(D/n)!=h}
 if diff:
  repair=read(D/'SOURCE_ORDER_BOOKKEEPING.json');assert set(diff)=={'campaign777.py'}and repair['passed']and diff['campaign777.py']==dict(frozen=repair['old_campaign_hash'],current=repair['new_campaign_hash']);assert read(D/'PRE_MAIN_SEAL.json')['code']['campaign777.py']==repair['new_campaign_hash']
 save('PHYSICAL_AND_SLOW.json',physical_tables);save('SEED_REPLAY.json',replays);save('EMPTY_REBUILD.json',dict(passed=True,tables=tables_rebuilt,fixture_labels=fixture_rebuilt,input_counts_asserted_first=True));save('FROZEN_CODE_AUDIT.json',dict(passed=True,files=frozen['code'],family_hash=FAMILY_SEAL,authorized_value_preserving_source_order_amendment=diff))
 r=read(D/'REPAIRS.json');assert all(old[k]==r[k]for k in ['logic_repairs','no_value_repairs','formatting_repairs']);save('VALIDATION.json',dict(passed=True,stages=stages,repairs=r,STARTUP_STALL_count=sum(1 for _ in rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else 0,clock=clock('validation_complete')))
if __name__=='__main__':main()
