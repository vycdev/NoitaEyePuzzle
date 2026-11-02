from runtime904 import *
N=LIB;N.null759.argtypes=[P]*5+[C.c_uint64]+[P]*3
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
D=C.CDLL(str(G/'detect759.dylib'));D.discover881.argtypes=[P,C.POINTER(Hit),C.c_int]
def plant(A,bid,seed):
 p=natural(A,bid,seed);k=ENC.key(random.Random(seed+1),A);cipher=ENC.encode(p['plaintext'],**k)
 return dict(kind='PLANT',key=k,ciphertext=cipher,**p)
def none(A,seed):
 pt,attempts=gibbs(A,seed);k=ENC.key(random.Random(seed+1),A)
 return dict(kind='NONE',A=A,seed=seed,key=k,plaintext=pt,ciphertext=ENC.encode(pt,**k),attempts=attempts)
def uniform(A,seed):
 rng=random.Random(seed);out=[]
 for n in L:
  body=[rng.randrange(83)]
  for _ in range(n-1):
   a=rng.randrange(82);body.append(a+(a>=body[-1]))
  out.append(body)
 return dict(kind='UNIFORM',A=A,seed=seed,key=ENC.key(rng,A),ciphertext=out)
def output759(p,seed):
 cipher=p['ciphertext'];flat=arr(sum(cipher,[]));mask=[0]*1027;fixed=[0]*1027;openings=[24,24,24,5,9,5,20,20,20]
 for b,o in enumerate(openings):
  for t in range(o+1):fixed[OFF[b]+t]=1
 cap=128
 while True:
  hs=(Hit*cap)();n=D.discover881(ptr(flat),hs,cap)
  if n>=0:break
  cap=max(cap*2,-n)
 for h in hs[:n]:
  for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
   if 0<=t<L[b]:fixed[OFF[b]+t]=1
  for j in range(h.n):mask[OFF[h.i]+h.s+j]=mask[OFF[h.j]+h.u+j]=1
 ma=arr(mask);fi=arr(fixed);starts=arr(OFF);lens=arr(L);out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
 rc=N.null759(ptr(flat),ptr(ma),ptr(fi),ptr(starts),ptr(lens),seed,ptr(out),ptr(perm),ptr(info));assert rc==0,('759',rc)
 text=split(out.tolist())
 for b,(old,new) in enumerate(zip(cipher,text)):
  assert collections.Counter(old)==collections.Counter(new) and old[:openings[b]+1]==new[:openings[b]+1]
  assert all(x!=y for x,y in zip(new,new[1:]))
 return dict(kind='759',A=p['A'],seed=seed,key=p['key'],ciphertext=text,parent=cipher,mask=mask,fixed=fixed,receipt=dict(hits=n,info=info.tolist(),permutation=perm.tolist()))
