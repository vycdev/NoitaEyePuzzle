"""Serial exact/tolerant consumer; each complete witness gets physical replay."""
from tol1001_common import *
from tol1001_models import catalog
from tol1001_physical import replay,decode
from tol1001_physical27 import replay as replay27
CLASSES={27:['vw','ck'],30:['vw','ck','aäå','oö']}
def cost(x,y,A,orth):
 if x==y:return 0
 return 0 if orth and any(ABC[A][x]in g and ABC[A][y]in g for g in CLASSES[A])else 1
def corrections(pt,crib,A,orth):return [[b,t,c,pt[b][t],cost(c,pt[b][t],A,orth)]for b,row in enumerate(crib)for t,c in enumerate(row)if c!=pt[b][t]]
def call(name,model,A,ct,crib,e=0,orth=False,cap=60,fixed=None,domains=None,mode=0,limit=1000,fault=0,skip=-1,exact=False,verify=True):
 check(cap);assert len(ct)==len(crib)
 spec=next(s for s in catalog(A)if s['id']==model);domains=spec['domains']if domains is None else domains
 args=[83,A,len(ct),A,cap,limit,mode,fault,skip]
 if not exact:args += [e,int(orth)]
 for d in domains:args += [len(d)]+d
 args += [-1]*83 if fixed is None else fixed
 for b,c in zip(ct,crib):args += [len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
 if ip.exists() or op.exists():
  assert ip.read_text()==' '.join(map(str,args))+'\n' and op.exists(),('RESUME INPUT MISMATCH',name)
  saved=[json.loads(x)for x in(G/'calls1001.jsonl').read_text().splitlines()if json.loads(x)['name']==name]
  assert len(saved)==1 and saved[0]['output_sha256']==sha(op)
  return saved[0],[json.loads(x)for x in op.read_text().splitlines()][:-1]
 ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:
  subprocess.run([str(G/(f'exact{A}'if exact else'engine')),str(G/'tables'/f'{A}_{model}.actions')],stdin=fi,stdout=fo,check=True,timeout=cap+30)
 wall=time.monotonic()-start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1];hs=rows[:-1];assert summary['hits']==len(hs)
 for h in hs if verify else []:
  replay(model,h['w'],h['q'],h['text'],ct,A)
  if A==27:replay27(model,h['w'],h['q'],h['text'],ct)
  cc=corrections(h['text'],crib,A,orth);costs=[sum(x[4]for x in cc if x[0]==b)for b in range(len(ct))]
  assert max(costs,default=0)<=e,(name,costs,e)
  if not exact and(e or orth):assert cc==h['corrections']and costs==h['errors']
 summary.update(name=name,model=model,A=A,e=e,orth=orth,exact=exact,fault=fault,verified=verify,input_sha256=sha(ip),output_sha256=sha(op),wall_seconds=wall,cpu_seconds=(after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime),cap_seconds=cap,domain=math.prod(map(len,domains)))
 append(G/'calls1001.jsonl',summary)
 if len(list((G/'outputs').iterdir()))%25==0 or wall>2:print(name,summary['status'],summary['hits'],round(wall,3),flush=True)
 return summary,hs

def keyset(hs):return {(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])),tuple(map(tuple,h.get('corrections',[]))))for h in hs}
