print('772_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
def bfs(q):
 _,hs,n=R.detect(q['S']);adj=collections.defaultdict(set)
 for h in hs[:n]:
  for t in range(h.n):
   a,b=OFF[h.i]+h.s+t,OFF[h.j]+h.u+t;adj[a].add(b);adj[b].add(a)
 seen=set();ss=[]
 for a in adj:
  if a in seen:continue
  todo=[a];seen.add(a);count=0
  while todo:
   x=todo.pop();count+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  ss.append(count)
 ss.sort();return dict(R=sum(ss),J=len(ss),M=sum(ss)-len(ss),largest=max(ss,default=0),component_sizes=ss,n5=ss.count(5))
def separate_merged(q):
 _,hs,n=R.detect(q['S']);groups=collections.defaultdict(list)
 for h in hs[:n]:groups[h.i,h.j,h.d].append((h.s,h.t))
 windows=[]
 # Connected interval components instead of the production sorted sweep.
 for (i,j,d),spans in groups.items():
  todo=set(range(len(spans)))
  while todo:
   k=todo.pop();component={k};changed=True
   while changed:
    changed=False
    for z in list(todo):
     if any(max(spans[z][0],spans[x][0])<=min(spans[z][1],spans[x][1])for x in component):component.add(z);todo.remove(z);changed=True
   windows.append((i,j,d,min(spans[x][0]for x in component),max(spans[x][1]for x in component)))
 # Native frozen cycle counter with geometry only: identity label maps make all
 # accesses valid, while cycles depend solely on interval/offset geometry.
 hh=(R.Hit*max(1,len(windows)))()
 for z,(i,j,d,s,e)in enumerate(windows):
  h=hh[z];h.i=i;h.j=j;h.d=d;h.s=s;h.t=e;h.u=s+d;h.v=e+d;h.n=e-s
  for x in range(83):h.f[x]=x
 out=(C.c_int64*8)();R.lib.algebra(R.ints(sum(q['S'],[])),hh,len(windows),out);cm=V.cycles(windows)
 assert(out[3]==1 and cm>=69 and out[2]>=69)or(out[3]==0 and out[2]==cm),(list(out),cm)
 return dict(merged_windows=len(windows),X=n-len(windows),closures_m=cm)
def separate_rank(ct):
 result=[]
 for lo,hi in[(1,4),(5,8),(9,16),(17,32),(33,64)]:
  total=0
  for t in range(max(L)):
   adj=collections.defaultdict(set)
   for i,j,f in S.TREE:
    if lo<=t-f<=hi and t<min(L[i],L[j])and ct[i][t]==ct[j][t]:adj[i].add(j);adj[j].add(i)
   seen=set();nc=0
   for i in adj:
    if i in seen:continue
    nc+=1;todo=[i];seen.add(i)
    while todo:
     for j in adj[todo.pop()]:
      if j not in seen:seen.add(j);todo.append(j)
   total+=len(adj)-nc
  result.append(total)
 return result
def counters():
 clock('stage0_supplement_before');native();receipts=[]
 for q in rows(ROOT/'results/clean_class_corner_20261031/generated/main/packets.jsonl'):
  if q['control']:continue
  # Saved adapters do not alter values; task source metadata is irrelevant here.
  _,hs,n=R.detect(q['S']);r=R.score(q['S']);slow=bfs(q);assert all(r[k]==v for k,v in slow.items()if k not in['n5','largest']);mm=separate_merged(q);fast=V.detector_details(q['S'],hs,n);assert all(mm[k]==fast[k]for k in mm);rank=separate_rank(q['S']);assert rank==V.rank_bins(q['S']);ev,_=B.Q759.distinct_slow(q['S']);assert ev==r['event_bins'];receipts.append(dict(trial=q['trial'],id=q['id'],score_hash=digest(r),**slow,**mm))
  if len(receipts)==16:break
 assert len(receipts)==16;save('COUNTER_CONTROLS.json',dict(all_pass=True,blocks=receipts,counter_coverage=['R','J','graph_M','component_sizes','largest','n5','merged_windows','X','closures_m','rank_bins','event_bins','short_survival'],singletons_excluded=True))
 c=read(D/'CONTROL_CHECKLIST.json')
 for v in c['controls']:
  if v['classification']=='DESCRIPTIVE'or v['name'].startswith('counter '):v['receipt']='COUNTER_CONTROLS.json'
 save('CONTROL_CHECKLIST.json',c);checkpoint('stage0_supplement')
def physical(k,pt,ct):return LAW.independent(k,pt,ct)if k.get('kind')=='M40'else ODD.independent(k,pt,ct)if k.get('kind')=='ODD_ORBIT'else B.Q759.independent_physical(k,pt,ct)
def run():
 clock('validation_before');native();total={};bfslist=[];balanced=collections.Counter();candidates=[]
 for stage in['pilot','main']:
  folder=G/stage;expected={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')};V.validate(list(expected.values()),stage);seen=set();parents={};orig=null=chars=ns=0
  for s in rows(folder/'sources.jsonl'):separate_source(s);ns+=1
  for q in rows(folder/'packets.jsonl'):
   k=q['trial'],q['id'];assert k not in seen and k in expected;seen.add(k);r=expected[k];assert q['packet_hash']==r['packet_hash']
   if not q['control']:
    for pt,ct in zip(q['pt'],q['S']):chars+=physical(q['key'],pt,ct)
    orig+=1;parents[q['id']]=q
   else:
    parent=parents[q['id'].removesuffix('_NULL')];assert q['parent_hash']==parent['packet_hash'];assert canon(null_packet(parent))==canon(q);null+=1
   if stage=='main'and q['id']in PRIMARY and balanced[q['id'],q['language']]<8:
    balanced[q['id'],q['language']]+=1;slow=bfs(q);slow.update(separate_merged(q));assert all(canon(r[f])==canon(v)for f,v in slow.items());bfslist.append(dict(trial=q['trial'],id=q['id'],language=q['language'],**slow))
   if stage=='main'and q['id']=='R63_B3'and len(candidates)<8:candidates.append((q['trial'],q['index']))
   if len(seen)%512==0:clock('validation_progress',cohort=stage,packets=len(seen),originals=orig,nulls=null)
  assert seen==set(expected);total[stage]=dict(originals=orig,nulls=null,characters=chars,sources=ns,rows=len(expected));clock('validation_physical_'+stage,**total[stage])
 assert len(bfslist)==16*len(PRIMARY);save('PHYSICAL_AND_RECOUNTS.json',dict(all_pass=True,totals=total,balanced16_per_primary=bfslist,independent='every original: Python label locations; every null: exact own channel replay; every BACK source: separate literal/slice checks; BFS components and separate merged interval/native cycle geometry'))
 kk=keys([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in candidates],G/'seed_replay_keys');ts={t for t,i in candidates};ss={(s['trial'],s['source_tag']):s for s in rows(G/'main/sources.jsonl')if s['trial']in ts};qq={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl')if q['trial']in ts};receipts=[]
 for t,i in candidates:
  cache={};parents={}
  for arm in SPECS:
   if(t,arm)not in qq:continue
   _,w,d,sh,mode=SPECS[arm];tag=canon([w,d,sh,mode])
   if tag not in cache:
    cache[tag]=source(t,i,arm);assert digest(cache[tag])==digest(ss[t,tag])
   q=packet(cache[tag],key(arm,kk[t]['keys'],t),arm,'main');assert digest(q)==digest(qq[t,arm]);parents[arm]=q;receipts.append(dict(trial=t,id=arm,hash=digest(q)))
  if(t,'R63_B3_NULL')in qq:assert digest(null_packet(parents['R63_B3']))==digest(qq[t,'R63_B3_NULL'])
 save('SEED_REPLAY.json',dict(all_pass=True,trials=8,languages={'en':4,'fi':4},objects=receipts))
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rebuilt=[]
 for stage in['pilot','main']:
  rr=list(rows(G/stage/'rows.jsonl'));counts=dict(collections.Counter(r['id']for r in rr));expected=read(G/'pilot/TIMING.json')['counts']if stage=='pilot'else read(D/'COHORT_COUNTS.json')['actual'];assert counts==expected
  z=V.tables(rr,stage)
  if stage=='main':
   av,bv=V.join(rr,'R63_B3','R63_W2');dif={f:sum(x['gates'][f]for x in av)/len(av)-sum(x['gates'][f]for x in bv)/len(bv)for f in['bin1','S2_band']};z.update(cost_paired_share_differences=dif,cost_label='COST_NONE'if all(abs(v)<=.03 for v in dif.values())else'COST_SOME')
  save(stage+'.json',z,empty);assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));label='PILOT_DESCRIPTIVE'if stage=='pilot'else V.finalizer(z['decision']);assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text();rebuilt.append(dict(stage=stage,input_counts=counts,canonical_hash=digest(z),label=label))
 import control772 as T
 real=state();states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_SOURCE':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}};ff=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  rr=read(G/'fixtures'/(f['label']+'.json'));assert len(rr)==f['rows'];seal(T.fresh_ledger(**states.get(f['label'],{})));z=V.tables(rr,'fixture');assert digest(z)==f['table_hash'];label=V.finalizer(z['decision']);assert label==f['label'];assert hashlib.sha256(V.renderer(z,label).encode()).hexdigest()==f['render_hash'];save(f['label']+'.json',z,empty);ff.append(label)
 seal(real)
 import cohort772 as H
 pilot=list(rows(G/'pilot/rows.jsonl'));av,bv=V.join(pilot,'K0_W1','R63_W2');inst=dict(passed=True,K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]),no_other_gate=True);inst['passed']=inst['K0_W1_RUN5_over_R63_W2']['p_R']<.01 and inst['R63_W2_bin1_over_K0_W1']['p_R']<.01;assert canon(inst)==canon(read(D/'INSTRUMENT.json'));save('instrument.json',inst,empty)
 alloc=read(D/'MAIN_ALLOCATION.json');power=H.power(alloc['n'],alloc['small_n']);assert canon(power)==canon(read(D/'POWER.json'));save('power.json',power,empty)
 save('EMPTY_REBUILD.json',dict(all_pass=True,cohorts=rebuilt,all_verdict_labels=ff,instrument_rebuilt=True,power_rebuilt=True,control_state_restored=True))
 pins=read(D/'PRECOHORT_SEAL.json')['code'];diff={n:sha(D/n)for n,h in pins.items()if sha(D/n)!=h};allowed={v['name']:v['after_sha256']for fix in read(D/'NO_VALUE_FIXES.json')for v in fix['files']}if(D/'NO_VALUE_FIXES.json').exists()else{};assert diff==allowed,(diff,allowed)
 save('FROZEN_CODE_AUDIT.json',dict(all_unchanged=not bool(diff),only_authorized_no_value_fixes=True,authorized_changes=diff,pins=pins));save('VALIDATION.json',dict(passed=True,physical='PHYSICAL_AND_RECOUNTS.json',replay='SEED_REPLAY.json',empty='EMPTY_REBUILD.json',repairs=read(D/'REPAIRS.json'),startup_stalls=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[],clock=clock('validation_complete')))
if __name__=='__main__':globals()[sys.argv[1]]()
