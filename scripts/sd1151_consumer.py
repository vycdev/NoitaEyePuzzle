"""Frozen exact full-horizon puzzle consumers, independent of planted answers."""
from sd1151_sourcesat import *
import ctypes
_LIB=None
def prepare():
 global _LIB
 if _LIB is None:
  lib=G/'matching.dylib'
  if not lib.exists() or lib.stat().st_mtime<(ROOT/'scripts/sd1151_matching.cpp').stat().st_mtime:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/sd1151_matching.cpp'),'-o',str(lib)],check=True)
  _LIB=ctypes.CDLL(str(lib));_LIB.sd1151_solve.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_double]+[ctypes.c_void_p]*5
 return _LIB
def solve_matching(name,ct,seconds=15,A=27):
 tick=time.monotonic();lib=prepare()
 def arr(v):return (ctypes.c_int*len(v))(*v)
 coeff=arr([0]*3);sigma=arr([0]*83);pt=arr([0]*sum(map(len,ct)));tested=ctypes.c_int();death=ctypes.c_int()
 rc=lib.sd1151_solve(arr(sum(ct,[])),arr(list(map(len,ct))),len(ct),int(name=='T_POLY'),A,seconds,coeff,sigma,pt,ctypes.byref(tested),ctypes.byref(death))
 assert rc>=0,rc
 if rc==2:return dict(status='WALL',complete=False,seconds=time.monotonic()-tick,tested=tested.value)
 if rc==0:return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,tested=tested.value)
 key=dict(sigma=list(sigma));
 if name=='T_POLY':key['coefficients']=list(coeff)
 out=[];off=0
 for row in ct:out.append(list(pt[off:off+len(row)]));off+=len(row)
 inverse_check(name,key,out,ct)
 return dict(status='SAT',complete=True,key=key,plaintext=out,seconds=time.monotonic()-tick,tested=tested.value,selection='First coefficient tuple in(u,v,w)lexicographic order, then deterministic83-site Kuhn matching: glyphs sorted by domain size then ID; sites ascending. No score or answer input.',unique=False)
def solve_dial(name,ct):
 tick=time.monotonic()
 if name[:2] in ('C_','E_'):
  dom=[set(range(83)) for _ in range(49)]
  for i,(phase,allowed,cell) in enumerate(DRIVE['constraints'](descriptor(name),ct)):
   dom[phase]&=allowed
   if not dom[phase]:return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,first_death=dict(status='EXACT_DEATH',death=i+1))
  return DRIVE['solve'](descriptor(name),ct)|dict(seconds=time.monotonic()-tick)
 assert name.startswith('CK_');v=name[3:];B=PD['bank'](0);D=[set(range(83)) for _ in range(49)];sources=[]
 if v.startswith('PT_') and v!='PT_REPLAY':return None
 position=0
 for b,row in enumerate(ct):
  cut=0
  if b:
   prev=ct[b-1]
   if v in ('CT_LAST','DELAY49_CT_LAST'):cut=prev[-1]
   elif v=='CT_TAIL4':cut=sum(prev[-4:])%83
   elif v=='CT_SUM':cut=sum(prev)%83
   elif v=='CT_FIRST':cut=prev[0]
  shift=(sum(map(len,ct[:b]))%49 if v=='ROTATE_LENGTH' else len(ct[b-1])%49 if v=='PT_REPLAY' and b else 1 if v=='CT_REPLAY_ONE' and b else 0)
  inv={y:x for x,y in enumerate(PD['chart'](b))}
  for t,g in enumerate(row):
   position+=1
   z=(g-(cut if v!='DELAY49_CT_LAST' or t>=49 else 0))%83;z=z if t<49 else inv[z]
   phase=((t if t<49 else t-[54,57,60,50,52,54,56,58,60][b])+shift)%49;D[phase]&={(z-a)%83 for a in B}
   if not D[phase]:return dict(status='UNSAT',complete=True,seconds=time.monotonic()-tick,key_count=0,first_death=dict(status='EXACT_DEATH',death=position))
 key=[min(d) for d in D];pt=[];lookup={x:i for i,x in enumerate(B)}
 # Invert by the same observed carry constraints, then independently re-encrypt.
 for b,row in enumerate(ct):
  cut=0
  if b:
   prev=ct[b-1];cut=prev[-1] if v in ('CT_LAST','DELAY49_CT_LAST') else sum(prev[-4:])%83 if v=='CT_TAIL4' else sum(prev)%83 if v=='CT_SUM' else prev[0] if v=='CT_FIRST' else 0
  shift=(sum(map(len,ct[:b]))%49 if v=='ROTATE_LENGTH' else len(ct[b-1])%49 if v=='PT_REPLAY' and b else 1 if v=='CT_REPLAY_ONE' and b else 0);inv={y:x for x,y in enumerate(PD['chart'](b))};rr=[]
  for t,g in enumerate(row):
   z=(g-(cut if v!='DELAY49_CT_LAST' or t>=49 else 0))%83;z=z if t<49 else inv[z];p=((t if t<49 else t-[54,57,60,50,52,54,56,58,60][b])+shift)%49;rr.append(lookup[(z-key[p])%83])
  pt.append(rr)
 assert encode(name,key,pt)==ct
 return dict(status='SAT',complete=True,key=key,plaintext=pt,seconds=time.monotonic()-tick,key_count=math.prod(map(len,D)),unique=all(len(d)==1 for d in D))
