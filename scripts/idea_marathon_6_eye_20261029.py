"""Only authorized Eye access: frozen fingerprints, no key/plaintext fitting."""
import sys
sys.dont_write_bytecode=True
from idea_marathon_6_20261029 import *
from scipy.optimize import linear_sum_assignment
from selection_matched_families_diagnostics_20261028 import diagnostic
def packet_text(S):return str(len(S))+'\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in S)+'\n'
def run():
 verify();start=read('STAGE3_START.json');deadline=start['awake_seconds']+900;clock('3 before native adapter validation')
 cp=subprocess.run(['clang++','-O3','-std=c++17','scripts/idea_marathon_6_null_20261029.cpp','-o',str(GEN/'build/null')],env=ENV,capture_output=True,text=True);assert cp.returncode==0,cp.stderr
 (GEN/'logs/null_build.log').write_text(cp.stdout+cp.stderr)
 # Independent compiled implementation must agree on all previously screened
 # synthetic packets before it reads any Eye-derived array.
 gold={(q['id'],q['trial']):q for q in read('MECHANISMS_ROWS.json')};checks=[]
 for line in (GEN/'mechanisms_packets.jsonl').read_text().splitlines():
  q=json.loads(line);g=gold[q['id'],q['trial']]
  reply=subprocess.check_output([str(GEN/'build/null'),'measure'],input=packet_text(q['S']),env=ENV,text=True,timeout=5);r=json.loads(reply)
  for k in FEATURES:
   assert abs(r[k]-g[k])<.002,(q['id'],q['trial'],k,r[k],g[k])
  assert r['counter_status']=='ok';checks.append(dict(id=q['id'],trial=q['trial'],pass_all=True))
 put('NATIVE_FINGERPRINT_VALIDATION.json',dict(n=len(checks),all_pass=True,checks=checks,checkpoint=clock('3 synthetic native validation checkpoint')))
 # This is the sole raw Eye read in the task. Fixed input was named at freeze.
 raw=(ROOT/'data/derived/messages.json').read_bytes();data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];S=[data[n]['values'][1:] for n in names]
 observed=json.loads(subprocess.check_output([str(GEN/'build/null'),'measure'],input=packet_text(S),env=ENV,text=True,timeout=5));assert observed['counter_status']=='ok'
 put('EYE_FINGERPRINT.json',dict(input=dict(path='data/derived/messages.json',bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),raw_reads=1,names=names,observed=observed,scope='No key or plaintext inferred; all-nine prior exposure; fixed fingerprint only.',checkpoint=clock('3 frozen Eye read checkpoint')))
 (GEN/'stage3/S.json').write_text(json.dumps(S)+'\n')
 opening=[set(range(o+1)) for o in [24,24,24,5,9,5,20,20,20]];blocks=[set() for _ in S]
 for i,a,j,b,n in [(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]:blocks[i].update(range(a,a+n));blocks[j].update(range(b,b+n))
 total=np.array([np.bincount(x,minlength=83) for x in S]);op=np.array([np.bincount([x[t] for t in opening[i]],minlength=83) for i,x in enumerate(S)]);bc=np.array([np.bincount([x[t] for t in blocks[i]-opening[i]],minlength=83) for i,x in enumerate(S)])
 allowed=np.all(bc[:,:,None]<=(total-op)[:,None,:],axis=0)
 for i,x in enumerate(S):
  for t in range(1,len(x)):
   if t-1 in opening[i] and t in blocks[i]-opening[i]:allowed[x[t],x[t-1]]=False
   if t in opening[i] and t-1 in blocks[i]-opening[i]:allowed[x[t-1],x[t]]=False
 assert allowed.diagonal().all();starts=[list(range(83))]
 for chain in range(1,8):
  cost=np.random.default_rng(202610290656+chain*1009).random((83,83));cost[~allowed]=-1e9;a,b=linear_sum_assignment(cost,maximize=True);assert allowed[a,b].all();starts.append(b.tolist())
 completion=[]
 for chain in range(8):
  now=clock('3 null chain '+str(chain)+' before');remaining=deadline-now['awake_seconds']-25
  if remaining<1:break
  ip=GEN/'stage3'/f'chain{chain}.txt';ip.write_text(packet_text(S)+'\n'.join(' '.join(map(str,row.astype(int))) for row in allowed)+'\n'+' '.join(map(str,starts[chain]))+'\n')
  out=GEN/'stage3'/f'chain{chain}.jsonl';err=GEN/'logs'/f'null{chain}.log';ts=time.monotonic()
  with ip.open() as fi,out.open('w') as fo,err.open('w') as fe:
   child=subprocess.Popen([str(GEN/'build/null'),str(chain),'4096',str(remaining)],env=ENV,stdin=fi,stdout=fo,stderr=fe)
   try:rc=child.wait(timeout=remaining+4)
   except subprocess.TimeoutExpired:child.terminate();child.wait(timeout=3);rc=child.returncode
   finally:
    if child.poll() is None:child.terminate();child.wait(timeout=3)
  n=sum(1 for _ in out.open());completion.append(dict(chain=chain,draws=n,exit_code=rc,seconds=time.monotonic()-ts));print(json.dumps(completion[-1]),flush=True)
  if rc or n!=4096:break
 rows=[]
 for chain in completion:
  rows.extend(json.loads(line) for line in (GEN/'stage3'/f"chain{chain['chain']}.jsonl").read_text().splitlines())
 complete=len(rows)==32768 and all(q['counter_status']=='ok' for q in rows);ds={}
 if complete:
  for k in ['passages','max_offsets','closures','noncommuting','position_overlap_breaks','changed_positions']:
   a=np.array([q[k] for q in rows]).reshape(8,4096);d=diagnostic(a);d['constant']=bool(np.ptp(a)==0);d['pass']=bool(not d['constant'] and d['Rhat']<=1.01 and d['bulk_ESS']>=400);ds[k]=d
 certified=complete and all(d['pass'] for d in ds.values())
 comparisons=[];mr=read('MECHANISMS_ROWS.json')
 for candidate in [q for q in read('MECHANISMS.json')['rows'] if q['verdict']=='CANDIDATE']:
  checks=[]
  for k in FEATURES:
   v=[q[k] for q in mr if q['id']==candidate['id']];lo,hi=np.quantile(v,[.05,.95]);obs=observed[k];rawp=pc=None;exlo=exhi=None
   if complete:
    exlo=sum(q[k]<=obs for q in rows);exhi=sum(q[k]>=obs for q in rows);rawp=min(1,2*(1+min(exlo,exhi))/32769);pc=min(1,126*rawp)
   checks.append(dict(feature=k,eye=obs,plant_central90=[float(lo),float(hi)],inside=bool(lo<=obs<=hi),null_lower_exceedances=exlo,null_upper_exceedances=exhi,null_two_sided_p=rawp,corrected_p=pc))
  inside=all(q['inside'] for q in checks);outside=any(q['corrected_p'] is not None and q['corrected_p']<.05 for q in checks)
  comparisons.append(dict(id=candidate['id'],inside_every_plant_feature=inside,outside_null_feature=outside,signal=bool(inside and outside and certified),features=checks))
 put('EYE_COMPARISON.json',dict(status='CERTIFIED' if certified else 'UNCERTIFIED',N=len(rows),complete=complete,chains=completion,diagnostics=ds,comparisons=comparisons,smallest_attainable_corrected_p=252/32769,signals=sum(q['signal'] for q in comparisons),sampler='Native target-equivalent port of preserved symmetric matching/residual sampler; independent RNG, eight dispersed starts; empirical diagnostics, not finite-time proof.',checkpoint=clock('3 frozen comparison checkpoint')))
 print(json.dumps(dict(status='CERTIFIED' if certified else 'UNCERTIFIED',N=len(rows),signals=sum(q['signal'] for q in comparisons),inside=[q['id'] for q in comparisons if q['inside_every_plant_feature']],diagnostics=ds),indent=2))
if __name__=='__main__':run()
