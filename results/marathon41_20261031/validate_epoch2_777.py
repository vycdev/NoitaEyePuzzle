print('777_VALIDATE_EPOCH2_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import validate777 as V
from campaign777 import *
def retired_physical():
 result={};native()
 for epoch,stage in itertools.product(['retired_epoch1','retired_epoch2'],['pilot','main']):
  folder=G/epoch/stage;rr=list(rows(folder/'rows.jsonl'));by={(r['trial'],r['id']):r for r in rr};assert len(by)==len(rr);expected=dict(collections.Counter(r['id']for r in rr));validate(rr,expected,stage);seen=set();current={};chars=originals=nulls=0
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key in by and key not in seen;seen.add(key);assert q['packet_hash']==by[key]['packet_hash']
   if not q['control']:
    for p,c in zip(q['pt'],q['S']):assert W.codec(q['key'],p)==c and W.codec(q['key'],c,True)==p;chars+=B.Q759.independent_physical(q['key'],p,c)
    originals+=1;current[q['id']]=q
   else:
    parent=current[q['id'].removesuffix('_NULL')];z=B.null_packet(parent);z.update(settling=parent['settling'],back=parent['back'])
    if parent['id']in BUILT:z['fair_plan_hash']=parent['fair_plan_hash']
    assert digest(z)==digest(q);nulls+=1
   if len(seen)%1024==0:clock('retired_physical_progress',epoch=epoch,dataset=stage,rows=len(seen),credit=0)
  assert seen==set(by);result[epoch+'/'+stage]=dict(originals=originals,nulls=nulls,characters=chars,counts=expected,complete_primary=False if stage=='main'else True,decision_credit=0)
 return result
def extra_controls():
 kk={r['trial']:r for r in rows(G/'kill_keys/keys.jsonl')};rng=np.random.default_rng(777040000);uniform=[];chars=0
 for i in range(64):
  A=len(S.book_for(i)['alphabet']);pt=[rng.integers(A,size=n).tolist()for n in L]
  for b in range(1,9):
   f,a=max((S.FORK[a,b],a)for a in range(b));pt[b][:f]=pt[a][:f];avoid={pt[a][f]for a in range(b)if S.FORK[a,b]==f};pt[b][f]=next(x for x in rng.permutation(A).tolist()if x not in avoid)
  assert no24(dict(pt=pt))is None;k=kk[777040000+i]['keys']['K0'];ct=[W.codec(k,b)for b in pt]
  for p,c in zip(pt,ct):chars+=B.Q759.independent_physical(k,p,c)
  assert R.score(ct)['J']==0;uniform.append(dict(trial=777040000+i,source_hash=digest(pt),cipher_hash=digest(ct)))
 old=read(G/'retired_epoch1/receipts/PILOT_TIMING.json');keys0={r['trial']:r for r in rows(G/'retired_epoch1/pilot/keys/keys.jsonl')};rec=[]
 for drop in old['drops']:
  cache={}
  for item in drop['attempted_packets']:
   t=drop['trial'];i=drop['index'];a=item['id'];dial='BACK3'if a in BUILT else a.split('_')[-1]
   if dial not in cache:
    if dial=='BACK3':s,why=source(t,i,3);assert why is None
    else:s=B.make_source(t,i,dial)
    cache[dial]=s
   s=cache[dial];k=make_key(a,keys0[t]['keys']['R_6_3'],t)if a in BUILT else keys0[t]['keys']['K0'];q=packet_for(s,k,a,'pilot');assert digest(q)==item['hash']
   for p,c in zip(q['pt'],q['S']):chars+=B.Q759.independent_physical(k,p,c)
   rec.append(dict(trial=t,id=a,object_hash=digest(q),decision_credit=0))
 return dict(uniform_originals=64,uniform_objects=uniform,discarded_epoch1_originals=rec,characters=chars,passed=True)
def main():
 clock('full_validation_epoch2_before');V.main();ret=retired_physical();extra=extra_controls();save('RETIRED_EPOCH1_PHYSICAL.json',dict(passed=True,groups=ret,decision_credit=0));save('SUPPLEMENTARY_PHYSICAL.json',extra);v=read(D/'VALIDATION.json');v.update(retired_physical='RETIRED_EPOCH1_PHYSICAL.json',supplementary_physical='SUPPLEMENTARY_PHYSICAL.json',logic_repair_fresh_redraw=True,clock=clock('full_validation_epoch2_complete'));save('VALIDATION.json',v)
if __name__=='__main__':main()
