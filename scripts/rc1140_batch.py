"""Task-owned copy of the1135 frozen affine batch consumer; no old-path writes."""
from rc1140_support import *
from rc1140_redteam import literal35
# Copy the exact source, adjusting only its local include filename.
def build_batch():
 for src,dst in [('cy1135_native.cpp','rc1140_batch_base.cpp'),('cy1135_eye_native.cpp','rc1140_batch_native.cpp')]:
  p=ROOT/'scripts'/dst
  if not p.exists():p.write_text((ROOT/'scripts'/src).read_text().replace('"cy1135_native.cpp"','"rc1140_batch_base.cpp"'))
 digest=hashlib.sha256((ROOT/'scripts/rc1140_batch_native.cpp').read_bytes()+(ROOT/'scripts/rc1140_batch_base.cpp').read_bytes()).hexdigest();marker=G/'cache/batch_sources.sha256'
 if not (G/'batch.dylib').exists() or not marker.exists() or marker.read_text().strip()!=digest:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rc1140_batch_native.cpp'),'-o',str(G/'batch.dylib')],check=True);marker.write_text(digest+'\n')
 global BATCH
 BATCH=C.CDLL(str(G/'batch.dylib'));BATCH.cy_batch.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p];BATCH.cy_decode.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p];BATCH.cy_partial.argtypes=[C.c_int]*3+[C.c_void_p]*3+[C.c_int,C.c_double,C.c_void_p,C.c_void_p]

def batch(family,mask,ct,n=83,A=27,cap=30):
 lens=list(map(len,ct));out=arr([0]*(2*n*n));info=arr([0,0]);acts=arr(sum(map(list,GRAM['actions'](mask,n)),[]));bank=arr([3*a for a in range(A)]);charts=arr(sum(map(list,GRAM['charts'](n)[:len(ct)]),[]));rc=BATCH.cy_batch(int(family=='DECK'),n,A,acts,bank,arr(lens),len(ct),charts,49,arr(sum(ct,[])),cap,out,info);solutions=[]
 for i in range(info[1]):
  key=list(out[2*i:2*i+2]);text=arr([0]*sum(lens));ret=BATCH.cy_decode(int(family=='DECK'),n,A,acts,bank,arr(lens),len(ct),charts,49,*key,arr(sum(ct,[])),text);assert ret<0;at=0;pt=[]
  for l in lens:pt.append(list(text[at:at+l]));at+=l
  assert literal35(family,mask,key,pt,n,A)==ct;solutions.append(dict(key=key,plaintext=pt))
 return dict(status='COMPLETE' if rc==0 else 'CAPPED',tested=info[0],solutions=solutions)

def partial35(family,mask,ct,n=83,A=27,cap=10):
 out=arr([0]*(len(ct)+2));info=(C.c_int64*2)();rc=BATCH.cy_partial(int(family=='DECK'),n,A,arr(sum(map(list,GRAM['actions'](mask,n)),[])),arr([3*a for a in range(A)]),arr(ct),len(ct),cap,out,info);r=dict(status='SAT' if rc==1 else 'UNSAT' if rc==0 else 'CAPPED',nodes=info[0],tested=info[1])
 if rc==1:
  r.update(key=list(out[:2]),word=list(out[2:]));cy=literal35(family,mask,r['key'],[r['word']],n,A)[0];assert all(g<0 or cy[t]==g for t,g in enumerate(ct))
 return r

def minimal35(family,mask,row):
 hi=next((H for H in range(1,25) if partial35(family,mask,row[:H])['status']=='UNSAT'),None)
 if hi is None:return dict(status='UNKNOWN_NO_PREFIX24')
 keep=list(range(hi))
 for t in list(keep):
  trial=[g if j in keep and j!=t else -1 for j,g in enumerate(row[:hi])];r=partial35(family,mask,trial)
  if r['status']=='CAPPED':return dict(status='UNKNOWN_CORE_CAP')
  if r['status']=='UNSAT':keep.remove(t)
 core=[g if j in keep else -1 for j,g in enumerate(row[:hi])];assert partial35(family,mask,core)['status']=='UNSAT';witnesses=[]
 for t in keep:
  trial=list(core);trial[t]=-1;r=partial35(family,mask,trial);assert r['status']=='SAT';witnesses.append(dict(deleted=t,key=r['key'],word=r['word']))
 return dict(status='UNSAT',deletion_minimal=True,first_death=hi,cells=[dict(body=0,clock=j,glyph=row[j]) for j in keep],partial=core,deletion_witnesses=witnesses)
