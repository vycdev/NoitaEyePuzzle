print('779_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V,validate779 as Q
def selected_counters():
 clock('validation_selected_counter_before',delivery=True);native();rr=list(rows(G/'main/rows.jsonl'));by={(r['trial'],r['id']):r for r in rr};balance=collections.Counter();selected=set()
 for r in rr:
  if r['id']in PRIMARY and balance[r['id'],r['language']]<8:balance[r['id'],r['language']]+=1;selected.add((r['trial'],r['id']))
  if r['CMm5']:selected.add((r['trial'],r['id']))
 checked=[]
 import validate772 as OldQ
 for q in rows(G/'main/packets.jsonl'):
  key=q['trial'],q['id']
  if key not in selected:continue
  r=by[key];flat=R.ints(sum(q['S'],[]));hs=(R.Hit*4096)();n=Q.DLL.discover779(flat,hs,4096);assert n>=0
  output=(C.c_int64*8)();R.lib.algebra(flat,hs,n,output);fields=['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'];alg=dict(zip(fields,map(int,output)));alg['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][alg.pop('closure_code')]
  for f,x in alg.items():assert r[f]==x,(key,f,x,r[f])
  lag=[0]*64;opps=[0]*64
  for i,j in itertools.combinations(range(9),2):
   fork=next((t for t,(x,y)in enumerate(zip(q['S'][i],q['S'][j]))if x!=y),min(L[i],L[j]))
   assert fork==S.FORK[i,j]
   for d in range(1,65):
    if fork+d<min(L[i],L[j]):opps[d-1]+=1;lag[d-1]+=q['S'][i][fork+d]==q['S'][j][fork+d]
  assert lag==r['lag']and opps==r['opportunities'];assert r['bins']==[sum(lag[a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
  ev,_=B.Q759.distinct_slow(q['S']);assert ev==r['event_bins'];assert OldQ.separate_rank(q['S'])==r['rank_bins']
  graph=Q.independent_detector(q,r);fresh=dict(r,**alg,**graph);fresh['S2']=sum(lag[:32]);fresh['E8']=sum(lag[:8])/fresh['S2']if fresh['S2']else None;fresh['doubles']=sum(x==y for body in q['S']for x,y in zip(body,body[1:]));fresh=V.augment(fresh)
  for f in [*V.EVENTS,'gates','hits','merged_gates','first_failed','first_failed_merged']:assert canon(r[f])==canon(fresh[f]),(key,f)
  checked.append(dict(trial=q['trial'],id=q['id'],language=q['language'],corner=r['CMm5'],counter_hash=digest({f:fresh[f]for f in [*V.EVENTS,'gates','hits','merged_gates','lag','event_bins','rank_bins']})))
 assert len(checked)==len(selected);save('SELECTED_ALL_COUNTERS.json',dict(passed=True,balanced={str(k):v for k,v in balance.items()},blocks=checked,independent_discovery=True,direct_return_bins=True,separate_event_rank=True,all_card_gates=True));checkpoint('validation_selected_counters',passed=True)
def preflight_saved_sources():
 clock('validation_saved_source_attribution_before',delivery=True);native();out={};counts=collections.Counter()
 for slot in [0,1]:
  for q in rows(LANE1/'results/fair_back_text_20261031/generated/main'/('part'+str(slot))/'packets.jsonl'):
   a=q['id']
   if a not in ['R63_BX','R63_W2','K0_W1','K0_F1']or counts[a,slot]>=128:continue
   assert digest(q['pt'])==q['source_hash'];flat=sum(q['pt'],[]);p=plan779(a)
   for group in p['groups']:assert len({flat[x]for x in group})==1
   out.setdefault(a,[]).append([q['trial'],q['source_hash'],q['packet_hash']]);counts[a,slot]+=1
   if all(counts[a,slot]==128 for a in ['R63_BX','R63_W2','K0_W1','K0_F1']):break
 assert all(len(v)==256 for v in out.values());save('SAVED_SOURCE_ATTRIBUTION_AUDIT.json',dict(passed=True,objects=out,n=1024,scope='All256 balanced saved blocks per requested cell: literal source hashes and every full-site source class checked against the saved plaintext before interpreting far-only forced joins.'))
def run():selected_counters();preflight_saved_sources()
