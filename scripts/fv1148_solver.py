"""Exact Hill puzzle legality, with complete finite row-vector certificates."""
from fv1148_models import *

def build():
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fv1148_rows.cpp'),'-o',str(G/'rows')],check=True)

def row_vectors(C,q,n,limit,cap=20):
 C=sorted(set(map(tuple,C)))
 if not (G/'rows').exists():build()
 inp=f'{q} {n} {len(C)} {limit} {cap}\n'+'\n'.join(' '.join(map(str,c)) for c in C)+'\n'
 r=subprocess.run([str(G/'rows')],input=inp,text=True,capture_output=True,timeout=cap+5,check=True)
 lines=r.stdout.splitlines();ids=json.loads(lines[0]);status,tests=lines[1].split()
 return [digits(v,q,n)[::-1] for v in ids],dict(status=status,tested=int(tests),nonzero_vectors=q**n-1,cipher_blocks=len(C),accepted=len(ids))

def basis(vs,q,initial=None):
 ans=[];base=[] if initial is None else list(initial);r=rank(base,q)
 for v in vs:
  if rank(base+[v],q)>r:base.append(v);ans.append(v);r+=1
 return ans

def nullspace(C,q,n):
 a=[list(c) for c in C];piv=[];h=0
 for j in range(n):
  p=next((i for i in range(h,len(a)) if a[i][j]%q),None)
  if p is None:continue
  a[h],a[p]=a[p],a[h];z=pow(a[h][j]%q,-1,q);a[h]=[(v*z)%q for v in a[h]]
  for i in range(len(a)):
   if i!=h:
    z=a[i][j];a[i]=[(x-z*y)%q for x,y in zip(a[i],a[h])]
  piv.append(j);h+=1
  if h==len(a):break
 ans=[]
 for j in range(n):
  if j not in piv:
   v=[0]*n;v[j]=1
   for i,p in enumerate(piv):v[p]=-a[i][j]%q
   ans.append(v)
 return ans

def transversal(groups,H,q,deadline):
 # Each list spans exactly its complete allowed row set. Rado's linear
 # independent-transversal theorem permits retaining a basis of each list.
 # Literal backtracking on those <=n members is complete, with no heuristic
 # deletion or cap mistaken for UNSAT.
 order=sorted(range(len(groups)),key=lambda i:len(groups[i]));chosen={};nodes=0
 def go(j,rows):
  nonlocal nodes
  nodes+=1
  if nodes%128==0 and time.monotonic()>deadline:raise TimeoutError('TRANSVERSAL_CAP')
  if j==len(order):return chosen.copy()
  i=order[j]
  if rank(rows+[v for z in order[j:] for v in groups[z]],q)<len(H)+len(order):return None
  for v in groups[i]:
   if rank(rows+[v],q)==len(rows)+1:
    chosen[i]=v;r=go(j+1,rows+[v])
    if r is not None:return r
  chosen.pop(i,None);return None
 return go(0,H),nodes

def hill_solve(ct,k=2,field=5,A=27,cap=30,check_tails=True):
 start=time.monotonic();deadline=start+cap;n=3*k if field==5 else k
 C,tails=hill_blocks(ct,k,field)
 bad=[(b,t,g) for b,t,g in tails if g>=A]
 if bad and check_tails:return dict(status='UNSAT',certificate='IDENTITY_TAIL_OUTSIDE_A27',bad_tails=bad,seconds=time.monotonic()-start)
 try:
  rows,audit=row_vectors(C,field,n,2 if field==5 else A,max(.02,deadline-time.monotonic()))
  if audit['status']!='COMPLETE':return dict(status='UNKNOWN',reason='ROW_ENUMERATION_CAP',audit=audit)
  b=basis(rows,field)
  if len(b)<(k if field==5 else n):return dict(status='UNSAT',certificate='INSUFFICIENT_INDEPENDENT_HIGH_ROWS' if field==5 else 'INSUFFICIENT_INDEPENDENT_SOURCE_ROWS',audit=audit,candidate_rows=rows,candidate_rank=len(b),required=k if field==5 else n,seconds=time.monotonic()-start)
  if field==83:
   B=b[:n];M=inverse(B,field);pt=hill_decode(ct,M,k,field)
   assert all(0<=a<A for a in flatten(pt))
   return dict(status='SAT',key=dict(matrix=M),plaintext=pt,inverse_matrix=B,audit=audit,seconds=time.monotonic()-start)
  details=[];visited=0
  for H in itertools.combinations(rows,k):
   if time.monotonic()>deadline:raise TimeoutError('HIGH_ROW_COMBINATION_CAP')
   if rank(H,5)!=k:continue
   groups=[];groupdata=[];complete=True
   for h in H:
    active=[c for c in C if sum(x*y for x,y in zip(h,c))%5==1]
    mid=nullspace(active,5,n)
    low,la=row_vectors(active,5,n,2,max(.02,deadline-time.monotonic()))
    if la['status']!='COMPLETE':raise TimeoutError('LOW_ROW_ENUMERATION_CAP')
    # Zero is an allowed row, but never helps an invertible matrix.
    lowbasis=basis(low,5);groups.extend([mid,lowbasis]);groupdata.append(dict(active_blocks=len(active),middle_dimension=len(mid),low_audit=la,low_span_dimension=len(lowbasis)))
   choices,nodes=transversal(groups,list(H),5,deadline);visited+=nodes
   details.append(dict(high_rows=H,groups=groupdata,transversal_nodes=nodes,exists=choices is not None))
   if choices is not None:
    B=[]
    for i,h in enumerate(H):B.extend([list(h),choices[2*i],choices[2*i+1]])
    assert rank(B,5)==n
    M=inverse(B,5);pt=hill_decode(ct,M,k,5)
    assert all(0<=a<A for a in flatten(pt)) and independent_encrypt('HILL5',dict(matrix=M),pt,dict(k=k))==ct
    return dict(status='SAT',key=dict(matrix=M),plaintext=pt,inverse_matrix=B,audit=audit,details=details,seconds=time.monotonic()-start)
  return dict(status='UNSAT',certificate='EXHAUSTED_HIGH_ROWS_AND_COMPLETE_TRANSVERSALS',audit=audit,details=details,seconds=time.monotonic()-start)
 except (TimeoutError,subprocess.TimeoutExpired) as e:return dict(status='UNKNOWN',reason=str(e),seconds=time.monotonic()-start)

def dispatch(model,ct,setting=None,cap=30):
 if model=='QTRIFID125':return qtrifid_solve(ct)
 return hill_solve(ct,k=setting['k'],field=5 if model=='HILL5' else 83,cap=cap)

if __name__=='__main__':
 if sys.argv[1]=='build':build()
 elif sys.argv[1]=='solve':
  model,sp,ip,op=sys.argv[2:];write(op,dispatch(model,read(ip)['ciphertext'],json.loads(sp)))
