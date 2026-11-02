"""Authenticate exposed comparator scalars using only four allowed receipts."""
from common876 import *
from observer876 import closures,merge
from pipeline876 import joint
clock('eye_comparator_before')
paths=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']
m,p,s,g=[read(ROOT/x)for x in paths]
w=[[h['i'],h['j'],h['offset'],h['start'],h['end']]for h in p['passages']]
gaps=[g['pooled'][str(k)]for k in range(2,13)];bins=s['bins'];S2=sum(bins[:4]);z=m['passage_only']
r=dict(gaps=gaps,bins=bins,S2=S2,E8=sum(bins[:2])/S2,Omega=sum(gaps[1::2])/sum(gaps),R=z['positions_constrained'],J=z['nontrivial_classes'],largest=max(map(int,z['class_size_histogram'])),M=len(merge(w)),closures=closures(w),closures_m=closures(merge(w)))
r['LATE5']=45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24;r['JOINT51']=joint(r)
assert r==dict(gaps=[5,9,26,11,12,12,11,18,11,10,7],bins=[4,11,17,34,17],S2=66,E8=15/66,Omega=60/132,R=363,J=111,largest=5,M=12,closures=69,closures_m=7,LATE5=True,JOINT51=True)
used={x['body']for group in z['classes']for x in group};confined=all(any({x['body']for x in group}<=node for node in [{0,1,2},{4,6,7,8}])for group in z['classes'])
assert {3,5}.isdisjoint(used)and confined
write(D/'EYE_COMPARATOR.json',dict(status='PASS',values=r,all_confined=confined,W2W3_unused=True,full_mask_receipt=s['full_E1W1_mask_survives'],inputs=[dict(path=x,sha256=sha(ROOT/x))for x in paths],raw_eye_reads=0,raw_eye_hashes=0,EW='Rounded thresholds .276/.088/-.025 supplied in owner task; exact scalars absent from these receipts, no new Eye measurement.',CMm5='Synthetic event reported; Eye map-algebra gates not recomputed from metadata-only receipts.',flatness='No exact Eye label inventory in allowed receipts; synthetic descriptive benchmark only.'))
checkpoint('eye_comparator_complete',JOINT51=True,closures=69)
