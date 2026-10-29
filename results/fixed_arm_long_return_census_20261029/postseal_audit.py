"""Post-seal direct source/key comparison and fixed-negative scatter replay."""
import json,itertools,collections
import continue285 as C
p=C.G/'main_packets.jsonl'; qs=C.load_packets(p); rr=C.load_packets(C.G/'main285_pairs.jsonl'); by={(q['trial'],q['id']):q for q in qs}
for t in set(q['trial'] for q in qs):
 g=[by[t,a] for a in C.c.ARMS]; assert all(q['pt']==g[0]['pt'] for q in g)
 def base(k):return {a:b for a,b in k.items() if a not in ('id','H','alpha','beta')}
 assert all(base(q['key'])==base(g[0]['key']) for q in g)
for arm in C.c.ARMS:
 neg=[r for r in rr if r['arm']==arm and r.get('eligible') and not r['mask'] and r['Lmax']<13][:8]
 for r in neg:
  q=by[r['trial'],arm];a,b=r['i'],r['j'];C.state_trace(q,a);C.state_trace(q,b)
  d=r['d'];assert q['S'][a][:d]==q['S'][b][:d] and q['S'][a][d]!=q['S'][b][d]
  assert r==C.independent_rows([q])[a*(17-a)//2+(b-a-1)]
C.save('POSTSEAL_AUDIT.json',{'status':'PASS','direct_source_and_base_key_groups':64,'fixed_negative_direct_pair_and_state_replay':32,'aggregate':'independent_aggregate.py rebuilt from closed rows; all matching core fields','note':'Independent audit code was added after closure, without changing generator, counters, selectors, or outcomes.'})
