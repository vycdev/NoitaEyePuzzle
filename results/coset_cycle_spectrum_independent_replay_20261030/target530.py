import json,hashlib,datetime,sys
from pathlib import Path
K=(-5,1,2,8); P=Path(__file__).resolve().parent
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/coset_finite_cycle_certificates_20261029/TARGET.json')
x=json.loads(src.read_text()); cert=x['certificate']; edges=cert['edges']; cs=cert['components']; arrows=set()
for a,b,e,i,j,z in edges:
 assert i!=j and e==K[j]-K[i]; arrows.add((j,a,z));arrows.add((i,b,z))
for c in cs:
 for w in c['eliminations'].values():
  if w['kind']=='outputs': arrows.add(tuple(w['a']));arrows.add(tuple(w['b']))
counts=[sum(i==j for i,a,z in arrows) for j in range(4)]
for i in range(4):
 arr=[(a,z) for j,a,z in arrows if i==j]; assert len({a for a,z in arr})==len(arr) and len({z for a,z in arr})==len(arr)
checked=0; sites=set(); groups=[]
for c in cs:
 root=c['root']; vals={}
 for key,path in c['paths'].items():
  u=root;t=0
  for idx,sgn in path:
   a,b,e,i,j,z=edges[idx]; assert (j,a,z) in arrows and (i,b,z) in arrows and e==K[j]-K[i] and sgn in (-1,1)
   assert u==(a if sgn==1 else b); u=b if sgn==1 else a;t+=sgn*e
  assert u==int(key); vals[u]=t
 assert root in vals and not sites.intersection(vals); sites.update(vals)
 assert {int(k):v for k,v in c['potentials'].items()}==vals
 for ds,w in c['eliminations'].items():
  d=int(ds); kind=w['kind']
  if kind=='sites':
   a=w['x'];b=w['y'];assert a!=b and a in vals and b in vals and (vals[a]-vals[b])%d==0
  elif kind=='outputs':
   i,a,z=w['a'];j,b,v=w['b'];assert (i,a,z) in arrows and (j,b,v) in arrows and a in vals and b in vals
   assert (z==v)!=((vals[a]+K[i]-vals[b]-K[j])%d==0)
  elif kind=='edge':
   a,b,e,i,j,z=edges[w['edge']]; assert a in vals and b in vals and (vals[b]-vals[a]-e)%d
  else: raise AssertionError(kind)
  checked+=1
 assert sorted(map(int,c['eliminations']))==[d for d in range(1,84) if d not in c['admissible']]
 groups.append({'sites':sorted(vals),'admissible':c['admissible'],'eliminated':sorted(map(int,c['eliminations']))})
assert x['records']==[1,2,3,4]
assert x['general']==('REFUTED' if any(not c['admissible'] for c in cs) else 'UNRESOLVED')
assert x['single_83_cycle']==('REFUTED' if any(83 not in c['admissible'] for c in cs) else 'UNRESOLVED')
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_git_blob':'ea1a610a7ee07651246839ff29789ddd52c8822b','record_identifiers':x['records'],'expected_map_sizes':[20,21,22,20],'distinct_certificate_provenance_arrows':counts,'component_count':len(cs),'site_count':len(sites),'stored_elimination_witnesses_conditionally_checked':checked,'stored_conclusions':[x['general'],x['single_83_cycle']],'limitation':'Arrow evidence is extracted from the same certificate being checked, not original map records. Missing arrows prevent an independent full spectrum and original-arrow certificate verification. No original MAPS file or other packet accessed.','components':groups}
(Path(sys.argv[1]) if len(sys.argv)>1 else P/'TARGET_PARTIAL.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
