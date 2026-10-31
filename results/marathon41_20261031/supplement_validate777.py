print('777_SUPPLEMENT_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
clock('supplement_validation_before');native();kk={r['trial']:r for r in rows(G/'kill_keys/keys.jsonl')};rng=np.random.default_rng(777040000);uniform=[];chars=0
for i in range(64):
 A=len(S.book_for(i)['alphabet']);pt=[rng.integers(A,size=n).tolist()for n in L]
 for b in range(1,9):
  f,a=max((S.FORK[a,b],a)for a in range(b));pt[b][:f]=pt[a][:f];avoid={pt[a][f]for a in range(b)if S.FORK[a,b]==f};pt[b][f]=next(x for x in rng.permutation(A).tolist()if x not in avoid)
 s=dict(pt=pt);assert no24(s)is None;k=kk[777040000+i]['keys']['K0'];ct=[W.codec(k,b)for b in pt]
 for p,c in zip(pt,ct):assert W.codec(k,c,True)==p;chars+=B.Q759.independent_physical(k,p,c)
 assert R.score(ct)['J']==0;uniform.append(dict(trial=777040000+i,source_hash=digest(pt),cipher_hash=digest(ct)))
# Reconstruct the four excluded encodes from the original ordering-qualified pilot trial.
records=[];keys0={r['trial']:r for r in rows(G/'pilot/keys/keys.jsonl')};cache={}
for drop in read(D/'PILOT_TIMING.json')['drops']:
 for item in drop['attempted_packets']:
  a=item['id'];t=drop['trial'];i=drop['index'];dial='BACK3'if a in BUILT else a.split('_')[-1]
  if dial not in cache:
   if dial=='BACK3':s,why=source(t,i,3);assert why is None
   else:s=B.make_source(t,i,dial)
   cache[dial]=s
  s=cache[dial];k=make_key(a,keys0[t]['keys']['R_6_3'],t)if a in BUILT else keys0[t]['keys']['K0'];q=packet_for(s,k,a,'pilot');assert digest(q)==item['hash']
  for p,c in zip(q['pt'],q['S']):chars+=B.Q759.independent_physical(k,p,c)
  records.append(dict(trial=t,id=a,object_hash=digest(q),retained_in_any_cell=False))
save('SUPPLEMENTARY_PHYSICAL.json',dict(passed=True,uniform_control_originals=len(uniform),uniform_objects=uniform,discarded_originals=records,characters=chars,independent='separate inverse-location physical decoder/re-encrypter, plus native roundtrip',source24_checked_before_control_replay_encoder=True))
v=read(D/'VALIDATION.json');v['supplementary_controls_and_discarded_originals']='SUPPLEMENTARY_PHYSICAL.json';save('VALIDATION.json',v);checkpoint('supplement_validation',passed=True,uniform=64,discarded=len(records))
