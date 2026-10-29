import json,sys,hashlib,collections
out={};current=None;hset=[];all_hash=[]
with open(sys.argv[1]) as f:
 for line in f:
  r=json.loads(line)
  if r['kind']=='original':
   S=r['S'];current=(r['trial'],r['id']);union=[set() for _ in S];multiplicity=[collections.Counter() for _ in S]
   for h in r['H']:
    assert h['end']-h['start']==h['other_end']-h['other_start']==h['length'] and h['other_start']-h['start']==h['offset']
    for b,s,e in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:
     assert 0<=s<e<=len(S[b]);union[b].update(range(s,e));multiplicity[b].update(range(s,e))
   hset=r['H'];out[str(current)]={'protected_union_sites':sum(map(len,union)),'overlapped_sites':sum(sum(v>1 for v in c.values()) for c in multiplicity),'outside_same_diagonal':0,'outside_but_fully_in_union':0,'outside_touches_unprotected':0,'outside_wholly_unprotected':0}
  else:
   d=out[str(current)];all_hash.append(hashlib.sha256(json.dumps(r['S'],separators=(',',':')).encode()).hexdigest())
   for h in r['H']:
    same=[x for x in hset if x['i']==h['i'] and x['j']==h['j'] and x['offset']==h['offset']]
    if any(x['start']<h['end'] and h['start']<x['end'] for x in same):continue
    d['outside_same_diagonal']+=1
    positions=[t in union[b] for b,s,e in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])] for t in range(s,e)]
    if all(positions):d['outside_but_fully_in_union']+=1
    else:d['outside_touches_unprotected']+=1
    if not any(positions):d['outside_wholly_unprotected']+=1
print(json.dumps({'groups':out,'global_null_hashes':len(all_hash),'global_distinct':len(set(all_hash))},indent=2))
