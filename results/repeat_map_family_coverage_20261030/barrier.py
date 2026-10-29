import json,copy,random,hashlib
from pathlib import Path
from study import *
clock('before_fault_barrier',1200)
groups=[pack(354000001)];rs=records(groups);path=G/'barrier.jsonl';save(path,rs);ids=[354000001];finalizer(path,ids,groups)
fail=[]
def test(name,items,gg=groups):
 p=G/'fault.jsonl';save(p,items)
 try:finalizer(p,ids,gg)
 except (AssertionError,ValueError,KeyError,IndexError):fail.append(name)
 else:raise AssertionError(name)
def reseal(q):return {'row':q,'sha256':sha(q)}
test('missing',rs[:-1]);test('duplicate',rs+[rs[0]])
q=copy.deepcopy(rs);idx=next((i for i,x in enumerate(q) if x['row']['H']),None)
if idx is None:raise RuntimeError('fixture contains no passage; cannot rehearse endpoint fault')
a=q[idx]['row'];a['H'][0]['end']+=1;q[idx]=reseal(a);test('rehashed endpoint',q)
q=copy.deepcopy(rs);a=q[0]['row'];a['graph']['opening']=a['graph']['passage'];q[0]=reseal(a);test('wrong layer',q)
q=copy.deepcopy(rs);a=q[idx]['row'];a['graph']['passage']['classes'][0][0]=[99,99];q[idx]=reseal(a);test('class membership',q)
wrong=copy.deepcopy(groups);wrong[0]['factory']=factory(354000002);test('full packet seed substitution',rs,wrong)
# Relabel the entire carrier with a fixed fresh bijection.
r=random.Random(354000003);perm=list(range(83));r.shuffle(perm);S=groups[0]['arms']['K0'];H=fast([S])[0];T=[[perm[x] for x in s] for s in S];J=fast([T])[0];assert metrics(S,H)['passage']==metrics(T,J)['passage']
result={'failures_rejected':fail,'global_bijection_graph_identical':True,'fixture_records':len(rs)}
(O/'BARRIER.json').write_text(json.dumps(result,indent=2)+'\n');clock('after_fault_barrier');print(json.dumps(result))
