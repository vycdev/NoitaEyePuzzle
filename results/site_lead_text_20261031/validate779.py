print('779_VALIDATOR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
import cohort779 as H
DLL=C.CDLL(str(G/'verify779.dylib'))
DLL.discover779.argtypes=[C.c_void_p,C.POINTER(R.Hit),C.c_int]
DLL.physical779.argtypes=[C.c_void_p]*4+[C.c_int]*3+[C.c_void_p]*2+[C.c_int]
def physical(q):
 k=q['key'];chars=0
 for pt,ct in zip(q['pt'],q['S']):
  rc=DLL.physical779(R.ints(k['deck']),R.ints(k['read']),R.ints(sum(k['actions'],[])),R.ints(k['S']),len(k['read']),k['d'],int(k['kind']=='RAIL'),R.ints(pt),R.ints(ct),len(pt));assert rc==0,(q['trial'],q['id'],rc);chars+=len(pt)
 return chars
def independent_detector(q,r=None):
 a=R.ints(sum(q['S'],[]));hh=(R.Hit*4096)();n=DLL.discover779(a,hh,4096);assert n>=0
 aa,prod,nprod=R.detect(q['S']);assert n==nprod
 fields=['i','j','s','t','u','v','d','n','rich','literal']
 assert [[getattr(h,f)for f in fields]+list(h.f)for h in hh[:n]]==[[getattr(h,f)for f in fields]+list(h.f)for h in prod[:n]]
 adj=collections.defaultdict(set);spans=collections.defaultdict(list)
 for h in hh[:n]:
  spans[h.i,h.j,h.d].append((h.s,h.t))
  for t in range(h.n):
   x,y=OFF[h.i]+h.s+t,OFF[h.j]+h.u+t;adj[x].add(y);adj[y].add(x)
 seen=set();sizes=[]
 for x in adj:
  if x in seen:continue
  todo=[x];seen.add(x);count=0
  while todo:
   y=todo.pop();count+=1
   for z in adj[y]:
    if z not in seen:seen.add(z);todo.append(z)
  sizes.append(count)
 wins=[]
 for (i,j,d),intervals in spans.items():
  todo=set(range(len(intervals)))
  while todo:
   k=todo.pop();group={k};changed=True
   while changed:
    changed=False
    for x in list(todo):
     if any(max(intervals[x][0],intervals[y][0])<=min(intervals[x][1],intervals[y][1])for y in group):todo.remove(x);group.add(x);changed=True
   wins.append((i,j,d,min(intervals[x][0]for x in group),max(intervals[x][1]for x in group)))
 # Explicit path enumeration independent of production cycles' root DFS.
 from validate775 import independent_cycles
 z=dict(R=sum(sizes),J=len(sizes),graph_M=sum(sizes)-len(sizes),M=len(wins),merged_windows=len(wins),X=n-len(wins),closures_m=independent_cycles(wins),largest=max(sizes,default=0),n5=sizes.count(5),component_sizes=sorted(sizes))
 if r:assert all(canon(r[f])==canon(v)for f,v in z.items()),(q['trial'],q['id'],z)
 return z
def precohort():
 clock('stage0_independent_adapter_before');native();checks=[]
 for q in rows(LANE1/'results/fair_back_text_20261031/generated/main/part0/packets.jsonl'):
  if q['control']:continue
  checks.append(dict(trial=q['trial'],id=q['id'],characters=physical(q),**independent_detector(q)))
  if len(checks)==16:break
 assert len(checks)==16;save('INDEPENDENT_ADAPTER_CONTROLS.json',dict(passed=True,blocks=checks,detector='independent sliding-bijection discovery, BFS graph, interval connected components and explicit cycle enumeration',physical='independent label locations; every emission and decoding checked'))
 # Clarify exposed fifth-bin differences without changing the frozen lag<=64 card.
 import pre779 as P
 extra={}
 for name,back,scope,w in [('site_all',False,'ALL',0),('SB3L',True,'SB3L',0),('BXw2',True,'ALL',2)]:
  (ids,gg),wanted=P.closure_raw(back,scope,w);late=[]
  for i,j,f in S.TREE:
   for t in range(f+65,min(L[i],L[j])):
    if ids[OFF[i]+t]==ids[OFF[j]+t]:late.append([i,j,t,t-f])
  extra[name]=dict(frozen_bins=F.bins_from_ids(ids),induced_past64=late,all_lags_fifth=F.bins_from_ids(ids)[4]+len(late))
 save('BIN64_SCOPE.json',extra)
 # Parse every task module before first cohort. Import-time experiments are absent.
 import ast
 for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
 rep=read(D/'REPAIRS.json');rep['precohort_no_value'].append(dict(issue='Stage1 arithmetic was launched before Stage0 ledger existed; rerun serially after controls. No cipher values.'))
 rep['bookkeeping'].append(dict(issue='One pre-cohort control/arithmetic overlap of about12seconds used at most2 workers; all source audits and cipher cohorts are serial. The arithmetic launch failed on missing ledger after writing report-only counts. No values or scientific choices changed.'))
 save('REPAIRS.json',rep)
 save('SCIENCE_FREEZE.json',dict(before_first_cipher_cohort=True,utc=clock('science_freeze')['utc'],code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},verdict_checklist=sha(D/'CONTROL_CHECKLIST.json'),ledger=sha(D/'CONTROL_LEDGER.json'),independent_adapter=sha(D/'INDEPENDENT_ADAPTER_CONTROLS.json')))
