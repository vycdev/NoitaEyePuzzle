"""Supplemental exact structural scope audit on the four excluded originals.
Not a horizon test, new cohort, gate repair, or choice of sampler/statistic.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import json,sys
from fractions import Fraction as F
from pathlib import Path
from reference import metadata,OPEN
from exact import partial
D=Path(__file__).resolve().parent
rows=[];N=83;W=2**32;counts=[((i+1)*W+N-1)//N-(i*W+N-1)//N for i in range(N)]
source=Path(sys.argv[1]) if len(sys.argv)>1 else D/'generated/pilot/raw.jsonl'
output=Path(sys.argv[2]) if len(sys.argv)>2 else D/'PRODUCTION_QUOTIENT_SCOPE.json'
for line in source.read_text().splitlines():
 group=json.loads(line);p=group['original'];B,M,U=metadata(p);V=sorted(set(range(N))-U);c=dict(N=N,S=p['S'],OPEN=OPEN,H=p['H']);full=group['nulls'][0]['null_receipt']['P'];assert partial(c,full) is not None
 r=dict(trial=p['trial'],U_size=len(U),untracked_domains=V,untracked_weight_classes={str(w):[i for i in V if counts[i]==w] for w in sorted({counts[i] for i in V})},witness=None)
 if len({counts[i] for i in V})<=1:r['scope']='LUMPABLE_IID_FLOOR_WORD: sufficient condition, all hidden domain weights equal (including no hidden domains)'
 else:
  for b in V:
   others=[d for d in V if counts[d]!=counts[b]]
   if not others:continue
   d=others[0];pp=full[:];pp[b],pp[d]=pp[d],pp[b];assert partial(c,pp) is not None
   for a in sorted(U-M):
    z=full[:];z[a],z[b]=z[b],z[a]
    if partial(c,z) is None:continue
    zz=pp[:];zz[a],zz[d]=zz[d],zz[a];assert partial(c,zz) is not None
    assert [full[v] for v in sorted(U)]==[pp[v] for v in sorted(U)] and [z[v] for v in sorted(U)]==[zz[v] for v in sorted(U)]
    r['witness']=dict(P=full,P_prime=pp,tracked_domain=a,hidden_domains=[b,d],unused_image=full[b],probabilities=[str(F(2*counts[a]*counts[b],W*W)),str(F(2*counts[a]*counts[d],W*W))],difference=str(F(2*counts[a]*(counts[b]-counts[d]),W*W)))
    break
   if r['witness']:break
  r['scope']='NOT_STRONGLY_LUMPABLE_IID_FLOOR_WORD' if r['witness'] else 'UNKNOWN: mixed hidden weights, no local witness in this endpoint; no general lumpability inference'
 rows.append(r)
result=dict(scope='post-pilot supplemental structural audit only; does not change frozen pilot gate, horizon, source, detector, or numerical inference',rows=rows)
output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print([(r['trial'],r['U_size'],r['scope']) for r in rows])
