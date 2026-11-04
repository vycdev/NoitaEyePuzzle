"""One serial worker, unchanged981 DFS and corrected991 witness selection."""
from nfn994_common import *
from nfn994_models import domains
from nfn994_physical import replay

def call(name,model,n,ct,crib,cap=60,fixedq=None,dom=None,mode=0,fault=0,skip=-1,limit=1000,verify=True):
 check_new(cap);dom=domains(model,n)if dom is None else dom
 args=[83,n,len(ct),n,cap,limit,mode,fault,skip]
 for d in dom:args +=[len(d)]+d
 args +=[-1]*83 if fixedq is None else fixedq
 for body,c in zip(ct,crib):args +=[len(body),len(c)]+body+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists()
 ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:
  p=subprocess.Popen([str(G/'engine'),str(G/'tables'/f'{model}_{n}.actions'),'0'if model=='CL'else'2'if model=='M63_G1'else'1'],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True)
  try:_,stderr=p.communicate(timeout=cap+30)
  finally:
   if p.poll()is None:p.terminate();p.wait(timeout=10)
 assert p.returncode==0,stderr
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];diag=rows[-2];hs=rows[:-2];assert diag['diagnostic']
 wall=time.monotonic()-start;charge(name,wall)
 s.update(name=name,model=model,n=n,wall_seconds=wall,input_sha256=sha(ip),output_sha256=sha(op),cap_seconds=cap,domain=math.prod(map(len,dom)),cap_frontier=diag['cap_frontier'],death_top=sorted(diag['deaths'],key=lambda z:sum(z[3:]),reverse=True)[:8],death_reasons=['invalid_reader','crib_mismatch','prefix_binding','empty_frontier'],visited_keyword_fraction=s['words']/math.prod(map(len,dom)),completed_keyword_lower_fraction=max(0,s['words']-(not s['exhaustive']))/math.prod(map(len,dom)))
 assert s['hits']==len(hs)
 if s['exhaustive']:assert s['words']==math.prod(map(len,dom))-(fault==2)
 append(G/'calls.jsonl',s)
 if verify:
  for h in hs:
   replay(model,h['w'],h['q'],h['text'],ct,n);assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
 print(name,s['status'],s['hits'],round(wall,4),flush=True);return s,hs

def hits(name):return[json.loads(s)for s in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()][:-2]
def keyset(hs):return{(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))for h in hs}
def seal(names,path):write(path,dict(outputs=[dict(name=x,sha256=sha(G/'outputs'/(x+'.jsonl')))for x in names],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),grading_after_seal=True))
def selected(hs):return min(hs,key=lambda h:(h['w'],h['q']))if hs else None
