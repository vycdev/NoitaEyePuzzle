print('788_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,common788
if not hasattr(common788,'PAST'):importlib.reload(common788)
from common788 import *
_start788='2026-11-01T02:01:58+00:00'
sys.modules['common787']=sys.modules['common788']
P787=relocated('adapter787',PAST/'adapter787.py')
T=P787.T;B782=P787.B782;RED=P787.RED;IN=P787.IN;FLOOR=P787.FLOOR;np=P787.np
for m in list(sys.modules.values()):
 if m and str(getattr(m,'__file__','')).startswith(str(ROOT/'results')):
  if hasattr(m,'G'):m.G=G
  if hasattr(m,'START'):m.START=_start788 if isinstance(getattr(m,'START'),str)else datetime.datetime.fromisoformat(_start788)
import common788 as _common
_common.START=_start788;START=_start788
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='788000000')
PRIMARY=['I_ARC','I_ARC_RB','I_SCAT','I_SB3L','K0_F1L','K0A_F1L','K0_FSL','K0A_FSL']
NULL_PARENTS=['I_ARC_RB','I_SCAT','K0A_F1L','K0A_FSL']
REPORT=['K0A21_F1L','I_S21','I_S7','I_ARC_LF','I_LF','I_ARC_LP','I_LP']
EPS=['CMm5','CMm','CM','CM5F','RUN5','LATE4','LATE5']
import rebuild788 as RB

def canonical_key(z,base):
 k=copy.deepcopy(base);k.update(id='I_ARC_RB',deck=z['D'],S=z['S'],read=z['read'],actions=z['U'],tapes=z['swaps'],d=3,kind='IRREG',guard=False)
 k['geometry']=dict(N=83,cycles=[83],X=sorted(z['read']),bank=z['read'],support_X=z['X'],support_Y=z['Y'])
 return k

def makekey(a,base,t):
 if a.startswith('K0A21'):return base['K0A21']
 if a.startswith('K0A'):return base['K0A']
 if a.startswith('K0'):return base['K0']
 if a=='R63_W2':return base['R_6_3']
 if a in ['I_SB3L','I_LF','I_LP']:return base['IRREG_R6_3']
 if a=='I_ARC':return P787.makekey('I_ARC',base,t)
 if a=='I_ARC_RB':
  seed=int(digest([788000000,'key',a,t])[:16],16)
  return canonical_key(RB.build(seed,len(base['IRREG_R6_3']['read'])),base['IRREG_R6_3'])
 k=copy.deepcopy(P787.makekey('I_ARC',base,t));X=sorted(k['read']);Y=[p for p in range(83)if p not in X]
 sizes=(7,7)if a=='I_S7'else(21,20)if a=='I_S21'else(14,13)
 rng=np.random.Generator(np.random.PCG64(int(digest([788000000,'key',a,t])[:16],16)))
 sx=sorted(rng.choice(X,sizes[0],replace=False).tolist())if a=='I_SCAT'else X[:sizes[0]]
 sy=sorted(rng.choice(Y,sizes[1],replace=False).tolist())if a=='I_SCAT'else Y[:sizes[1]]
 if a in ['I_ARC_LF','I_ARC_LP']:return k
 acts=[];tapes=[]
 for _ in k['read']:
  P=list(range(83));ps=[]
  for pool in [sx,sy]:
   v=rng.permutation(pool).tolist()
   for j in range(3):x,y=v[2*j:2*j+2];P[x],P[y]=P[y],P[x];ps.append([x,y])
  acts.append([k['S'][P[p]]for p in range(83)]);tapes.append(ps)
 k.update(id=a,actions=acts,tapes=tapes,support_sizes=list(sizes),geometry=dict(N=83,cycles=[83],X=X,bank=k['read'],support_X=sx,support_Y=sy))
 return k

