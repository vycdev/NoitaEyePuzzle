from m65_common import *
from m65_models import *
from m65_readability import features,independent_features
import numpy as np,ctypes as C
LIB=None;POS=None;LETTERS=None;AT={}
def array(x):return np.ascontiguousarray(x,dtype=np.int32)
def lib():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'census963.dylib'))
  for name in ['census963','recount963']:getattr(LIB,name).argtypes=[C.c_void_p]*5+[C.c_int]*3+[C.c_double]+[C.c_void_p]*3
 return LIB
def tables(m):
 global POS,LETTERS
 if POS is None:
  POS=array([[deck(u,v).index(y)for y in range(83)]for u in range(27)for v in range(27)]);LETTERS=array([order(u,v)for u in range(27)for v in range(27)])
 if m not in AT:
  aa=array([[[action(m,d,h,r)for r in range(27)]for h in range(voices(m))]for d in range(3)]);AT[m]=(aa,np.ascontiguousarray(np.argsort(aa,axis=-1),dtype=np.int32),array(chart(m)[0]))
 return POS,LETTERS,*AT[m]
def census(packet,independent=False):
 m=packet['model'];clock('before_recount'if independent else'before_search',model=m);t=time.monotonic();P,letters,A,AI,B=tables(m);xs=array(flatten(packet['ciphertext']));keys=np.empty((10000,4),np.int32);stats=np.zeros(4,np.uint64);depth=np.zeros(9,np.int32);mode={'MV2':1,'MV3':2,'MVA':3}.get(m,0)
 f=lib().recount963 if independent else lib().census963;n=f(xs.ctypes.data,P.ctypes.data,(A if independent else AI).ctypes.data,B.ctypes.data,letters.ctypes.data,voices(m),mode,10000,900.,keys.ctypes.data,stats.ctypes.data,depth.ctypes.data);elapsed=time.monotonic()-t;charge(('recount_'if independent else'census_')+m,elapsed)
 return dict(model=m,status='EXHAUSTIVE'if not stats[3]else'INCOMPLETE',domain=int(stats[0]),keys_tested=int(stats[1]),legal=int(stats[2]),cap=int(stats[3]),keys=sorted(keys[:n].tolist()),depths=depth.tolist(),seconds=elapsed)
def normalize(pt):return[[ABC.index(c)for c in s]for s in pt]
def solve(packet):
 assert set(packet)<=set(['model','ciphertext']);out=census(packet);m=packet['model'];rows=[];t=time.monotonic()
 for key in out.pop('keys'):
  pt=decode(m,key,packet['ciphertext']);assert pt is not None and encode(m,key,pt)==packet['ciphertext'];rows.append(dict(key=key,plaintext=pt,features=features(normalize(pt))))
 out['candidates']=rows;out['accepted_indices']=[i for i,c in enumerate(rows)if c['features']['accepted_v3']];out['selected']=min(out['accepted_indices'],key=lambda i:(-rows[i]['features']['score'],rows[i]['key']))if out['accepted_indices']else None;charge('scoring_'+m,time.monotonic()-t);return out

def independent_encrypt(m,key,pt):
 # Face-to-site trajectory, rather than repeatedly composing a forward deck.
 u,v,d,q=key;initial=deck(u,v);rank=order(u,v);bank=chart(m)[0];out=[]
 for row in pt:
  pos={face:(site-q)%83 for site,face in enumerate(initial)};h=d%voices(m);cipher=[]
  for c in row:
   r=rank.index(ABC.index(c));cipher.append(next(face for face,site in pos.items()if site==bank[r]));a=action(m,d,h,r);inverse={old:new for new,old in enumerate(a)};pos={face:inverse[site]for face,site in pos.items()};h=nextvoice(m,h,ABC.index(c))
  out.append(cipher)
 return out

def independent_decrypt(m,key,ct):
 u,v,d,q=key;initial=deck(u,v);letters=order(u,v);bank=chart(m)[0];out=[]
 for row in ct:
  pos={face:(site-q)%83 for site,face in enumerate(initial)};h=d%voices(m);text=[]
  for face in row:
   if pos[face]not in bank:return None
   r=bank.index(pos[face]);a=letters[r];text.append(ABC[a]);P=action(m,d,h,r);inverse={old:new for new,old in enumerate(P)};pos={y:inverse[x]for y,x in pos.items()};h=nextvoice(m,h,a)
  out.append(''.join(text))
 return out

def compare(packet,out):
 other=census(packet,True);m=packet['model'];assert other['status']==out['status']=='EXHAUSTIVE';assert other['domain']==other['keys_tested']==out['domain']==out['keys_tested']==domain(m);assert other['legal']==out['legal']==len(out['candidates']);assert other['keys']==[c['key']for c in out['candidates']];assert other['depths']==out['depths'];t=time.monotonic();chars=0
 for c in out['candidates']:
  assert independent_decrypt(m,c['key'],packet['ciphertext'])==c['plaintext'];assert independent_encrypt(m,c['key'],c['plaintext'])==packet['ciphertext'];f=independent_features(normalize(c['plaintext']));assert f['accepted_v3']==c['features']['accepted_v3'];chars+=1027
  for k in f:
   if k!='accepted_v3':assert abs(f[k]-c['features'][k])<1e-7
 charge('literal_audit_'+m,time.monotonic()-t)
 return dict(label='PASS',domain=other['domain'],visited=other['keys_tested'],legal=other['legal'],depths=other['depths'],reencrypted_characters=chars,seconds=other['seconds'],independence='Separate reversed forward-deck census versus inverse-position census, exact key set and nine independent-body maximum prefixes; physical face trajectories and scalar language replay. Frozen generator/reader tables are shared model definitions, not independently derived scientific assumptions.')
