import os
for x in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json,pathlib,hashlib,collections,sys,math
import census708 as c
D=c.D;src=c.SRC;inputs=json.load(open(src/'INPUTS.json'));pins=[]
for record in inputs['code']+inputs['books']:
 e=record['copy'];p=src.parent.parent/e['path'];b=p.read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'];pins.append(e)
jobs=json.load(open(c.P/'jobs.json'));packets=list(c.readlines(c.P/'packets.jsonl'));by={(p['trial'],p['id']):p for p in packets};trials=list(dict.fromkeys(q['trial'] for q in jobs));assert len(jobs)==1280 and len(trials)==256
for t in trials:
 qs=[q for q in jobs if q['trial']==t];assert [q['id'] for q in qs]==c.ROLES[:5]
 assert all(q['stage']=='pilot' for q in qs)
 for q in qs:
  p=by[t,q['id']];assert all(p[k]==v for k,v in q.items())
  assert (t,q['id']+'_NULL') in by if q['null'] else (t,q['id']+'_NULL') not in by
 assert all(q['null']==(t in trials[:64] and q['id'] in c.ROLES[:3]) for q in qs)
rows=list(c.readlines(D/'generated/own_rows.jsonl'))
# Allocation fixtures are serialized and use the exact actual role/book/language allocation.
fixture=[dict(id=r['id'],trial=r['trial'],book=r['book'],language=r['language']) for r in rows]
counters=collections.Counter()
for r in fixture:
 key=(r['id'],r['language']);i=counters[key];counters[key]+=1;r['J']=i;r['x']=i
assert all(abs(c.strat([r for r in fixture if r['id']==role],'x',['language'])[0]-1)<1e-12 for role in c.ROLES)
for r in fixture:
 i=r['J']%4;arm=c.ROLES.index(r['id']);r['J']=i+100*arm;r['x']=[2,4,1,3][i]+100*arm
serialized=json.loads(json.dumps(fixture,sort_keys=True));assert abs(c.strat(serialized,'x',['id','language'])[0])<1e-12
assert c.corr([r['J'] for r in serialized],[r['x'] for r in serialized])>.9
# Explicit defective consumer functions, exercised on serialized inputs.
def denominator_fault(r):return sum(r['hits'])/len(r['opportunities'])
def pooling_fault(rs):return c.corr([r['J'] for r in rs],[r['x'] for r in rs])
def swapped_key_fault(d,k):return d.get((k[1],k[0]))
def zero_fault(a,b):return c.corr(a,b) or 0
z=json.loads('{"hits":[2,4],"opportunities":[3,3]}');assert denominator_fault(z)!=sum(z['hits'])/sum(z['opportunities'])
assert pooling_fault(serialized)!=c.strat(serialized,'x',['id','language'])[0]
assert swapped_key_fault({('K0',1):5},('K0',1)) is None
assert zero_fault([1,1],[1,2])==0 and c.corr([1,1],[1,2]) is None
missing=[dict(id='a',language='en',J=1,x=None),dict(id='a',language='en',J=2,x=1)];assert c.strat(missing,'x',['language'])[0] is None
# Actual null intersection identity is equal across the three arms.
nullsets=[{t for t,k in by if k==a+'_NULL'} for a in c.ROLES[:3]];assert len(nullsets[0])==64 and nullsets[0]==nullsets[1]==nullsets[2]==set(trials[:64])
receipt=dict(status='PASS',code_and_book_pins=pins,jobs=1280,carriers=len(packets),identities_and_null_parentage='PASS',common_null_intersection=64,serialized_actual_allocation_fixture='PASS',rank_fixture_rho=1,arm_mean_only_rank_centered=0,missing_metric='undefined',actual_fault_consumers=['denominator','pooling','tuple key swap','constant to zero'],timing_qualification='These extended serialization and faulty-consumer checks were run after the census; initial pre-pilot controls were narrower.')
(D/'AUDIT.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