def consumer(name,ct,seconds=15,grammar='G_FREE',book_ids=None):
 if name=='CA_LINEAR':
  from sd1151_linear import solve_linear
  return solve_linear(ct)
 if name in ('T_LINEAR','T_POLY'):
  tick=time.monotonic();z=solve_matching(name,ct,seconds)
  if z['status']=='UNSAT':
   lo=0;hi=sum(map(len,ct))
   while hi-lo>1:
    left=seconds-(time.monotonic()-tick)
    if left<=0:break
    mid=(lo+hi)//2;q=solve_matching(name,prefix(ct,mid),left)
    if q['status']=='WALL':break
    if q['status']=='SAT':lo=mid
    else:hi=mid
   z['first_death']=dict(status='EXACT_DEATH' if hi-lo==1 else 'WALL',death=hi if hi-lo==1 else None,last_sat=lo,first_unsat=hi)
  return z
 if name[:2] in ('C_','E_') or name.startswith('CK_'):
  z=solve_dial(name,ct)
  if z is not None:return z
 out=solve(name,grammar,seconds=seconds,observed=ct,book_ids=book_ids,guide=False,full_contract=False,outfile=G/('eye/last_consumer_candidate.json' if os.environ.get('SD1151_EYE_STAGE') else 'last_consumer_candidate.json'),source_union=False)
 if out['verdict']=='EXACT_UNSAT':return dict(status='UNSAT',complete=True,search=out)
 if out['verdict']=='CAP':return dict(status='WALL',complete=False,search=out)
 z=read(ROOT/out['artifact']['path']);return dict(status='SAT',complete=True,key=z['key'],plaintext=z['plaintext'],search=out,unique=False)
def prefix(ct,H):
 out=[]
 for row in ct:
  if H<=0:break
  out.append(row[:H]);H-=len(out[-1])
 return out
def first_death(name,ct,seconds=15):
 tick=time.monotonic();o=consumer(name,ct,seconds);total=sum(map(len,ct))
 if o['status']!='UNSAT':return dict(status='SURVIVES' if o['status']=='SAT' else 'WALL',death=None)
 if 'first_death' in o:return o['first_death']
 lo=0;hi=total
 while hi-lo>1:
  remain=seconds-(time.monotonic()-tick)
  if remain<=0:return dict(status='WALL',last_sat=lo,first_unsat=hi,death=None)
  mid=(lo+hi)//2;o=consumer(name,prefix(ct,mid),remain)
  if o['status']=='WALL':return dict(status='WALL',last_sat=lo,first_unsat=hi,death=None)
  if o['status']=='SAT':lo=mid
  else:hi=mid
 return dict(status='EXACT_DEATH',death=hi)
