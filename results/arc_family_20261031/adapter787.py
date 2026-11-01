print('787_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
_START_TEXT='2026-10-31T23:39:58+00:00'
for n in ['core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib']:
 p=G/n
 if not p.exists():p.symlink_to(LIB/n)
# Execute the unchanged 782 wrappers with task-local storage before side effects.
B782=relocated('base782',ROOT/'results/fence_rail_parity_20261031/base782.py')
T=relocated('runtime780',ROOT/'results/slip_twin_text_20261031/runtime780.py')
RED=relocated('reduce780',ROOT/'results/slip_twin_text_20261031/reduce780.py')
# The explicitly pinned 784 independent observers are loaded unchanged.
sys.modules['common784']=sys.modules['common787']
IN=relocated('independent784',ROOT/'results/slip_dose_redteam_20261031/independent784.py')
FLOOR=relocated('independent_floors784',ROOT/'results/slip_dose_redteam_20261031/independent_floors784.py')
for m in list(sys.modules.values()):
 if m and str(getattr(m,'__file__','')).startswith(str(ROOT/'results')):
  if hasattr(m,'G'):m.G=G
  if hasattr(m,'START'):m.START=datetime.datetime.fromisoformat(_START_TEXT) if not isinstance(getattr(m,'START'),str) else _START_TEXT
import common787 as _common
_common.START=_START_TEXT
START=_START_TEXT
T.H.IO.OLD=D;T.H.V770.IO.OLD=D;T.native();T.H.IO.native();T.H.V770.init()
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='787000000')
np=T.np
PRIMARY=['Q4','Q4_WIDE','I_ARC','I_SB3L','R63_SB3L','K0_F1L','K0_FSL']
NULL_PARENTS=['Q4','Q4_WIDE','I_ARC'];REPORT=['Q4_D0'];EPS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LATE5']
def geometry(q,A):return IN.geometry(q,A)
SX,SY=14,13
def makekey(a,base,t):
 if a.startswith('K0'):return base['K0']
 if a=='R63_SB3L' or a=='R63_W2':return base['R_6_3']
 if a=='I_SB3L':return base['IRREG_R6_3']
 if a=='I_ARC':
  k=copy.deepcopy(base['IRREG_R6_3']);X=set(k['read']);sx=sorted(X)[:SX];sy=[x for x in range(83)if x not in X][:SY]
  k.update(id=a,geometry=dict(N=83,cycles=[83],X=sorted(X),bank=k['read'][:],support_X=sx,support_Y=sy),support_sizes=[SX,SY])
  seed=[787000000,'key',a,t,83,len(k['read'])]
 else:
  k=T.LAW.make_key('TWIN_ARC20',base['R_6_3'],t);z=geometry(4,len(k['read']));X=z['X_local']+[p+41 for p in z['X_local']]
  sx=sorted(z['X_support']);sy=sorted(z['Y_support'])
  if a=='Q4_WIDE':sx=sorted(X);sy=[x for x in range(83)if x not in X]
  k.update(id=a,read=z['bank'],geometry=dict(N=83,cycles=[41,41,1],X=X,bank=z['bank'],support_X=sx,support_Y=sy),slip_q=4)
  if a=='Q4_D0':k['d']=0;k['settling']=0
  seed=[777000000,'key','TWIN_ARC20',t,83,len(k['read'])] if a!='Q4_WIDE' else [787000000,'key',a,t,83,len(k['read'])]
 rng=np.random.Generator(np.random.PCG64(int(T.digest(seed)[:16],16)));actions=[];tapes=[]
 for letter in k['read']:
  P=list(range(83));pairs=[]
  for sup in [sx,sy]:
   v=rng.permutation(sup).tolist()
   for j in range(3):
    p,r=v[2*j:2*j+2];P[p],P[r]=P[r],P[p];pairs.append([p,r])
  actions.append([k['S'][P[p]]for p in range(83)]);tapes.append(pairs)
 k.update(actions=actions,tapes=tapes,guard=False)
 return k
def auditkey(a,k):
 if a not in ['Q4','Q4_WIDE','Q4_D0','I_ARC']:return True
 z=k['geometry'];X=set(z['X']);sx=z['support_X'];sy=z['support_Y'];A=len(k['read'])
 assert set(k['read'])<=X and len(set(k['read']))==A
 assert set(sx)<=X and not set(sy)&X
 if a=='I_ARC':assert [len(sx),len(sy)]==[SX,SY] and sx==sorted(X)[:SX] and sy==[x for x in range(83)if x not in X][:SY]
 else:
  assert k['slip_q']==4 and k['read']==geometry(4,A)['bank']
  if a=='Q4_WIDE':assert sx==sorted(X)and sy==[x for x in range(83)if x not in X]
  else:assert sx==sorted(geometry(4,A)['X_support'])and sy==sorted(geometry(4,A)['Y_support'])
 for pairs,U in zip(k['tapes'],k['actions']):
  assert len(pairs)==6 and len(set(sum(pairs,[])))==12
  assert all(set(p)<=set(sx)for p in pairs[:3])and all(set(p)<=set(sy)for p in pairs[3:])
  assert sorted(U)==list(range(83))and not {U[p]for p in X}&X
 assert not {k['S'][p]for p in X}&X
 return True
def sourcearm(a):return 'IRREG_SB3L' if a in PRIMARY[:5]+REPORT else a
def source(t,i,a):return B782.source782(t,i,sourcearm(a))
def kind(a):return 'SB3L' if a in PRIMARY[:5]+REPORT else 'F1L' if a=='K0_F1L' else 'FSL' if a=='K0_FSL' else 'W1' if a=='K0_W1' else 'W2'
def packet(s,k,a,stage):
 p=B782.packet782(s,k,a,stage);p.update(text_kind=kind(a),settling=3 if kind(a)=='SB3L'else 0,slip_q=4 if a.startswith('Q4')else None)
 return p
def null(p):
 z=B782.null782(p);z.update({k:p[k]for k in ['text_kind','settling','slip_q']});return z
def measure(p):return T.measure780(p)|{'slip_q':p['slip_q']}
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);j=folder/'jobs.json';out=folder/'keys.jsonl';write(j,jobs)
 if not out.exists():
  tag=folder.parent.name+'_'+folder.name
  with(folder/'launch.log').open('wb')as log:
   rc=subprocess.run([str(G/'watch787'),tag,'240',str(D/'keyexec787.py'),str(j),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode
  assert rc==0,('keys',rc,(folder/'launch.log').read_text()[-2000:])
 kk={r['trial']:r for r in map(json.loads,out.open())};assert len(kk)==len(jobs);return kk
