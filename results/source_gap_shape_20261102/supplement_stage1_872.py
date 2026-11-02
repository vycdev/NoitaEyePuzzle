from common872 import *
from kernel872 import expected_counts
import numpy as np

def main():
 clock('stage1_iid_supplement_before');keys={};rows=[]
 for line in(G/'stage1_packets.jsonl').open():
  p=json.loads(line);r=p['row'];keys[r['A'],r['fixed_key']]=p['key'];rows.append(r)
 pred={tag:expected_counts(k,4)[1:].tolist()for tag,k in keys.items()};groups={}
 for A in [27,30]:
  rr=[r for r in rows if r['A']==A];mean=np.mean([pred[A,j]for j in range(4)],axis=0);observed=np.mean([r['gaps']for r in rr],axis=0);H=np.mean([r['path_benchmark']for r in rr],axis=0)
  groups[str(A)]=dict(exact_finite_iid_gaps=mean.tolist(),source_gaps=observed.tolist(),source_transport_uniform_reader_benchmark=H.tolist(),source_minus_exact_iid=(observed-mean).tolist(),transport_distribution_effect=(H-mean).tolist(),reader_alignment_effect=(observed-H).tolist(),needed_correction_at_measured_H=31-float(2*H[0]+H[1]))
 write(D/'STAGE1_IID_SUPPLEMENT.json',dict(groups=groups,scope='Exact finite-reset expected_counts from869, including all startup clocks. The path benchmark conditions on actual source action histories; source minus iid separates transport-law and joint-reader alignment effects.'));checkpoint('stage1_iid_supplement_complete',keys=len(keys))

if __name__=='__main__':main()
