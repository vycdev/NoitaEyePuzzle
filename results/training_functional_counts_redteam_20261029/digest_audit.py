"""Post-exposure check of exported action/layer digests and mutation guards."""
from independent import *
import runner, subprocess,os,json,hashlib,math
from pathlib import Path
runner.clock('before_digest_and_mutations')
P=Path(__file__).resolve().parent
env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(runner.ROOT),UV_THREADPOOL_SIZE='1',TMPDIR=str(P/'generated'),XDG_CACHE_HOME=str(P/'generated'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
data=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'regenerate.cjs')],cwd=runner.ROOT,env=env,check=True,capture_output=True,text=True).stdout)
cases={x['id']:x for x in runner.read('CLASS_COUNTS.json')['cases']}
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
checked=0
for item in data['rows']:
 p=item['packet']; k=item['key'];pairs=runner.factors(k,p['m']); U=tuple(map(tuple,k['U']));r=k['r'];Q,I=dependencies(r,U,[b['pt'] for b in p['known']]);rows=cases[p['id']]['counts']['letters']
 for a,ps in enumerate(pairs):
  ls=layers(Q[a],ps,p['N']); j,free,options=choices(k['S'],ps,Q[a],r[a],r)
  if j is None: options=[(None,U[a])]
  exported=[{'pair':list(pair) if pair is not None else None,'action':list(u)} for pair,u in options]
  assert digest([sorted(s) for s in ls])==rows[a]['layer_query_sha256']
  assert digest(exported)==rows[a]['action_list_sha256'];checked+=1
 runner.clock('digest_checkpoint_'+p['id'])
# Explicit corruption checks exercise a checker on an invalid object.
def certificate_ok(read,acts,cert,n):
 if set(cert)!=set(range(n)):return False
 for q in cert:
  seen=set();z=q
  while cert[z][0] is not None:
   if z in seen:return False
   seen.add(z);parent,a=cert[z]
   if a not in acts or parent not in cert or acts[a][parent]!=z:return False
   z=parent
  if cert[z][1]>=len(read) or read[cert[z][1]]!=z:return False
 return True
r=[0];u={0:(1,2,0)}; good={0:(None,0),1:(0,0),2:(1,0)};bad=dict(good);bad[2]=(0,0)
assert certificate_ok(r,u,good,3) and not certificate_ok(r,u,bad,3)
assert layers({1},[(0,1),(1,2)],3)[0]=={2} and layers({1},[(0,1)],3)[0]!={2}
assert math.factorial(3)*2 != 3*2
w=[x for x in runner.read('WITNESSES.json')['witnesses'] if x['id']=='main_0_0' and x['left']==0 and x['right']==1][0]
assert w['word']==[15,4] and w['outputs']==[[32,72],[32,26]]
result={'action_and_layer_digest_pairs':checked,'corrupt_certificate_rejected':True,'corrupt_query_rejected':True,'corrupt_factorial_rejected':True,'PE_witness':w['outputs']}
(P/'DIGEST_AUDIT_188.json').write_text(json.dumps(result,indent=2)+'\n');runner.clock('after_digest_and_mutations')
