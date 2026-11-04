"""Separate semantic source audit: catalogue candidates are not used books."""
from geo998_sources import *
SKIP={'candidate_order','candidates','excluded_ids','excluded_hashes','real_indices','decoy_indices','null_indices','schedule','indices','wrong','selection_trace'}
def strip(x):
 if isinstance(x,dict):return{k:strip(v)for k,v in x.items()if k not in SKIP}
 if isinstance(x,list):return[strip(v)for v in x]
 return x

def actual_inventory():
 ids,hs,base=inventory();actual_ids=set();actual_hashes=set();rows=[]
 for r in base:
  p=r['path']
  if any(token in Path(p).name for token in ['SOURCE_ALL_IDS','SOURCE_INVENTORY','SOURCE_PLAN','SOURCE_SUPPLEMENT_PLAN']):continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);x=json.loads(raw);a,b=meta(strip(x));actual_ids|=a;actual_hashes|=b
  rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),ids=sorted(a),hashes=sorted(b)))
 return actual_ids,actual_hashes,rows,dict(initial_catalogue_inclusive_ids=len(ids),source_semantic_ids=len(actual_ids),excluded_candidate_fields=sorted(SKIP),excluded_metadata_only_lists=['SOURCE_ALL_IDS','SOURCE_INVENTORY','SOURCE_PLAN','SOURCE_SUPPLEMENT_PLAN'],rule='Disjoint from actual source books and explicit reservations. A published catalogue and an undrawn candidate list are discovery metadata, not used sources. Actual book registries/freshness/freeze records remain in the union; excluded-hash history is reconstructed from source registries. This semantic correction is fixed before anyA30plant.')
if __name__=='__main__':
 ids,hs,rows,policy=actual_inventory();write(G/'A30_actual_source_inventory998.json',rows);write(R/'SOURCE_AUDIT_POLICY998.json',policy);print(policy)
