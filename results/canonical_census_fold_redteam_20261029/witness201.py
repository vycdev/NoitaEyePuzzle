import json,sys,math,datetime,hashlib,collections,fractions
from pathlib import Path
from score201 import physical,lag_second,marginal_second
from verifier201 import mismatch
from aggregate201 import REF
R=Path(__file__).parent;G=R/'generated';P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl')
ours={x['uid']:x for x in map(json.loads,(G/'ROWS.jsonl').open())};old={x['uid']:x for x in map(json.loads,P.open())};w=[]
for uid,a in ours.items():
 b=old[uid];v=a['score']
 for field in ('b','flatness'):
  reference=REF[field]
  if (v[field]<=reference)!=(b[field]<=reference):
   w.append({'uid':uid,'field':field,'our_value':v[field],'reference_value':reference,'step172_value':b[field],'delta':v[field]-b[field],'our_less_equal':v[field]<=reference,'step172_less_equal':b[field]<=reference})
requested={x['uid'] for x in w};found={};pins=json.loads((R/'ALLOWLIST.json').read_text())
def cid(source,phase,q):return '|'.join([source,'fresh' if phase=='main' else phase,q['id'],'none' if q.get('control') is None else 'shuffle' if q['control'] else 'original',str(q['trial'])])
for pin in pins:
 path=pin['path']
 if not path.endswith('packets.jsonl'):continue
 source=Path(path).parents[1].name.removesuffix('_20261029');phase=Path(path).name.split('_')[0]
 for line in open(path):
  q=json.loads(line);uid=cid(source,phase,q)
  if uid not in requested:continue
  v=ours[uid]['score'];co,op=lag_second(q['S']);span=((0,4),(4,8),(8,16),(16,32));cb=[sum(co[a:b]) for a,b in span];ob=[sum(op[a:b]) for a,b in span]
  found[uid]={'physical_decode_exact':physical(q)==q['pt'],'second_lag_exact':co==v['lag_counts'] and op==v['opportunities'],'second_marginals_match':not mismatch(marginal_second(cb,ob),v['marginals'])}
  for z in [z for z in w if z['uid']==uid]:
   opening=(24,24,24,5,9,5,20,20,20);values=[v for i,msg in enumerate(q['S']) for v in (msg[opening[i]:] if z['field']=='b' else msg)];N=len(values);sq=sum(n*n for n in collections.Counter(values).values());exact=fractions.Fraction(83*sq-N*N,N);z['exact_rational']=str(exact);z['rounded_rational_equals_step172']=float(exact)==z['step172_value']
for x in w:x.update(found.get(x['uid'],{'missing_packet':True}))
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'discrepancies':len(w),'unique_packets':len(requested),'all_witnesses_decoded':len(found)==len(requested) and all(all(v.values()) for v in found.values()),'witnesses':w,'explanation':'Inclusive counts compare IEEE floating values exactly; tolerable last-bit differences can put a mathematically tied rational scalar on opposite sides of its published floating reference. The frozen rank implementation has not been changed or rerun.'}
(R/'RANK_WITNESS_201.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