def run():
 clock('validation_before',delivery=True);native();totals={};observers=[];balance=collections.Counter();candidates=[]
 for stage in ['pilot','main']:
  rr=H.load(stage);expected={(r['trial'],r['id']):r for r in rr};assert len(expected)==len(rr);V.validate(rr,stage)
  folder=G/stage;source_hashes={};ns=0
  for s in rows(folder/'sources.jsonl'):
   arm=next(a for a in SPECS if text_tag(a)==s['text_tag']);check_source(s,arm);assert not global_no24(s['pt']);assert s['book']==S.book_for(s['index'])['book'];source_hashes[s['trial'],s['text_tag']]=s['source_hash'];ns+=1
  admitted=read(folder/'ADMITTED.json');ats={a['trial']:a for a in admitted};dropped=list(rows(folder/'drops.jsonl'));assert not({x['trial']for x in dropped}&ats.keys())
  for lang,parity in [('en',0),('fi',1)]:assert sum(x['language']==lang for x in admitted)==len(admitted)//2
  seen=set();parents={};orig=null=chars=0;ordinal_counts=collections.defaultdict(list)
  for q in rows(folder/'packets.jsonl'):
   k=q['trial'],q['id'];assert k in expected and k not in seen;seen.add(k);r=expected[k];assert q['packet_hash']==r['packet_hash'];ordinal_counts[q['id']].append(q['ordinal']);assert q['ordinal']==ats[q['trial']]['ordinal']
   if not q['control']:
    assert digest(q['pt'])==q['source_hash']==source_hashes[q['trial'],q['text_tag']];chars+=physical(q);orig+=1;parents[q['id']]=q
   else:
    p=parents[PRIMARY[0]];assert p['trial']==q['trial']and p['packet_hash']==q['parent_hash'];nq=null779(p);nq['ordinal']=p['ordinal'];assert canon(nq)==canon(q);null+=1
   if stage=='main'and((q['id']in PRIMARY and balance[q['id'],q['language']]<8)or r['CMm5']):
    zz=independent_detector(q,r);observers.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],**zz))
    if q['id']in PRIMARY and balance[q['id'],q['language']]<8:balance[q['id'],q['language']]+=1
   if stage=='main'and q['id']==PRIMARY[0]and len(candidates)<8:candidates.append((q['trial'],q['index']))
   if len(seen)%1024==0:clock('validation_progress',delivery=True,stage_name=stage,packets=len(seen))
  assert seen==expected.keys()
  for a,ords in ordinal_counts.items():assert sorted(ords)==list(range(len(ords))),'not first accepted trials'
  totals[stage]=dict(rows=len(rr),originals=orig,nulls=null,characters=chars,sources=ns,dropped=len(dropped));clock('validation_physical_'+stage,delivery=True,**totals[stage])
 assert len(balance)==8 and set(balance.values())=={8};save('PHYSICAL_AND_RECOUNTS.json',dict(passed=True,totals=totals,balanced_counts={str(k):v for k,v in balance.items()},observers=observers,every_CMm5_corner_recounted=True))
 # Regenerate complete key/source/packet objects on8 balanced trial IDs.
 ts={t for t,i in candidates};kk=H.keys779([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in candidates],G/'replay/keys');savedk={x['trial']:x for x in rows(G/'main/keys/keys.jsonl')if x['trial']in ts};ss={(s['trial'],s['text_tag']):s for s in rows(G/'main/sources.jsonl')if s['trial']in ts};qq={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl')if q['trial']in ts};replay=[]
 for t,i in candidates:
  assert digest(kk[t])==digest(savedk[t]);cache={};parent=None
  for a in SPECS:
   if(t,a)not in qq:continue
   tag=text_tag(a)
   if tag not in cache:cache[tag]=source779(t,i,a);assert digest(cache[tag])==digest(ss[t,tag])
   q=packet779(cache[tag],key779(a,kk[t]['keys']),a,'main');q['ordinal']=qq[t,a]['ordinal'];assert digest(q)==digest(qq[t,a]);replay.append(dict(trial=t,id=a,hash=digest(q)))
   if a==PRIMARY[0]:parent=q
  if(t,PRIMARY[3])in qq:nq=null779(parent);nq['ordinal']=parent['ordinal'];assert digest(nq)==digest(qq[t,PRIMARY[3]])
 save('SEED_REPLAY.json',dict(passed=True,trials=candidates,objects=replay,balanced=True))
 checkpoint('validation_physical',all_pass=True)
def rebuild():
 clock('validation_rebuild_before',delivery=True);empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);checks=[]
 for stage in ['pilot','main']:
  rr=H.load(stage);tim=read(G/stage/'TIMING.json');expected=tim['counts'];assert dict(collections.Counter(r['id']for r in rr))==expected
  z=V.tables(rr,stage,expected,{a['trial']for a in read(G/stage/'ADMITTED.json')});save(stage+'.json',z,empty);assert canon(z)==canon(read(G/(stage.upper()+'_TABLES_FULL.json')))
  label='PILOT_DESCRIPTIVE'if stage=='pilot'else V.finalizer(z['decision']);assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text();checks.append(dict(stage=stage,counts=expected,canonical_hash=digest(z),renderer_hash=digest(V.renderer(z,label))))
 import controls779 as T
 fld=empty/'ledger';fld.mkdir();fixtures=[];states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_TEXT':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}}
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  rr=read(G/'controls'/(f['label']+'.json'));assert len(rr)==f['row_count'];z=V.tables(rr,'fixture');assert digest(z)==f['table_hash'];seal(T.ledger(**states.get(f['label'],{})),fld);lab=V.finalizer(z['decision'],fld);assert lab==f['label'];assert digest(V.renderer(z,lab))==f['render_hash'];fixtures.append(lab)
 rr=H.load('pilot');a,b=V.join(rr,'K0_W1','R63_W2');inst=dict(K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in a],[r['RUN5']for r in b]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in b],[r['gates']['bin1']for r in a]));inst['passed']=all(x['p_R']<.01 for x in inst.values());assert canon(inst)==canon(read(D/'INSTRUMENT.json'))
 # Recreate power from the same frozen RNG, through the same real finalizer.
 import power779 as P
 n=read(D/'MAIN_ALLOCATION.json')['n'];orig=read(D/'POWER.json');boundary=P.boundaries(n);sims=[P.simulate(n,r)for r in [.0049,.015,.0017]];assert canon(boundary)==canon(orig['boundary'])and canon(sims)==canon(orig['simulations'])
 save('POWER_REBUILD.json',dict(passed=True,canonical_hash=digest(orig)))
 pins=read(D/'SCIENCE_FREEZE.json')['code'];diff={n:sha(D/n)for n,h in pins.items()if sha(D/n)!=h};assert not diff,diff
 pins0=read(D/'PINS.json');assert all(sha(ROOT/n)==h for n,h in pins0['code'].items());assert all(sha(pathlib.Path(n))==h for n,h in pins0['libraries'].items())
 save('EMPTY_REBUILD.json',dict(passed=True,tables=checks,labels=fixtures,instrument=True,power=True,counts_asserted_first=True));save('FROZEN_CODE_AUDIT.json',dict(passed=True,changes=diff))
 save('VALIDATION.json',dict(passed=True,physical='PHYSICAL_AND_RECOUNTS.json',replay='SEED_REPLAY.json',empty='EMPTY_REBUILD.json',power='POWER_REBUILD.json',repairs=read(D/'REPAIRS.json'),STARTUP_STALLS=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[],clock=clock('validation_complete',delivery=True)))
 checkpoint('validation',passed=True)
