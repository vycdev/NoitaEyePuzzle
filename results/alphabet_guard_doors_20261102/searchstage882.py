"""Text-free exact unredirected finite-reset kernel study and prior pricing."""
from common882 import *
from scipy.stats import beta
LIBS=C.CDLL(str(G/'search882.dylib'))
LIBS.search882.argtypes=[C.c_int]*9+[C.c_uint64,C.c_int]+[C.c_void_p]*3
LIBS.build_mode882.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int,C.c_int]+[C.c_void_p]*4

def native_key(k,seed,route,mode):
 from laws882 import ints,order
 R=set(k['read']);of,cycles=order(k['S']);P=[p for p in of if p in R and k['S'][p]in R];take=set(P)
 for p in of:
  if p in k['regionF']and len(take)<max(len(P),14):take.add(p)
 wf=[p for p in of if p in take];wn=[p for p in of if p in k['regionN']][:13];A=len(R);actions=(C.c_int*(83*A))();pairs=(C.c_int*(16*A))();cs=(C.c_int*(8*A))();attempts=(C.c_int*A)()
 fail=LIBS.build_mode882(ints(k['S']),ints(k['read']),A,ints(wf),len(wf),ints(wn),len(wn),seed,int(route=='W'),mode,actions,pairs,cs,attempts)
 if fail:return dict(not_built=True,reason='100000 proposal cap',letter=fail-1)
 z=copy.deepcopy(k);z.update(id=k['factor'],kind='IRREG'if route=='W'else'K0',d=3,guard=True,spare=next(p for p in range(83)if p not in R),actions=[list(actions[83*a:83*(a+1)])for a in range(A)],tapes=[[[pairs[16*a+2*j],pairs[16*a+2*j+1]]for j in range(8)]for a in range(A)],core_attempts=list(attempts),route='W'if route=='W'else'K0',naming=int(route=='W'),dial=dict(WF=wf,WN=wn,P=P,cycles=cycles,crosses=[list(cs[8*a:8*(a+1)])for a in range(A)]));return z

def call(A,arm,spec,n,namespace,maxg=4):
 z=(C.c_double*(maxg*3))();c=(C.c_longlong*3)();tr=(C.c_longlong*A)();seed=int(digest([882,namespace,A,arm,spec])[:16],16)
 LIBS.search882(A,int(arm=='ALPHA'),int(spec['kind']!='natural'),spec.get('n1',0),spec.get('n2',0),spec.get('n3',0),spec.get('n5',0),spec.get('mode',0),n,seed,maxg,z,c,tr)
 # ABI includes ten int slots; last is reserved to keep explicit audit compatibility.
 return dict(A=A,arm=arm,spec=spec,n=n,accepted_keys=c[1],not_built=c[2],box_hits=c[0],mean=list(z)[:maxg],closest=list(z)[maxg:2*maxg],maximum=list(z)[2*maxg:],proposed=list(tr),accepted=[c[1]]*A,action_bits=sum(math.log2(p/c[1])for p in tr)if c[1]and all(tr)else None,seed=seed)
def loss(x):
 return sum(max(0,lo-z)**2+max(0,z-hi)**2 for z,(lo,hi)in zip(x[1:4],[(2,8),(3,15),(18,34)]))
def run(slot=0,slots=1):
 checkpoint('kernel_before_'+str(slot));tic=time.monotonic();grid=read(D/'KERNEL_GRID.json');natural=[];screens=[]
 settings=[('ALPHA',A)for A in range(21,27)]+[('GUARD',27),('GUARD',30)]
 for si,(arm,A)in enumerate(settings):
  if si%slots!=slot:continue
  z=call(A,arm,dict(kind='natural',mode=0),1000000,'natural',4);k=z['box_hits'];n=z['accepted_keys'];hi=float(beta.ppf(.975,k+1,n-k))if k<n else 1.;z.update(exact95_upper=hi,bits_lower=-math.log2(hi),seconds=time.monotonic()-tic,scope='Exact unredirected G(0,3) finite-reset iid kernel. W equals physical output. K guard changes physical output; raw-bank mass does not certify guarded-output mass.');natural.append(z);write(D/('NATURAL_KERNEL'+str(slot)+'.json'),natural);checkpoint('natural_'+str(A),hits=k,n=n,seconds=time.monotonic()-tic)
  for j,spec in enumerate(grid[arm][str(A)]):
   q=call(A,arm,spec,16,'screen',4);q['loss']=loss(q['mean']);screens.append(q)
  write(G/('kernel_screen'+str(slot)+'.json'),screens)
  leaders=sorted([q for q in screens if q['A']==A and q['not_built']==0],key=lambda q:(q['loss'],q['action_bits']if q['action_bits']is not None else 1e9))[:12];confirm=[]
  for q in leaders:
   q=call(A,arm,q['spec'],128,'confirm',12);q['loss']=loss(q['mean']);confirm.append(q)
  write(D/('KERNEL_CONFIRM_A'+str(A)+'.json'),confirm);checkpoint('kernel_A'+str(A)+'_complete',best=min(q['loss']for q in confirm),seconds=time.monotonic()-tic)
  assert time.monotonic()-tic<2400,'40-minute kernel stage cap'
 write(D/('KERNEL_RUN'+str(slot)+'.json'),dict(seconds=time.monotonic()-tic,settings=[(a,A)for j,(a,A)in enumerate(settings)if j%slots==slot]));checkpoint('kernel_complete_'+str(slot),seconds=time.monotonic()-tic)
if __name__=='__main__':run(int(sys.argv[1])if len(sys.argv)>1 else 0,int(sys.argv[2])if len(sys.argv)>2 else 1)
