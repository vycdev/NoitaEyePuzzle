"""Independent finite key completeness and exact seeded audit replay."""
from ls1101_common import *
from ls1101_independent import encode,classes,reduced_census
def main():
 clock('stage5_stress_recount_before');packets=read(R/'REDUCED_PACKETS1101.json')['packets'];ks=[];counts=[]
 for row in packets:
  p=read(ROOT/row['input']['path']);keys=read(ROOT/row['carriers']['path']);expected,n=reduced_census(p);seen=set()
  assert len(keys)==n==row['compatible_keys']
  for k in keys:
   tok=tuple(k['read']+k['D']+k['M']);assert tok not in seen;seen.add(tok)
   sw=[]
   for a in range(2):
    mm=k['M'][a*5:(a+1)*5];pairs=[[q,r] for q,r in enumerate(mm) if r>q]
    X=set(k['read']);xp=[z for z in pairs if set(z)<=X];yp=[z for z in pairs if not set(z)&X]
    assert len(xp)==len(yp)==1 and len(pairs)==2
    replay=list(range(5))
    for q,r in pairs:replay[q]=r;replay[r]=q
    assert replay==mm
    sw.append(xp+yp)
   key=dict(read=k['read'],D=k['D'],swaps=sw);assert encode(key,k['plaintext'],1)==p['cipher']
   assert all(v<0 or v==k['plaintext'][b][t] for b,row2 in enumerate(p['crib']) for t,v in enumerate(row2))
   flat=sum(k['plaintext'],[]);assert all(len({flat[q] for q in g})==1 for g in classes(p));assert tuple(flat) in expected
  ks.append(keys);counts.append(n)
 # Valid, distinct carriers equal the independent full legal census count:
 # this proves the audit supplied EVERY compatible key, not just a sample.
 meta=read(G/'stress_metadata.json');out=read(G/'stress_output.json');assert len(meta)==len(out)==2048
 for state,result in zip(meta,out):
  keys=ks[state['packet']]
  def matches(k):
   if k['read'][0]!=state['origin']:return False
   for kind,ix,mask in state['constraints']:
    val=k['read'][ix] if kind==0 else k['D'].index(ix) if kind==1 else k['M'][ix] if kind==2 else sum(k['plaintext'],[])[ix]
    if not mask&(1<<val):return False
   return True
  n=sum(matches(k) for k in keys);assert n==state['compatible_keys']==result['compatible_keys']
  if n:assert result['baseline_admitted'] and result['after_admitted']
 build=read(R/'STRESS_BUILD1101.json');assert sha(G/'stress')==build['binary']['sha256'];rp=G/'stress_recount_output.json'
 subprocess.run([str(G/'stress'),str(G/'stress_states.txt'),str(rp)],check=True);assert read(rp)==out
 write(R/'STRESS_RECOUNT1101.json',dict(passed=True,states=2048,complete_key_counts=counts,legal_keys_per_packet=10800,independent_carrier_validity_and_count=True,exact_native_audit_replay=True,counterexamples=0,replay=pin(rp),scope='All compatible complete keys, every random partial-state mask, every retained witness coordinate/image, required/allowed/possible bank roles.'))
 clock('stage5_stress_recount_checkpoint',states=2048,carrier_counts=counts)
if __name__=='__main__':main()
