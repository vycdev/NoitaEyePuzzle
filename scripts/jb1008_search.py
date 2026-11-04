"""Serial bounded puzzle calls with separate physical re-encryption."""
import sys;sys.dont_write_bytecode=True
from jb1008_common import *
from jb1008_models import catalog
from tol1001_physical import replay,decode,encrypt
CLASSES={27:['vw','ck'],30:['vw','ck','aäå','oö']}
def cost(x,y,A,orth):return int(x!=y and not(orth and any(ABC[A][x]in g and ABC[A][y]in g for g in CLASSES[A])))
def corrections(pt,crib,A,orth):return [[b,t,c,pt[b][t],cost(c,pt[b][t],A,orth)]for b,row in enumerate(crib)for t,c in enumerate(row)if c!=pt[b][t]]
def keyset(hs):return {(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])),tuple(map(tuple,h.get('corrections',[]))))for h in hs}
def call(name,A,ct,crib,e=0,orth=False,cap=60,fixed=None,domains=None,mode=0,limit=10000,fault=0,old=False,verify=True):
 check(cap);domains=catalog(A)[0]['domains']if domains is None else domains;args=[83,A,len(ct),A,cap,limit,mode,fault,-1,e,int(orth)]
 for d in domains:args += [len(d)]+d
 args += [-1]*83 if fixed is None else fixed
 for b,c in zip(ct,crib):args += [len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
 ip.write_text(' '.join(map(str,args))+'\n');t=time.monotonic();a=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/('old1006'if old else'engine')),str(G/'tables'/f'{A}_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=cap+15)
 b=resource.getrusage(resource.RUSAGE_CHILDREN);wall=time.monotonic()-t;raw=[json.loads(x)for x in op.read_text().splitlines()];s=raw[-1];hs=[x for x in raw if 'q'in x];stats=[x for x in raw if x.get('keyword_stats')];assert s['summary']and s['hits']==len(hs)
 for h in hs if verify else []:
  replay('M61_A4',h['w'],h['q'],h['text'],ct,A);assert all(h['w'][i]in domains[i]for i in range(4));assert fixed is None or all(p<0 or h['q'][y]==p for y,p in enumerate(fixed))
  cc=corrections(h['text'],crib,A,orth);err=[sum(x[4]for x in cc if x[0]==b)for b in range(len(ct))];assert max(err,default=0)<=e,(name,err,e)
  if e or orth:assert cc==h['corrections']and err==h['errors']
 s.update(name=name,A=A,e=e,orth=orth,old=old,fault=fault,verified=verify,cap_seconds=cap,wall_seconds=wall,cpu_seconds=b.ru_utime+b.ru_stime-a.ru_utime-a.ru_stime,input_sha256=sha(ip),output_sha256=sha(op),domain=math.prod(map(len,domains)),keyword_records=len(stats))
 append(G/'calls1008.jsonl',s)
 if wall>2:print(name,s['status'],len(hs),round(wall,3),flush=True)
 return s,hs
