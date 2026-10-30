"""Archive scan, independent per-carrier reductions and separate archive comparison."""
import json,time,pathlib,itertools,collections
from instrument693 import edges,uf,bfs,lag_scan,lag_oracle,gate,T
D=pathlib.Path('results/repeat_map_gate_relaxations_20261030');SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main')
def compact(p,r):
 assert (p['trial'],p['id'])==(r['trial'],r['id'])
 es=edges(p['S'],p['H']);n=sum(map(len,p['S']));v=uf(n,es);assert v==bfs(n,es)
 h,o=lag_scan(p['S']);assert (h,o)==lag_oracle(p['S'])
 elig,bits=gate(r,h,o);reasons=[]
 if r['doubles']:reasons.append('doubles')
 if r['triangle_failures']:reasons.append('triangle_conflicts')
 if r['closure_status'] not in ('EXACT','AT_LEAST'):reasons.append('unknown_closure')
 if not sum(o[:4]):reasons.append('early_undefined')
 if not sum(o[4:8]):reasons.append('next_undefined')
 q=all(x>=y for x,y in zip(v,T))
 return {'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'source_hash':p['source_hash'],'eligible':elig,'reasons':reasons,'fail':sum((not b)<<i for i,b in enumerate(bits)),'q':q,'R':v[0],'J':v[1],'M':v[2],'lag_hits':h,'lag_opportunities':o}
def check(c,r):
 assert [c['R'],c['J'],c['M']]==[r['R'],r['J'],r['M']]
 assert c['lag_hits']==r['lag_counts'] and c['lag_opportunities']==r['opportunities']
 assert c['q']==r['point']
 C=c['eligible'] and c['fail']==0
 assert C==r['group_corner'] and (C and c['q'])==r['E']
def load_pilot():
 quota={('en',1400):3,('en',1342):3,('en',5186):3,('fi',36190):2,('fi',7000):2,('fi',45046):2,('fi',11940):1,('fi',13691):1,('fi',13920):1}
 chosen=set();seen=collections.Counter();out=[];start=time.monotonic()
 with (SRC/'packets.jsonl').open() as ps,(SRC/'rows.jsonl').open() as rs:
  for pl,rl in zip(ps,rs,strict=True):
   p=json.loads(pl);r=json.loads(rl);t=p['trial'];key=(p['language'],p['book']['id'])
   if t not in chosen and seen[key]<quota[key]:chosen.add(t);seen[key]+=1
   if t in chosen:out.append((p,r))
   if len(chosen)==18 and len(out)==90:break
 assert seen==collections.Counter(quota) and len(out)==90
 return out,time.monotonic()-start
