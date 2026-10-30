import itertools,json,hashlib
from anatomy import detect,triangle_records,summarize

def h(i,j,start,end,offset,arrows):return dict(i=i,j=j,start=start,end=end,offset=offset,arrows=arrows)
# Exhaust all binary words at lengths 0..5; relax thresholds to exercise geometry.
words=[p for n in range(6) for p in itertools.product(range(2),repeat=n)]
n=0
for a in words:
 for b in words:
  S=[a,b]
  assert detect(S,1,4,0)==detect(S,1,4,0,True);n+=1
# Nonzero signed offsets, half-open touching and threshold support.
for k in (24,25,26):
 S=[list(range(40)),list(range(40)),list(range(40))]
 arrows=[[i,i] for i in range(40)]
 H=[h(0,1,0,k,1,arrows),h(1,2,1,k+1,1,arrows),h(0,2,0,k,2,arrows)]
 # Maps are abstract instruments here, not physical exact passages.
 z=summarize(S,H);assert z['max_support']==k and z['sixth_floor']==(k>=25)
 H[1]['start']=k+1;assert not triangle_records(S,H)
# Abstract inconsistent maps: deliberately not a physical exact triangle.
S=[list(range(26))]*3;ar=[[i,i] for i in range(26)]
H=[h(0,1,0,26,0,ar),h(1,2,0,26,0,ar),h(0,2,0,26,0,[[i,(i+1)%26] for i in range(26)])]
z=summarize(S,H);assert z['max_support']==0 and z['conflicts']==1 and not z['sixth_floor']
S=[list(range(10))*4]*3;ar=[[i,i] for i in range(10)];H=[h(0,1,0,40,0,ar),h(1,2,0,40,0,ar),h(0,2,0,40,0,ar)];z=summarize(S,H);assert z['category']=='repeated_label_long_overlap' and z['max_support']==10
print(json.dumps(dict(word_pairs=n,thresholds=[24,25,26],abstract_inconsistent_map_veto=True,repeated_long=True,touching=True)))
from anatomy import independent_triangles
# Invertible identity maps with shifted physical copies and duplicate edges.
S=[list(range(30)),[99]+list(range(30)),[98,97]+list(range(30))]
ar=[[i,i] for i in range(30)]
H=[dict(h(0,1,0,30,1,ar),other_start=1,other_end=31),dict(h(1,2,1,31,1,ar),other_start=2,other_end=32),dict(h(0,2,0,30,2,ar),other_start=2,other_end=32)]
for hs in [H,H+[H[0]]]:
 a=summarize(S,hs);b=independent_triangles(S,hs)
 assert all(a[k]==v for k,v in b.items())
print(json.dumps(dict(six_orientation_shifted_and_duplicate=True)))
# Every triple of binary words through length 3, all signed offsets, relaxed
# detection thresholds: exact equality kernels and all triangle orientations.
small=[p for n in range(4) for p in itertools.product(range(2),repeat=n)]
triples=0
for S in itertools.product(small,repeat=3):
 fast=detect(S,1,4,0);slow=detect(S,1,4,0,True);assert fast==slow
 z=summarize(S,fast);w=independent_triangles(S,fast)
 assert all(z[k]==v for k,v in w.items());triples+=1
print(json.dumps(dict(exhaustive_three_word_binary_cases=triples,all_offsets=True)))
