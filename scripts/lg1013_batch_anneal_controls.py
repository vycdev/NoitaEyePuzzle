import sys;sys.dont_write_bytecode=True
from lg1013_batch import *
def main():
 clock('batch_anneal_controls_begin');summaries=[];records=[]
 for A,i in [(27,0),(30,1)]:
  with Batch(A)as b:
   p=packet995(G/f'inputs/control_whole_a1_p{i}.in');_,warm=b.solve(f'control_batch_anneal_warm_A{A}',p,1);summaries.append(warm)
   name=f'ladder_A{A}_r0_a2_p2_plant';p=packet995(G/f'inputs/{name}.in');got,s=b.solve(f'control_batch_anneal_A{A}',p,2);summaries.append(s);old=[json.loads(z)for z in(G/f'outputs/{name}.jsonl').read_text().splitlines()][:-1]
   fields=['keyword','q','nodes_at_emit','evaluations_at_emit'];assert [{k:h[k]for k in fields}for h in got]==[{k:h[k]for k in fields}for h in old]
   assert all(verify(h,p)is not None for h in got);records.append(dict(A=A,first_witness_identical=True,evaluations=got[0]['evaluations_at_emit'],physical_reencryption=True))
 seal('BATCH_ANNEAL_CONTROLS_SEAL1013.json',summaries);write(R/'BATCH_ANNEAL_CONTROLS1013.json',dict(status='PASS',records=records));clock('batch_anneal_controls_complete')
if __name__=='__main__':main()
