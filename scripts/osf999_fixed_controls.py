from osf999_common import *
from osf999_fixed_partition import partition
def main():
 rows=[]
 for old in read(R/'FREE_EXACT_POSITIVE_CONTROLS999.json')['rows']:
  i=old['index'];rng=random.Random(999000200+i);allowed=[rng.sample(range(5),2)for _ in range(5)];row=[];x=0
  for t in range(40):x=rng.choice(allowed[x]);row.append(x)
  k=old['minimum'];z=partition([row],2,k,999080000+i,3);assert 'partition'in z,(i,z);bad=partition([row],2,k-1,999081000+i,3)if k>1 else None
  if bad is not None:assert bad['status']=='INFEASIBLE',(i,bad)
  rows.append(dict(index=i,exact_minimum=k,at_minimum=z['status'],below_minimum=bad['status']if bad else'no positive lower r',seconds=z['seconds']+(bad['seconds']if bad else 0)))
 write(R/'FIXED_PARTITION_CONTROLS999.json',dict(label='PASS',rows=rows,source_sha256=sha(ROOT/'scripts/osf999_fixed_partition.py')))
 print(canon(dict(cases=len(rows),label='PASS')))
if __name__=='__main__':stage('stage2_fixed_partition_controls',main)