def auditkey(a,k):
 if a.startswith('K0A'):
  assert k['dial']['sizes']==([21,20]if a.startswith('K0A21')else[14,13])
  W=set(k['dial']['WF']+k['dial']['WN']);assert len(W)==sum(k['dial']['sizes'])
  assert all(x in W and y in W and x!=y for ps in k['tapes']for x,y in ps)
  assert len(k['tapes'])==len(k['read'])and all(len(ps)==8 for ps in k['tapes'])
  for j,ps in enumerate(k['tapes']):
   for n,(x,y)in enumerate(ps):
    assert ((x in k['dial']['WF'])!=(y in k['dial']['WF']))==k['dial']['crosses'][j][n],'K0A cross chance/pool changed'
  assert all(not any(u[p]==k['read'][a]for p in k['read'])for a,u in enumerate(k['actions']))
  assert k['d']==0 and k['guard']
  return True
 if a.startswith('K0')or a=='R63_W2':return True
 if a in ['I_SB3L','I_LF','I_LP']:return True
 z=k['geometry'];X=set(k['read']);sx=z['support_X'];sy=z['support_Y']
 assert set(sx)<=X and not set(sy)&X and len(sx)==len(set(sx))and len(sy)==len(set(sy))
 want=[7,7]if a=='I_S7'else[21,20]if a=='I_S21'else[14,13]
 assert [len(sx),len(sy)]==want
 if a!='I_SCAT':assert sx==sorted(X)[:want[0]]and sy==[p for p in range(83)if p not in X][:want[1]]
 for ps,u in zip(k['tapes'],k['actions']):
  assert len(ps)==6 and len(set(sum(ps,[])))==12
  assert all(set(p)<=set(sx)for p in ps[:3])and all(set(p)<=set(sy)for p in ps[3:])
  P=list(range(83))
  for x,y in ps:P[x],P[y]=P[y],P[x]
  assert u==[k['S'][P[p]]for p in range(83)]and not {u[p]for p in X}&X
 assert not {k['S'][p]for p in X}&X
 return True

def sourcearm(a):return 'IRREG_SB3L'if a in PRIMARY[:4]+['I_S7','I_S21']else'K0_F1L'if a.startswith(('K0A_F1L','K0A21'))else'K0_FSL'if a=='K0A_FSL'else a
def kind(a):
 if a in PRIMARY[:4]+['I_S7','I_S21']:return 'SB3L'
 if a.endswith('F1L')or a.startswith('K0A21'):return 'F1L'
 if a.endswith('FSL'):return 'FSL'
 if a.endswith('_LF'):return 'LF'
 if a.endswith('_LP'):return 'LP'
 return 'W1'if a=='K0_W1'else'W2'
def source(t,i,a):return B782.source782(t,i,sourcearm(a))
def orbit_spans(k):
 out={}
 for name in ['WF','WN']:
  sites=set(k['dial'][name]);vv=[]
  for cyc in k['dial']['cycles']:
   positions=[j for j,p in enumerate(cyc)if p in sites]
   if not positions:continue
   L=len(cyc);gaps=[(positions[(j+1)%len(positions)]-positions[j])%L or L for j in range(len(positions))]
   vv.append(dict(cycle_length=L,sites=len(positions),linear_span=max(positions)-min(positions),shortest_orbit_span=L-max(gaps)))
  out[name]=vv
 return out
def mapfree_source(q,t,i,name):
 b=T.S.book_for(i);assert q['book']==b['book']and q['A']==len(b['alphabet'])
 return dict(trial=t,index=i,A=q['A'],book=q['book'],language=b['language'],pt=q['pt'],source_hash=digest(q['pt']),plan_hash=digest(['781',q['law']]),w=0,mode='mapfree',back=0,back_short=False,back_variant='unchanged',source_tag=name,text_tag=name,site_scope='mapfree',law=q['law'],source_trial=q['trial'],source_object=q)
def packet(s,k,a,stage):
 p=B782.packet782(s,k,a,stage);p.update(text_kind=kind(a),settling=3 if kind(a)=='SB3L'else 0,slip_q=None)
 if a=='I_ARC_RB':
  z=dict(N=83,A=len(k['read']),D=k['deck'],S=k['S'],read=k['read'],U=k['actions'],swaps=k['tapes'])
  rebuilt=[RB.encode(z,b)for b in s['pt']];assert rebuilt==p['S'];p['S']=rebuilt
  p['packet_hash']=digest([p['trial'],a,stage,p['key_hash'],p['source_hash'],rebuilt])
 return p
def null(p):
 z=P787.null(p);return z
def measure(p):return T.measure780(p)|{'slip_q':None}
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);j=folder/'jobs.json';out=folder/'keys.jsonl';write(j,jobs)
 if not out.exists():
  tag=folder.parent.name+'_'+folder.name
  with(folder/'launch.log').open('wb')as log:
   rc=subprocess.run([str(G/'watch788'),tag,'240',str(D/'keyexec788.py'),str(j),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=log,stderr=subprocess.STDOUT).returncode
  assert rc==0,('keys',rc,(folder/'launch.log').read_text()[-2000:])
 kk={r['trial']:r for r in map(json.loads,out.open())};assert len(kk)==len(jobs);return kk
