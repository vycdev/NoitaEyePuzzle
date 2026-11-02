"""Input-only administrative controls; no answer/source access."""
from b2_crib_rung_search import *

def run():
 checkpoint('control_before');t=time.monotonic();q=read(G/'pilot_inputs/pilot_27_0_PLANT.json');native=Native();rows=[]
 for h in q['searches'][:4]:
  s=native.search(q['ciphertext'],q['A'],known=h['known'],cap=0.)
  assert s['count']==0 and s['tested_words']==0 and s['capped']==bool(s['expected_words']);rows.append(dict(id=h['id'],expected_words=s['expected_words'],tested_words=0,capped=s['capped']))
 # Compare lazy production evaluation with physical checker on arbitrary keys;
 # no planted or answer key is imported. All complete legality outcomes agree.
 native.init(q['A']);ca=arr(sum(q['ciphertext'],[]));rng=random.Random(919010999);paired=[]
 for i in range(128):
  k=dict(A=q['A'],w=[rng.randrange(q['A']) for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));po=np.empty(1027,np.int32);w=arr(k['w']);ok=native.lib.eval919(ptr(ca),None,None,0,ptr(w),k['mul'],k['off'],ptr(po));physical=CHECK.physical(q['ciphertext'],k,True);assert bool(ok)==(physical is not None)
  if ok:assert split(po.tolist())==physical
  paired.append(bool(ok))
 write(R/'CONTROLS.json',dict(passed=True,zero_cap_rows=rows,physical_arbitrary_key_pairs=len(paired),complete_legal=sum(paired),seed=919010999,answer_access=False))
 charge('administrative_cap_physical_controls',time.monotonic()-t);checkpoint('control_complete',passed=True)
if __name__=='__main__':run()
