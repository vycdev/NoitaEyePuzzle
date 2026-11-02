"""Real source/key/encoder/separate decoder/detector/row path."""
from common878 import *
import subprocess,copy
import metrics878 as M
from codec878 import make_key
from decoder878 import decode
from census878 import graph
class Bridge:
 def __init__(self,tag):
  self.log=(G/(tag+'.node.log')).open('w');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(D/'bridge878.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,env=os.environ)
 def call(self,**q):
  self.p.stdin.write(canon(q)+'\n');self.p.stdin.flush()
  line=self.p.stdout.readline()
  if not line:raise RuntimeError(('bridge EOF',self.p.poll(),q))
  return json.loads(line)
 def close(self):
  self.p.stdin.close();self.p.stdout.close();rc=self.p.wait(timeout=30);self.log.close();assert rc==0
NATIVE=None
def encode(pt,key):
 global NATIVE
 if NATIVE is None:
  NATIVE=C.CDLL(str(G/'source878.dylib'));NATIVE.codec759.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*4+[C.c_void_p]
 out=(C.c_int*len(pt))();ints=lambda a:(C.c_int*len(a))(*a)
 rc=NATIVE.codec759(ints(pt),len(pt),ints(key['deck']),ints(key['read']),ints(sum(key['actions'],[])),ints(key['S']),len(key['read']),key.get('d',0),2 if key['kind']=='IRREG'else 0,0,out)
 assert rc==0;return list(out)
def key(bridge,trial,A,machine):
 if machine=='I_ARC':return dict(make_key(trial,A),kind='IRREG',guard=False)
 k=bridge.call(kind='key',trial=trial,A=A);assert not k.get('not_built'),'K0P key rejection cap';return k
def augment(S,r,H):
 z=graph([(h['i'],h['j'],h['d'],h['s'],h['t'])for h in H]);r.update({k:z[k]for k in ('class_histogram','confinement','bodies_in_no_class')})
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 r.update(E8=sum(r['bins'][:2])/r['S2']if r['S2']else None,n5=r['component_sizes'].count(5),extras=sum((h['i'],h['j'],h['s'],h['u'],h['n'])not in special for h in H),length_range=[min(h['n']for h in H),max(h['n']for h in H)]if H else None,offsets=[h['d']for h in H])
 mf=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 nf=r['doubles']==0 and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 rawfloor=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 r.update(MF=mf,CMm=bool(mf and nf),CM5F=bool(rawfloor and nf and r['largest']<=5 and r['n5']>=12),LATE4=bool(r['bins'][3]>=28 and r['bins'][2]<=24))
 assert r['CMm5']==(r['CMm']and r['largest']<=5)
 return r
def packet(source,k,law,machine,trial,index,stage):
 pt=source['pt'];S=[encode(p,k)for p in pt]
 for p,c in zip(pt,S):
  recovered,guards=decode(c,k);assert recovered==p and guards==0
 r,H=M.measure(S);augment(S,r,H)
 r.update(trial=trial,index=index,law=law,machine=machine,cell=law+'__'+machine,stage=stage,language=source['language'],book=source['book'],source_hash=digest(pt),packet_hash=digest(S),parent_hash=None,generator_inputs=source.get('generator_inputs',['conditioned SB3L anchor']),null_law=None)
 return dict(S=S,H=H,row=r,key=k,pt=pt)
def recount_packet(p):
 from recount878 import recount
 r,H=recount(p['S']);assert H==p['H'];augment(p['S'],r,H)
 assert all(canon(v)==canon(p['row'][k])for k,v in r.items()),[(k,v,p['row'][k])for k,v in r.items()if canon(v)!=canon(p['row'][k])]
 return len(r)
def null_packet(p,trial):
 # Unchanged759 null channel, including its conditional global chart move.
 global NATIVE
 k=p['row'];mask=[0]*1027;fixed=[0]*1027
 for i,o in enumerate(OFF):
  for t in range(OPEN[i]+1):fixed[o+t]=1
 for h in p['H']:
  for body,t in [(h['i'],h['s']-1),(h['i'],h['t']),(h['j'],h['u']-1),(h['j'],h['v'])]:
   if 0<=t<L[body]:fixed[OFF[body]+t]=1
  for t in range(h['n']):mask[OFF[h['i']]+h['s']+t]=mask[OFF[h['j']]+h['u']+t]=1
 ints=lambda a:(C.c_int*len(a))(*a)
 NATIVE.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
 out=(C.c_int*1027)();perm=(C.c_int*83)();info=(C.c_int*11)()
 rc=NATIVE.null759(ints(sum(p['S'],[])),ints(mask),ints(fixed),ints(OFF),ints(L),seed('759-null',trial,k['cell']),out,perm,info);assert rc==0,('null759',rc)
 S=[list(out)[o:o+n]for o,n in zip(OFF,L)]
 for i,(a,b)in enumerate(zip(p['S'],S)):
  assert collections.Counter(a)==collections.Counter(b) and a[:OPEN[i]+1]==b[:OPEN[i]+1]
  assert all(not mask[OFF[i]+t]or b[t]==perm[a[t]]for t in range(L[i]))
 r,H=M.measure(S);augment(S,r,H);r.update({f:k[f]for f in ('trial','index','law','machine','stage','language','book','source_hash','generator_inputs')})
 r.update(cell=k['cell']+'_NULL',parent_hash=k['packet_hash'],packet_hash=digest(S),null_law=k['law'],null_receipt=dict(channel='unedited759',accepted=info[0],free=info[1],attempts=list(info)[2:],permutation=list(perm)))
 return dict(S=S,H=H,row=r)
