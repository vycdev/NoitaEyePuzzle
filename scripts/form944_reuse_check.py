"""After exact reuse optimization: full historical replay and union-set audit."""
from form944_common import *
from form944_search import search_menu
import form944_physical as physical
def main():
 clock('stage3_reuse_replay_before');t=time.monotonic();native=Native();rows=[]
 for A in [27,30]:
  base=Path('/Users/vycdev/code/NoitaEyePuzzle/results/short_rule_crib_20261102/generated');p=base/f'gate_answers/H3_{A}_0_PLANT.json';q=read(p)['packet'];kn=[-1]*1027;kn[:6]=q['plaintext'][0][:6];z=native.search(q['ciphertext'],A,'H3',kn);old=read(base/f'gate_outputs/H3_{A}_0_PLANT.json')['searches'];old=next(r for r in old if any(h['key']==q['key'] for h in r['hits']))
  for f in ['labels','tested_words','count','hits','capped']:assert z[f]==old[f],(A,f)
  rows.append(dict(A=A,historical_H3_fields_exact=True,keys=z['count'],tested_words=z['tested_words'],seconds=z['seconds']))
 # Exact union semantics with overlapping correct entries and a contradictory
 # entry in the same six-letter group, for all six rules and both alphabets.
 unions=[]
 for rule in RULES:
  for A in [27,30]:
   rng=random.Random(944121000+RULES.index(rule)*100+A);pt=[[rng.randrange(A) for _ in range(n)] for n in L];k=sample(A,944122000+RULES.index(rule)*100+A);cipher=physical.physical(pt,k,rule);abc=alphabet(A);texts=[''.join(abc[x] for x in b[:12]) for b in pt];good=[texts[0],texts[1]]+[None]*7;overlap=[texts[0][:10],texts[1][:10]]+[None]*7;bad=good[:];bad[1]=bad[1][:-1]+abc[(pt[1][11]+1)%A];es=[dict(id=i,A=A,prefixes=p) for i,p in enumerate([good,overlap,bad])];z=search_menu(native,cipher,A,rule,es);assert not z['caps'];direct=[]
   for e in es:
    zz=native.search(cipher,A,rule,known(e['prefixes'],A));assert not zz['capped'];direct += [dict(entry_id=e['id'],**h) for h in zz['hits']]
   def sortkey(h):return canon(h)
   assert sorted(z['admitted'],key=sortkey)==sorted(direct,key=sortkey);assert all(h['entry_id']!=2 for h in z['admitted']);assert {h['entry_id'] for h in z['admitted']}=={0,1}
   unions.append(dict(rule=rule,A=A,union_equals_three_direct_searches=True,overlap_ids=[0,1],wrong_keys=0,group_keys=z['admitted_keys']))
 write(R/'REUSE_REPLAY.json',dict(passed=True,historical=rows,unions=unions));charge('stage3_reuse_full_replay_union_controls',time.monotonic()-t);clock('stage3_reuse_replay_complete',unions=len(unions))
if __name__=='__main__':main()
