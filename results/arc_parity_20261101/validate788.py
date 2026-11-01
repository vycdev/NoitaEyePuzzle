print('788_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables788 import *
from decoder788 import decode
import sourcecheck788 as SC
import ctypes as C
def physical(k,p,c):
 lib=C.CDLL(str(G/'physical_fast777.dylib'));fn=lib.physical_fast777;fn.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*2;fn.restype=C.c_int
 aa=[T.R.ints(x)for x in [k['deck'],k['read'],sum(k['actions']+[k['S']],[]),p,c]];n=fn(83,len(k['read']),k['d'],{'RAIL':1,'IRREG':2}.get(k['kind'],0),aa[0],aa[1],aa[2],len(p),aa[3],aa[4]);assert n==len(p),(k['id'],n);return n
def sourcecheck(s):
 assert s['source_hash']==digest(s['pt'])and list(map(len,s['pt']))==T.L
 if s.get('mode')=='mapfree':
  name='LF'if s['law']=='RECORD_LEMMA_FIELDS'else'LP';q=s['source_object'];b=next(b for b in T.S.books()if b['book']==s['book']);assert q['pt']==s['pt']and q['A']==len(b['alphabet'])
  assert all(0<=a<q['A']for row in s['pt']for a in row)
  if name=='LF':SC.record(q,SC.load_book(ROOT,s['book']),IN.OPEN,T.L)
  for i,j,f in T.S.TREE:assert s['pt'][i][:f]==s['pt'][j][:f]and s['pt'][i][f]!=s['pt'][j][f]
  assert T.no24(s['pt'])is None;return name
 for a in PRIMARY+['K0_W1','R63_W2']:
  if s['source_tag']==B782.text_tag(sourcearm(a)):break
 else:raise AssertionError('unknown source tag')
 B782.check_source(s,sourcearm(a));assert T.no24(s['pt'])is None
 plan=B782.plan782(sourcearm(a));flat=sum(s['pt'],[])
 for clause in plan['clauses']:assert any(flat[plan['groups'][clause[j]][0]]!=flat[plan['groups'][clause[j+1]][0]]for j in range(0,len(clause),2))
 return kind(a)
def recount(p,r):
 z=IN.graph(p['S'])|IN.returns(p['S']);ff=FLOOR.floors(p['S'])
 if not z['component_sizes']:z['largest']=0
 for k in ['S2','E8','bins','R','J','M','largest','n5','component_sizes','passages','Omega','gap_counts','gaps64','gaps_total64']:assert z[k]==r[k],(p['trial'],p['id'],k,z[k],r[k])
 for k in ['extras','noncommuting','triangle_agreements','triangle_failures','closures','closures_m','MF']:assert ff[k]==r[k],(p['trial'],p['id'],k,ff[k],r[k])
 return True
def kernel(p):
 z=Counter();pt=p['pt'];ct=p['S']
 for i,j,f in T.S.TREE:
  ds=[int(a!=b)for a,b in zip(pt[i],pt[j])];pre=[0]
  for x in ds:pre.append(pre[-1]+x)
  for lag in range(17,33):
   t=f+lag
   if t>=min(T.L[i],T.L[j]):continue
   tied=int(pt[i][t]==pt[j][t]);ret=int(ct[i][t]==ct[j][t])
   for name,d in [('total',pre[t]-pre[f]),('recent8',pre[t]-pre[max(f,t-8)])]:z[name,d,tied,'opportunities']+=1;z[name,d,tied,'returns']+=ret
 return z
def run(slot,stage):
 checkpoint('validation_'+stage+f'_before_part{slot}');folder=G/stage/f'part{slot}';rr=[json.loads(l)for l in(folder/'rows.jsonl').open()];ex={a:n//2 for a,n in expected(stage).items()};validate(rr,ex,stage,read(D/'PLAN_EXPECTATIONS.json'));by={(r['trial'],r['id']):r for r in rr};sourcehash={};samples=[];ss={};out=Counter();seen=set();slow=Counter();current={};receipts=[];selected=[];kern=defaultdict(Counter);kernn=Counter()
 for l in(folder/'sources.jsonl').open():
  s=json.loads(l);name=sourcecheck(s);sourcehash[s['trial'],name]=s['source_hash'];out['sources']+=1
  if len(samples)<4 and s['trial']not in samples:samples.append(s['trial'])
  if s['trial']in samples:ss[s['trial'],name]=s
  if out['sources']%128==0:heartbeat()
 for l in(folder/'packets.jsonl').open():
  p=json.loads(l);key=p['trial'],p['id'];assert key in by and key not in seen;seen.add(key);r=by[key]
  assert all(p[k]==r[k]for k in ['packet_hash','source_hash','index','book','language']);assert sourcehash[p['trial'],p['text_kind']]==p['source_hash']
  if not p['control']:
   k=p['key'];auditkey(p['id'],k);assert p['key_hash']==digest(k)and p['source_hash']==digest(p['pt']);assert p['packet_hash']==digest([p['trial'],p['id'],stage,p['key_hash'],p['source_hash'],p['S']])
   for b,c in zip(p['pt'],p['S']):out['characters']+=physical(k,b,c)
   out['originals']+=1;current[p['id']]=p
   if slow[p['id']]<8 or r['CMm5']:recount(p,r);slow[p['id']]+=1;receipts.append(dict(trial=p['trial'],id=p['id'],language=p['language'],corner=r['CMm5'],hash=digest(p)))
   if stage=='main'and p['id']in PRIMARY and kernn[p['id']]<128:kern[p['id']].update(kernel(p));kernn[p['id']]+=1
  else:
   parent=current[p['id'][:-5]];assert parent['trial']==p['trial']and p['parent_hash']==parent['packet_hash'];assert digest(null(parent))==digest(p);out['nulls']+=1
   if r['CMm5']:recount(p,r);slow[p['id']]+=1
  if p['trial']in samples:selected.append(p)
  if len(seen)%256==0:heartbeat();write(D/(stage.upper()+f'_VALIDATION_PROGRESS_PART{slot}.json'),dict(rows=len(seen),utc=utc(),counts=dict(out)))
 assert seen==set(by)
 jobs=[dict(trial=t,index=next(p['index']for p in selected if p['trial']==t),A=len(next(p['key']['read']for p in selected if p['trial']==t and not p['control'])),skip_dials=True,mapfree=stage in ['report','rehearsal'])for t in samples];kk=keys(jobs,G/'replay'/(stage+f'_part{slot}')/'keys');replay=[]
 for(t,name),s in ss.items():
  if name in ['LF','LP']:assert digest(mapfree_source(kk[t]['sources'][name],t,s['index'],name))==digest(s)
  else:
   a=next(a for a in PRIMARY+['K0_W1','R63_W2']if kind(a)==name);assert digest(source(t,s['index'],a))==digest(s)
 for p in selected:
  if p['control']:continue
  s=ss[p['trial'],p['text_kind']];k=makekey(p['id'],kk[p['trial']]['keys'],p['trial']);new=packet(s,k,p['id'],stage);assert digest(new)==digest(p),(stage,p['trial'],p['id'],'packet replay');replay.append(dict(trial=p['trial'],id=p['id'],hash=digest(p)))
 detail=dict(passed=True,slot=slot,stage=stage,counts=dict(out),slow_counts=dict(slow),receipts=receipts,replay=replay,sample_trials=samples);p=G/'validation'/(stage+f'_part{slot}.json');write(p,detail)
 write(D/(stage.upper()+f'_VALIDATION_PART{slot}.json'),dict(passed=True,counts=dict(out),slow_counts=dict(slow),sample_trials=samples,detail_path=str(p.relative_to(ROOT)),sha256=filehash(p)))
 if stage=='main':write(D/f'TIED_BIN4_PART{slot}.json',dict(blocks_per_primary=dict(kernn),cells={a:{'/'.join(map(str,k)):v for k,v in c.items()}for a,c in kern.items()}))
 checkpoint('validation_'+stage+f'_part{slot}',**dict(out))
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2])
