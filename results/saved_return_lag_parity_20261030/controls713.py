#!/Users/vycdev/eyeloop/venv/bin/python
"""Pre-census single-pair event accounting and finite fixtures."""
import json, pathlib
P=pathlib.Path('results/saved_return_lag_parity_20261030')
def literal(a,b):
 n=min(len(a),len(b)); f=next((i for i in range(n) if a[i]!=b[i]),n)
 h=[0]*64; o=[0]*64; first=[0]*64; risk=[0]*64
 if f==0 or f==n: return f,h,o,first,risk
 seen=False
 for k in range(1,65):
  if f+k>=n: break
  o[k-1]=1; h[k-1]=int(a[f+k]==b[f+k]); risk[k-1]=int(not seen)
  first[k-1]=int(not seen and h[k-1]); seen|=bool(h[k-1])
 return f,h,o,first,risk
def events(a,b):
 n=min(len(a),len(b)); fs=[i for i in range(n) if a[i]!=b[i]]
 if not fs or fs[0]==0: return (fs[0] if fs else n),*[ [0]*64 for _ in range(4)]
 f=fs[0]; positions=list(range(f+1,min(f+65,n))); hits=[p for p in positions if a[p]==b[p]]; first=hits[0] if hits else n
 return f,*[[int(f+k in positions and test(f+k)) for k in range(1,65)] for test in (lambda p:p in hits,lambda p:True,lambda p:p==first,lambda p:p<=first)]
def case(n,hitlags, f=1):
 a=list(range(n)); b=list(a)
 if f<n: b[f]=-1
 for k in range(1,n-f):
  if k not in hitlags: b[f+k]=-1-k
 return a,b
def exp(f,hs,ops,first,risk):
 arr=lambda indices:[int(i in indices) for i in range(1,65)]
 return f,arr(hs),arr(ops),arr(first),arr(risk)
fixtures={
 'no_fork':([0,1],[0,1],exp(2,[],[],[],[])),
 'fork_zero':([0,1],[9,1],exp(0,[],[],[],[])),
 'unequal_and_f_plus_1':([0,1,2,3],[0,9,2],exp(1,[1],[1],[1],[1])),
 'bounds':(*case(68,{1,2,8,9,32,33,64,65}),exp(1,[1,2,8,9,32,33,64],range(1,65),[1],[1])),
 'zero_hit':(*case(5,set()),exp(1,[],range(1,4),[],range(1,4))),
 'all_return':(*case(6,{1,2,3,4}),exp(1,[1,2,3,4],range(1,5),[1],[1])),
 'odd':(*case(6,{1,3}),exp(1,[1,3],range(1,5),[1],[1])),
 'even':(*case(6,{2,4}),exp(1,[2,4],range(1,5),[2],[1,2])),
}
for name,(a,b,expected) in fixtures.items():
 assert literal(a,b)==expected,(name,literal(a,b),expected)
 assert events(a,b)==expected,name
assert sum(fixtures['odd'][2][1][:32])==sum(fixtures['even'][2][1][:32])==2
assert fixtures['odd'][2][3]!=fixtures['even'][2][3]

# Two populations have the same per-lag occupancy but different risk sets.
a1=literal(*case(5,{1,2})); a2=literal(*case(5,set()))
b1=literal(*case(5,{1})); b2=literal(*case(5,{2}))
assert [x+y for x,y in zip(a1[1],a2[1])]==[x+y for x,y in zip(b1[1],b2[1])]
assert [x+y for x,y in zip(a1[3],a2[3])]!=[x+y for x,y in zip(b1[3],b2[3])]
receipt={'equal_occupancy_different_hazards':{'population_a':[a1,a2],'population_b':[b1,b2]},'status':'PARTIAL','fixtures':{k:{'a':v[0],'b':v[1],'expected':{'fork':v[2][0],'hits':v[2][1],'opportunities':v[2][2],'first':v[2][3],'risk':v[2][4],'S2':sum(v[2][1][:32]),'E8':sum(v[2][1][:8])/sum(v[2][1][:32]) if sum(v[2][1][:32]) else None}} for k,v in fixtures.items()},'not_tested':['complete allocation and report consumers','faulty consumers','full-allocation planted effects','pilot physical/replay/render timing']}
if __name__ == '__main__':
 (P/'CONTROLS_PARTIAL.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print('PASS 8 finite fixtures; controls incomplete; census not released')
