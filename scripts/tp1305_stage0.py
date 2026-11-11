"""Restore six pinned public practice plants and freeze blind clock selection."""
from tp1305_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment
import re,html,unicodedata
ABC='abcdefghijklmnopqrstuvwxyz '
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
defs(ROOT/'scripts/tq1283_common.py',{'normalize'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'Union','source'},globals())
defs(ROOT/'scripts/sy1303_stage0.py',{'trace','oracle'},globals())
defs(ROOT/'scripts/sy1303_replay.py',{'literal'},globals())

def blind(p):
 """Maximum cardinality consistent subset of deduplicated clock equations.
 An edge is selected only if forced in every maximum-weight permutation and
 supported by >=2 distinct reset-prefix nodes. No true key/dirty flags enter.
 This is a frozen estimator, not a mathematical cleanliness certificate.
 """
 n=p['n'];w=np.zeros((n,n),dtype=np.int64);seen=set()
 for text,ct in zip(p['crib'],p['ciphertext']):
  for t,(a,y) in enumerate(zip(text,ct)):
   path=tuple(text[:t+1])
   if path in seen:continue
   seen.add(path);w[y,(p['readers'][a]+t)%n]+=1
 r,c=linear_sum_assignment(-w);best=int(w[r,c].sum());pins={}
 for y,v in zip(r,c):
  if w[y,v]<2:continue
  ww=w.copy();ww[y,v]=-1000000;rr,cc=linear_sum_assignment(-ww)
  if int(ww[rr,cc].sum())<best:pins[int(y)]=int(v)
 return dict(pins=pins,maximum_consistent_equations=best,unique_nodes=len(seen),minimum_support=2,weights=w.tolist())

def main():
 background();clock('stage0_before');old=ROOT/'results/tcsync_1303_20261111';protocol=read(old/'PROTOCOL.json')
 for v in protocol['pins']:assert pin(ROOT/v['path'])==v
 mats=read(old/'MATERIALS.json');rows=[]
 dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),limit_seconds=LIMIT,workers=2,case_cap=CAP,method='Pinned 1256 exact MatrixWords/folded completion; partial glyph->position unit clauses added after setup, remaining names free. No guessed full naming or smoother in partial arms. One exact round per arm.',blind='Maximum-weight all-different clock assignment on distinct supplied-text prefix nodes; pin only edges forced across every optimum with support>=2. Fixed readers; no dirty flags, key, source offsets or answers.',arms=['oracle','blind','random_oracle','random_blind','A','corrupt'],random='Same number of true-name clamps as respective oracle/blind arm; seed1305000+case_index; corrupted oracle pins cycle three positions, exactly3wrong.',baseline='Unchanged1299 armA joint smoother min(120,cap-30), exhaustive legal rounding, joint annealer;360s inclusive. Partial arms use exact tool directly, so no warm-start naming clamps are needed.',pass_rule='Legal all-nine exact reencryption and independent decode of supplied1027 characters; exact names or returned full legal key witnesses ciphertext equivalence. Failure at cap is UNKNOWN.',stage2='If any oracle failure: oracle exactly-one-crossing observations, global legal L1249 actions and all-different names;300s/plant including alternative-value proofs. Blind version admits only reset paths containing <=1 non-T0 action, with no true flags. Rerun oracle/blind with respective enlarged pins at360s.',stage3='Only blind pipeline passes>=2of3dev83: freeze4fresh83 balancedEN/FI alias-checked works excluding1298reserved plus2wrong-text nulls, same360s.',synthetic_only=True,owner_gate_credit=0,pins=protocol['pins']))
 for ci,c in enumerate(mats['cases']):
  clock('restore_case',case=c['tag']);tag=c['tag'];n=c['p'];seed=c['metadata']['seed'];book=next(b for b in mats['books'] if b['id']==c['book']);bp=ROOT/book['body']['path'];assert pin(bp)==book['body']
  pt,draws=source(bp.read_text(),seed);key,tries=keygen(seed+10**13,n)
  p=dict(n=n,a=27,readers=readers(n),language=c['language'],ciphertext=encrypt(pt,key,n),crib=pt);ans=dict(c['metadata'],plaintext=pt,key=key)
  marks,ct=trace(pt,key,n);lit,ct2=literal(pt,key,n);assert marks==lit and ct==ct2==p['ciphertext'];assert certificate(p,key,pt)
  for field,data in (('input',p),('answer',ans),('trace',marks)):
   raw=(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==c[field]['sha256'];assert (ROOT/c[field]['path']).read_bytes()==raw
  write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);write(G/'outputs'/(tag+'_trace.json'),marks)
  opins=oracle(marks,key['q'],1000)['names_pinned_by_equation'];b=blind(p);bpins=b['pins'];pos=inverse(key['q']);wrong=sum(pos[y]!=v for y,v in bpins.items());rec=sum(bpins.get(y)==v for y,v in opins.items())
  rng=random.Random(1305000+ci)
  rand=lambda k:{y:pos[y] for y in rng.sample(range(n),k)}
  cor=dict(opins);ys=sorted(cor)[:3];vs=[cor[y] for y in ys]
  for y,v in zip(ys,vs[1:]+vs[:1]):cor[y]=v
  pinsets=dict(oracle=opins,blind=bpins,random_oracle=rand(len(opins)),random_blind=rand(len(bpins)),corrupt=cor,A={})
  for arm,pins in pinsets.items():write(G/'inputs'/(tag+'_'+arm+'.json'),dict(p,partial_names=pins))
  row=dict(tag=tag,n=n,language=c['language'],oracle_pins=opins,blind_pins=bpins,blind_correct=len(bpins)-wrong,blind_wrong=wrong,oracle_pins_recovered=rec,pinsets=pinsets,maximum_consistent_equations=b['maximum_consistent_equations'],input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),trace=pin(G/'outputs'/(tag+'_trace.json')),roundtrip=True,oracle_errors=0)
  rows.append(row);print(tag,'oracle',len(opins),'blind',len(bpins)-wrong,wrong,'overlap',rec,flush=True)
 for lm in read(ROOT/'results/tcwall_1299_20261111/LM.json')['models']:
  src=ROOT/lm['native_table']['path'];assert pin(src)==lm['native_table'];shutil.copyfile(src,G/src.name)
 shutil.copyfile(ROOT/'scripts/tw1299_search.cpp',G/'search.cpp')
 r=child(['clang++','-O3','-std=c++17',G/'search.cpp','-o',G/'search'],'compile_unchanged_A',120);assert r['returncode']==0
 dump('STAGE0',dict(status='PASS',rows=rows,pins_verified=len(protocol['pins']),roundtrips=6,characters=6162,clean_errors=0,source_restoration=True));checkpoint('STAGE0')
if __name__=='__main__':main()
