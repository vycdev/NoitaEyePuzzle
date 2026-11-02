"""Authenticate exposed comparisons from permitted metadata only."""
from common878 import *
from metrics878 import cycles
from sb878 import merge_passages
clock('comparator_before')
paths=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json']
m,p,s,g=[read(ROOT/x)for x in paths];z=m['passage_only'];bins=s['bins'];gaps=[g['pooled'][str(k)]for k in range(2,13)];wins=[(h['i'],h['j'],h['offset'],h['start'],h['end'])for h in p['passages']];merged=merge_passages();S2=sum(bins[:4]);cl,ex=cycles(wins);cm,em=cycles(merged)
r=dict(gaps=gaps,bins=bins,S2=S2,E8=sum(bins[:2])/S2,Omega=sum(gaps[1::2])/sum(gaps),R=z['positions_constrained'],J=z['nontrivial_classes'],largest=max(map(int,z['class_size_histogram'])),M=len(merged),passages=len(wins),closures=cl,closures_m=cm)
assert r==dict(gaps=[5,9,26,11,12,12,11,18,11,10,7],bins=[4,11,17,34,17],S2=66,E8=15/66,Omega=60/132,R=363,J=111,largest=5,M=12,passages=18,closures=69,closures_m=7)
assert ex and em
write(D/'EYE_COMPARATOR.json',dict(status='PASS',values=r,inputs=[dict(path=x,sha256=sha(ROOT/x))for x in paths],raw_eye_read_or_hash=False,scope='metadata only, no cipher-map algebra recomputation'))
checkpoint('comparator_complete')
