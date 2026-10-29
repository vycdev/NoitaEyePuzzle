"""Small explicit structural and counter boundaries independent of saved cohort."""
import copy,itertools,json
from structure_new import passages,graph,verify_cycles,check_witness
from replay import scalar

def h(i,j,off,mapping,length=30):
 return {'i':i,'j':j,'start':0 if off>=0 else -off,'end':length+(0 if off>=0 else -off),'other_start':off if off>=0 else 0,'other_end':length+(off if off>=0 else 0),'offset':off,'length':length,'arrows':sorted(mapping.items())}
ident={i:i for i in range(30)}
seq=[list(range(30)) for _ in range(9)]
tri=[h(0,1,0,ident),h(1,2,0,ident),h(0,2,0,ident)]
g=graph(seq,tri);assert g['triangles']==30 and g['triangle_failures']==0 and g['hits']['triangles'];verify_cycles(tri,g['closure_witnesses'])
# A deliberately inconsistent map must trigger the triangle veto.
bad=copy.deepcopy(tri);bad[2]['arrows']=[(i,(i+1)%30) for i in range(30)]
g=graph(seq,bad);assert g['triangle_failures']>0 and not g['hits']['triangles']
# A dense two-body multigraph produces 69 distinct, checked cycle certificates.
H=[h(0,1,0,ident) for _ in range(13)];g=graph(seq,H);assert g['closure_status']=='AT_LEAST' and g['closures']==69;verify_cycles(H,g['closure_witnesses'])
assert g['hits']['closures'] and g['hits']['extras'] and not g['hits']['passages']
H=[h(0,1,k,ident) for k in range(4)];g=graph(seq,H);assert g['offsets']==4 and g['hits']['offsets']
f={i:(i+1)%30 for i in range(30)};flip={i:(1-i)%30 for i in range(30)}
g=graph(seq,[h(0,1,0,f),h(1,2,0,flip)]);assert g['noncommuting']>0
# Explicit finite-window oracle: fully enumerate each candidate then test whether
# extending left or right preserves equality kernels.
a=[(i*i+3*i)%11 for i in range(32)];b=[(2*x+3)%11 for x in a]
cuts,H=passages([a,b]);assert cuts==[0,0] and H
for x in H:check_witness([a,b],x)
expected=[]
for off in range(1-len(a),len(b)):
 lo=max(0,-off);hi=min(len(a),len(b)-off)
 for l in range(lo,hi):
  for r in range(l+24,hi+1):
   pairs=list(zip(a[l:r],b[l+off:r+off]));pairs_set=set(pairs)
   def bij(p):return len({x for x,y in p})==len(p)==len({y for x,y in p})
   if not bij(pairs_set):continue
   if l>lo and bij(pairs_set|{(a[l-1],b[l-1+off])}):continue
   if r<hi and bij(pairs_set|{(a[r],b[r+off])}):continue
   if 4*sum(x==y for x,y in pairs)<=r-l and r-l-len(pairs_set)>=3:expected.append((l,r,off))
assert sorted((x['start'],x['end'],x['offset']) for x in H)==sorted(expected)
# Pairwise lag: mismatch at index 1, lag 1 and 8 agree; lag 9 differs.
s=[[0,1]+list(range(2,12))]+[[0,9]+[2,20,20,20,20,20,20,9,20,20]]+[[99] for _ in range(7)]
v=scalar(s);assert v['hits'][0]==1 and v['hits'][7]==1 and sum(v['opportunities'])==10 and v['S2']==2 and v['early']==2 and v['E8']==1
print(json.dumps({'finite_window_oracle':True,'witness_validation':True,'69_cycle_certificates':True,'triangle_veto':True,'offset_and_extras_floors':True,'noncommuting':True,'lag_boundary':True},indent=2))
# Stress the cap without a zero-offset cycle: powers of two make any simple
# signed edge sum unique; large intervals keep the search branches live.
large=[]
for k,(i,j) in enumerate(itertools.combinations(range(8),2)):
 off=1<<k
 large.append({'i':i,'j':j,'start':0,'end':10**10,'other_start':off,'other_end':10**10+off,'offset':off,'length':10**10,'arrows':[(0,0)]})
unknown=graph([[0]*30 for _ in range(9)],large,cap=0)
assert unknown['closure_status']=='UNKNOWN' and unknown['hits']['closures'] is None
print('UNKNOWN closure is neither a hit nor a verified miss')
