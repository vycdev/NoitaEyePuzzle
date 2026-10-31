print('782_VALIDATION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
DLL=C.CDLL(str(G/'verify782.dylib'));DLL.discover782.argtypes=[C.c_void_p,C.POINTER(R.Hit),C.c_int];DLL.physical782.argtypes=[C.c_void_p]*4+[C.c_int]*3+[C.c_void_p]*2+[C.c_int]
def physical(q):
 k=q['key'];kind=1 if k['kind']=='RAIL'else 2 if k['kind']=='IRREG'else 0
 for pt,ct in zip(q['pt'],q['S']):assert DLL.physical782(R.ints(k['deck']),R.ints(k['read']),R.ints(sum(k['actions'],[])),R.ints(k['S']),len(k['read']),k['d'],kind,R.ints(pt),R.ints(ct),len(pt))==0,(q['trial'],q['id'])
 return 1027
def independent_omega(q,r):
 raw=[sum(body[i]==body[i+g]for body in q['S']for i in range(len(body)-g))for g in range(2,13)];assert raw==r['raw_short'];ov=dict(O=sum(raw[1::2]),V=sum(raw[::2]));ov['total']=ov['O']+ov['V'];ov['Omega']=ov['O']/ov['total']if ov['total']else None;assert all(r[f]==v for f,v in ov.items());return ov
def independent_detector(q,r):
 flat=R.ints(sum(q['S'],[]));hs=(R.Hit*4096)();n=DLL.discover782(flat,hs,4096);_,hp,np_=R.detect(q['S']);assert n==np_ and n>=0
 fields=['i','j','s','t','u','v','d','n','rich','literal'];assert [[getattr(h,f)for f in fields]+list(h.f)for h in hs[:n]]==[[getattr(h,f)for f in fields]+list(h.f)for h in hp[:n]]
 adj=collections.defaultdict(set);spans=collections.defaultdict(list)
 for h in hs[:n]:
  spans[h.i,h.j,h.d].append((h.s,h.t))
  for t in range(h.n):x,y=OFF[h.i]+h.s+t,OFF[h.j]+h.u+t;adj[x].add(y);adj[y].add(x)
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
 for(i,j,d),vv in spans.items():
  todo=set(range(len(vv)))
  while todo:
   a=todo.pop();group={a};change=True
   while change:
    change=False
    for b in list(todo):
     if any(max(vv[b][0],vv[k][0])<=min(vv[b][1],vv[k][1])for k in group):todo.remove(b);group.add(b);change=True
   wins.append((i,j,d,min(vv[k][0]for k in group),max(vv[k][1]for k in group)))
 from validate775 import independent_cycles
 z=dict(R=sum(sizes),J=len(sizes),graph_M=sum(sizes)-len(sizes),M=len(wins),merged_windows=len(wins),X=n-len(wins),closures_m=independent_cycles(wins),largest=max(sizes,default=0),n5=sizes.count(5),component_sizes=sorted(sizes))
 assert all(canon(r[f])==canon(v)for f,v in z.items()),(q['trial'],q['id'],z)
 # Direct fork-relative return recount and separate event/rank observers.
 lag=[0]*64
 for i,j,f in S.TREE:
  assert R.lcp(q['S'][i],q['S'][j])==f
  for d in range(1,65):
   if f+d<min(L[i],L[j]):lag[d-1]+=q['S'][i][f+d]==q['S'][j][f+d]
 assert lag==r['lag'];ev,_=B.Q759.distinct_slow(q['S']);assert ev==r['event_bins']
 import validate772 as Q
 assert Q.separate_rank(q['S'])==r['rank_bins'];return z

def run():
 import reduce782 as V,cohort782 as H
 clock('validation_before',delivery=True);native();totals={};observers=[];balance=collections.Counter();candidates=[]
 for stage in ['pilot','main']:
  rr=H.load(stage);tim=read(G/stage/'TIMING.json');ad=read(G/stage/'ADMITTED.json');adby={r['trial']:r for r in ad};V.validate(rr,stage,tim['counts'],set(adby));expected={(r['trial'],r['id']):r for r in rr};assert len(expected)==len(rr)
  source_hashes={};ns=0
  for s in rows(G/stage/'sources.jsonl'):
   arm=next(a for a in SPECS if text_tag(a)==s['text_tag']);check_source(s,arm);assert not global_no24(s['pt']);assert s['book']==S.book_for(s['index'])['book'];source_hashes[s['trial'],s['text_tag']]=s['source_hash'];ns+=1
  drops=list(rows(G/stage/'drops.jsonl'));assert not({r['trial']for r in drops}&set(adby));assert sum(r['language']=='en'for r in ad)==len(ad)//2
  seen=set();parents={};orig=null=chars=0;ordinals=collections.defaultdict(list)
  for q in rows(G/stage/'packets.jsonl'):
   key=q['trial'],q['id'];assert key in expected and key not in seen;seen.add(key);r=expected[key];assert q['packet_hash']==r['packet_hash'];assert q['ordinal']==adby[q['trial']]['ordinal'];ordinals[q['id']].append(q['ordinal'])
   if not q['control']:
    assert digest(q['pt'])==q['source_hash']==source_hashes[q['trial'],q['text_tag']];chars+=physical(q);orig+=1;parents[q['id']]=q
   else:
    parent=parents[q['id'][:-5]];assert parent['trial']==q['trial']and parent['packet_hash']==q['parent_hash'];qn=null782(parent);qn['ordinal']=q['ordinal'];assert canon(qn)==canon(q);null+=1
   selected=stage=='main'and((q['id']in PRIMARY and balance[q['id'],q['language']]<8)or r['CMm5'])
   if selected:
    zz=independent_detector(q,r);ov=independent_omega(q,r)
    # Independent algebra with independent-discovered hit list; all card flags rederived.
    hs=(R.Hit*4096)();nf=DLL.discover782(R.ints(sum(q['S'],[])),hs,4096);out=(C.c_int64*8)();R.lib.algebra(R.ints(sum(q['S'],[])),hs,nf,out);alg=dict(zip(['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,out)));alg['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][alg.pop('closure_code')];assert all(r[f]==v for f,v in alg.items());fresh=V.augment(dict(r,**zz,**ov,**alg));assert all(canon(r[f])==canon(fresh[f])for f in V.EVENTS+['gates','hits','merged_gates','first_failed','first_failed_merged'])
    observers.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],hash=digest(dict(**zz,**ov,**alg))))
    if q['id']in PRIMARY and balance[q['id'],q['language']]<8:balance[q['id'],q['language']]+=1
   if stage=='main'and q['id']==PRIMARY[0]and len(candidates)<8:candidates.append((q['trial'],q['index']))
   if len(seen)%1024==0:clock('validation_progress',delivery=True,cohort=stage,packets=len(seen))
  assert seen==set(expected)
  for a,v in ordinals.items():assert sorted(v)==list(range(len(v)))
  totals[stage]=dict(rows=len(rr),originals=orig,nulls=null,characters=chars,sources=ns,dropped=len(drops));clock('validation_physical_'+stage,delivery=True,**totals[stage])
 expected_bal={(a,l)for a in PRIMARY if state()['built'].get(a)=='BUILT'for l in ['en','fi']};assert set(balance)==expected_bal and set(balance.values())=={8}
 save('PHYSICAL_AND_RECOUNTS.json',dict(passed=True,totals=totals,balanced_counts={str(k):v for k,v in balance.items()},observers=observers,every_CMm5_corner=True))
 # Eight balanced complete trials: fresh Node construction in separate storage and source/packet regeneration.
 ts={t for t,i in candidates};jobs=[dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']),language=S.book_for(i)['language'],low=True)for t,i in candidates];kk=H.keys(jobs,G/'seed_replay/keys');savedk={x['trial']:x for x in rows(G/'main/keys/keys.jsonl')if x['trial']in ts};ss={(s['trial'],s['text_tag']):s for s in rows(G/'main/sources.jsonl')if s['trial']in ts};qq={(q['trial'],q['id']):q for q in rows(G/'main/packets.jsonl')if q['trial']in ts};replay=[]
 for t,i in candidates:
  assert digest(kk[t])==digest(savedk[t]);cache={}
  for a in SPECS:
   if(t,a)not in qq:continue
   tag=text_tag(a)
   if tag not in cache:cache[tag]=source782(t,i,a);assert digest(cache[tag])==digest(ss[t,tag])
   q=packet782(cache[tag],kk[t]['keys'][SPECS[a][0]],a,'main');q['ordinal']=qq[t,a]['ordinal'];assert digest(q)==digest(qq[t,a]);replay.append(dict(trial=t,id=a,hash=digest(q)))
   if(t,a+'_NULL')in qq:qn=null782(q);qn['ordinal']=q['ordinal'];assert digest(qn)==digest(qq[t,a+'_NULL'])
 save('SEED_REPLAY.json',dict(passed=True,trials=candidates,objects=replay));checkpoint('validation_physical',passed=True)

def rebuild():
 import reduce782 as V,cohort782 as H,controls782 as T,power782 as P
 clock('validation_rebuild_before',delivery=True);empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);checks=[]
 for stage in ['pilot','main']:
  rr=H.load(stage);tim=read(G/stage/'TIMING.json');counts=dict(collections.Counter(r['id']for r in rr));assert counts==tim['counts'];z=V.tables(rr,stage,counts,{r['trial']for r in read(G/stage/'ADMITTED.json')});save(stage+'.json',z,empty);assert canon(z)==canon(read(G/(stage.upper()+'_TABLES_FULL.json')))
  label='PILOT_DESCRIPTIVE'if stage=='pilot'else V.finalizer(z['decision']);assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text();checks.append(dict(stage=stage,counts=counts,canonical_hash=digest(z),renderer_hash=digest(V.renderer(z,label))))
 fld=empty/'ledger';fld.mkdir();fixtures=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  rr=read(G/'controls'/f['path']);assert len(rr)==f['n']and digest(rr)==f['row_hash'];z=T.adapted(rr);assert digest(z)==f['decision_hash'];seal(T.state_for(f['label']),fld);lab=V.finalizer(z,fld);assert lab[f['part']]==f['label'];tab=V.tables(rr,'fixture');assert digest(tab)==f['table_hash'];assert digest(V.renderer(tab,lab))==f['render_hash'];fixtures.append(f['part']+':'+f['label'])
 # Whole-rule power and exhaustive boundary regeneration.
 power=read(D/'POWER.json');n=read(D/'MAIN_ALLOCATION.json')['n'];b=P.boundaries(n);assert canon(b)==canon(power['boundary']);sims=[P.simulate(n,x,y)for x,y in [(.007,.033),(.019,.033),(.035,.033),(.007,.007)]];assert canon(sims)==canon(power['simulations']);save('POWER_REBUILD.json',dict(passed=True,canonical_hash=digest(power)))
 pins=read(D/'PINS.json');assert all(sha(pathlib.Path(p))==h for p,h in pins['code'].items());assert all(sha(pathlib.Path(p))==h for p,h in pins['libraries'].items());freeze=read(D/'SCIENCE_FREEZE.json');changes={p:sha(D/p)for p,h in freeze['code'].items()if sha(D/p)!=h};assert not changes,changes
 save('EMPTY_REBUILD.json',dict(passed=True,tables=checks,labels=fixtures,power=True,counts_asserted_first=True));save('FROZEN_CODE_AUDIT.json',dict(passed=True,changes=changes));save('VALIDATION.json',dict(passed=True,physical='PHYSICAL_AND_RECOUNTS.json',replay='SEED_REPLAY.json',rebuild='EMPTY_REBUILD.json',power='POWER_REBUILD.json',repairs=read(D/'REPAIRS.json'),STARTUP_STALLS=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[],clock=clock('validation_complete',delivery=True)));checkpoint('validation',passed=True)
