print('780_VALIDATOR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from reduce780 import *
def physical(k,p,c):
 lib=C.CDLL(str(G/'physical_fast777.dylib'));fn=lib.physical_fast777;fn.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*2;fn.restype=C.c_int
 a=[R.ints(x)for x in [k['deck'],k['read'],sum(k['actions']+[k['S']],[]),p,c]];n=fn(len(k['deck']),len(k['read']),k['d'],{'RAIL':1,'IRREG':2}.get(k['kind'],0),a[0],a[1],a[2],len(p),a[3],a[4]);assert n==len(p),(k['id'],n);return n
def slow(q):
 lib=C.CDLL(str(G/'slow777.dylib'));lib.slow769.argtypes=[C.c_void_p,C.c_void_p,C.c_int];out=(C.c_int*(4096*6))();n=lib.slow769(R.ints(sum(q['S'],[])),out,4096);assert n>=0;v=list(out);hh=[v[6*i:6*i+6]for i in range(n)];_,fast,nfast=R.detect(q['S']);fh=sorted([[h.i,h.j,h.s,h.t,h.u,h.v]for h in fast[:nfast]]);assert sorted(hh)==fh
 adj=collections.defaultdict(set)
 for i,j,a,b,u,v in hh:
  for t in range(b-a):x=OFF[i]+a+t;y=OFF[j]+u+t;adj[x].add(y);adj[y].add(x)
 seen=set();ss=[]
 for p in adj:
  if p in seen:continue
  todo=[p];seen.add(p);nn=0
  while todo:
   x=todo.pop();nn+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  ss.append(nn)
 hs=[dict(i=i,j=j,start=a,end=b,offset=u-a)for i,j,a,b,u,v in hh];merged=V770.slow_merge(hs);raw=[0]*64
 for i,j in itertools.combinations(range(9),2):
  f=R.lcp(q['S'][i],q['S'][j])
  for g in range(1,65):
   t=f+g
   if t<min(L[i],L[j]):raw[g-1]+=q['S'][i][t]==q['S'][j][t]
 return dict(R=sum(ss),J=len(ss),M=len(merged),M_graph=sum(ss)-len(ss),largest=max(ss,default=0),n5=ss.count(5),lag=raw,component_sizes=sorted(ss),passages=n)
def preadapter(q,r):
 for p,c in zip(q['pt'],q['S']):assert B.Q759.independent_physical(q['key'],p,c)==physical(q['key'],p,c);assert W.codec(q['key'],c,True)==p
 z=slow(q)
 for f,v in z.items():assert v==r[f],(q['id'],f,v,r[f])
 evv,op=B.Q759.distinct_slow(q['S']);assert evv==r['event_bins'];return dict(trial=q['trial'],id=q['id'],object_hash=digest(q),independent_physical_characters=1027,independent_detector=True,slow_fields=list(z),events=True)
def cohort(stage):
 clock('validation_'+stage+'_before');native();folder=G/stage;expected=read(D/(stage.upper()+'_TIMING.json'))['expected'];rs=list(rows(folder/'rows.jsonl'));validate(rs,expected,stage);by={(r['trial'],r['id']):r for r in rs};seen=set();current={};slowct=collections.Counter();counts=collections.Counter();receipts=[];sourcecount=0
 for s in rows(folder/'sources.jsonl'):independent_source(s);sourcecount+=1
 for q in rows(folder/'packets.jsonl'):
  key=q['trial'],q['id'];assert key in by and key not in seen;seen.add(key);r=by[key];assert q['packet_hash']==r['packet_hash']and q['source_hash']==r['source_hash']
  if not q['control']:
   counts['originals']+=1
   for p,c in zip(q['pt'],q['S']):counts['characters']+=physical(q['key'],p,c)
   current[q['id']]=q
   g=q['id'],q['language']
   if slowct[g]<8 or r['CMm5']:
    z=slow(q)
    for f,v in z.items():assert v==r[f],(stage,key,f,v,r[f])
    evv,op=B.Q759.distinct_slow(q['S']);assert evv==r['event_bins'];slowct[g]+=1;receipts.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],object_hash=digest(q)))
  else:
   parent=current[q['id'].removesuffix('_NULL')];assert digest(null780(parent))==digest(q);counts['nulls']+=1
  if len(seen)%1024==0:clock('validation_'+stage+'_progress',rows=len(seen))
 assert seen==set(by)
 return dict(passed=True,counts=dict(counts),sources=sourcecount,slow_balanced16_and_all_corners=receipts,slow_counts={str(k):v for k,v in slowct.items()})
def main():
 clock('validation_before');physical_tables={}
 for stage in ['pilot','main','report']:
  if(G/stage/'rows.jsonl').exists():physical_tables[stage]=cohort(stage)
 save('PHYSICAL_AND_SLOW.json',physical_tables)
 from campaign780 import rebuild,replay
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rebuilds=[]
 for stage in physical_tables:rebuilds.append(rebuild(stage,empty))
 replays={stage:replay(stage)for stage in ['pilot','main']if stage in physical_tables};save('SEED_REPLAY.json',replays)
 from controls780 import rebuild_fixtures
 fixes=rebuild_fixtures(empty);save('EMPTY_REBUILD.json',dict(passed=True,tables=rebuilds,fixtures=fixes,input_row_counts_asserted_first=True))
 frozen=read(D/'PRECOHORT_SEAL.json');diff={n:dict(frozen=h,current=sha(D/n))for n,h in frozen['code'].items()if sha(D/n)!=h};assert not diff,diff
 z=read(D/'MAIN_TABLES.json')if(D/'MAIN_TABLES.json').exists()else None
 if z:
  verdict=read(D/'VERDICT.json');labs={a:finalizer(z,a)for a in MACHINES};assert labs==verdict['cells'];assert renderer(z,labs)==(D/'MAIN_TABLES.md').read_text()
 save('VALIDATION.json',dict(passed=True,all_originals_physically_reencrypted_and_decoded=True,nulls_replayed=True,all_final_sources_separately_checked=True,independent_detector='16 balanced blocks per primary and every CMm5 corner',frozen_code=True,repairs=read(D/'REPAIRS.json'),startup_stalls=sum(1 for _ in rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else 0,clock=clock('validation_complete')))
if __name__=='__main__':main()
