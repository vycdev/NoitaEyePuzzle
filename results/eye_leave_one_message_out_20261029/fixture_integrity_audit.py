#!/usr/bin/env python3
import copy,hashlib,importlib.util,json,pathlib
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';spec=importlib.util.spec_from_file_location('fixed',P/'continuation_fixed_mask.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
S=[[((17*i+11*t+t*t)%83) for t in range(100)] for i in range(9)]
S[0]=[(t*7+t*t)%83 for t in range(100)];S[1]=S[0][:1]+[(S[0][1]+1)%83]+[(S[0][t] if 10<=t<23 else (S[0][t]+2)%83) for t in range(2,100)]
S[2]=[(t*t+3*t)%83 for t in range(100)];S[3]=[(x+19)%83 for x in S[2]]
rows=m.build(S);out=[];p=G/'integrity_fixture.json'
for name,mut in [('complete',lambda q:None),('scalar',lambda q:q[0]['primary'].__setitem__('b',q[0]['primary']['b']+1)),('omitted',lambda q:q.pop()),('duplicate',lambda q:q[0]['detector'].append(q[0]['detector'][0])),('stale_endpoint',lambda q:q[0]['primary_masks']['0'].append(99))]:
 q=copy.deepcopy(rows);mut(q);m.dump(p,m.encode(q));content=p.read_bytes();digest=hashlib.sha256(content).hexdigest();assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
 status=m.finalize(S,p);assert status==('COMPLETE' if name=='complete' else 'DISCREPANCY');out.append({'case':name,'fresh_sha256':digest,'hash_matches':True,'semantic_status':status})
assert m.finalize(S,G/'missing_fixture.json')=='INCOMPLETE'
(P/'FIXTURE_INTEGRITY.json').write_text(json.dumps({'status':'PASS','checks':out,'missing_file':'INCOMPLETE'},indent=2)+'\n')
