"""Batched complete names and independent minimal physical-cell certificates."""
from cy1135_parallel import *
EYE_LIB=None
def build_eye():
 global EYE_LIB
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cy1135_eye_native.cpp'),'-o',str(G/'native_eye.dylib')],check=True);load_eye()
def load_eye():
 global EYE_LIB
 EYE_LIB=C.CDLL(str(G/'native_eye.dylib'));EYE_LIB.cy_batch.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p];EYE_LIB.cy_partial.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_double,C.c_void_p,C.c_void_p]

def batch(family,mask,ct,label,n=83,A=27,switch=49,cap=30):
 tick=time.monotonic();count=sum(math.gcd(u,n)==1 for u in range(1,n))*n;out=arr([0]*(2*count));info=arr([0,0]);rc=EYE_LIB.cy_batch(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),arr(list(map(len,ct))),len(ct),arr(sum(map(list,charts(n)[:len(ct)]),[])),switch,arr(sum(ct,[])),cap,out,info);solutions=[]
 for i in range(info[1]):
  key=list(out[2*i:2*i+2]);pt=inverse(family,mask,key,ct,n,A,switch);assert pt is not None;solutions.append(dict(key=key,plaintext=pt))
 p=G/f'outputs/{label}.json';write(p,dict(status='COMPLETE' if rc==0 else 'CAPPED',tested=info[0],solutions=solutions,seconds=time.monotonic()-tick));rec=dict(family=family,mask=mask,status='COMPLETE' if rc==0 else 'CAPPED',tested=info[0],keys=len(solutions),seconds=time.monotonic()-tick,output=pin(p))
 if rec['status']=='COMPLETE':assert info[0]==count
 return rec,solutions

def partial(family,mask,ct,n=83,A=27,cap=10):
 assert len(ct)<1000;tick=time.monotonic();out=arr([0]*(len(ct)+2));info=(C.c_int64*2)();rc=EYE_LIB.cy_partial(int(family=='DECK'),n,A,arr(sum(map(list,actions(mask,n)),[])),arr([3*a for a in range(A)]),arr(ct),len(ct),cap,out,info);r=dict(status='SAT' if rc==1 else 'UNSAT' if rc==0 else 'CAPPED',nodes=info[0],tested=info[1],seconds=time.monotonic()-tick)
 if rc==1:
  r.update(key=list(out[:2]),word=list(out[2:]));cy=literal(family,mask,r['key'],[r['word']],n,A)[0];assert all(g<0 or cy[t]==g for t,g in enumerate(ct))
 elif rc==0:assert info[1]==sum(math.gcd(u,n)==1 for u in range(1,n))*n
 return r

def minimal(family,mask,row,cap=10,budget=60):
 deadline=time.monotonic()+budget
 def query(cells):
  remaining=deadline-time.monotonic()
  if remaining<=0:return dict(status='CAPPED',reason='TOTAL_CERTIFICATE_BUDGET')
  return partial(family,mask,cells,cap=min(cap,remaining))
 # First establish an impossible prefix, then delete cells without projecting
 # an absent cell to a fixed source. A capnevercountsasadeathorminimality.
 if query(row[:9])['status']=='UNSAT':hi=9;lo=0
 else:
  lo=9;hi=min(len(row),18)
  while query(row[:hi])['status']=='SAT' and hi<len(row):lo=hi;hi=min(len(row),2*hi)
  r=query(row[:hi])
  if r['status']!='UNSAT':return dict(status='CAPPED_OR_NO_E1_CORE',last=r)
 while hi-lo>1:
  mid=(lo+hi)//2;r=query(row[:mid])
  if r['status']=='CAPPED':return dict(status='CAPPED',last=r)
  if r['status']=='UNSAT':hi=mid
  else:lo=mid
 keep=list(range(hi));calls=[]
 for t in list(keep):
  trial=[row[j] if j in keep and j!=t else -1 for j in range(hi)];r=query(trial);calls.append(dict(deleted=t,status=r['status'],seconds=r['seconds']))
  if r['status']=='CAPPED':return dict(status='CAPPED',calls=calls)
  if r['status']=='UNSAT':keep.remove(t)
 final=[row[j] if j in keep else -1 for j in range(hi)];proof=query(final)
 if proof['status']!='UNSAT':return dict(status='CAPPED_OR_FAILED',last=proof)
 witnesses=[]
 for t in keep:
  trial=[row[j] if j in keep and j!=t else -1 for j in range(hi)];r=query(trial)
  if r['status']!='SAT':return dict(status='CAPPED_OR_FAILED_MINIMALITY',last=r)
  witnesses.append(dict(deleted_clock=t,key=r['key'],source_word=r['word']))
 return dict(status='UNSAT',family=family,mask=mask,prefix_length=hi,domain=6806,deletion_minimal=True,core=[dict(body=0,clock=t,glyph=row[t]) for t in keep],deletion_witnesses=witnesses,complete_independent_search=proof,calls=calls,method='Independent original-card-positionpush enumerates every affine key and all latent parity-action paths at deleted cells. Everydeletionwitnessindependentlyliteralreencrypts. Scopeisthisfinitepublicruleandaffinenamingonly.')
