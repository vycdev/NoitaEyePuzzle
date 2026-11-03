from lfnm984_common import *
from lfnm984_independent import replay
def call(name,ct,crib,cap=60,N=83,A=27,base=27,dom=None,fixed=None,mode=0,fault=0,skip=-1,limit=100000):
 check_new(cap);dom=dom or[list(range(base))for _ in range(4)];fixed=[-1]*N if fixed is None else fixed
 args=[N,A,len(ct),base,cap,limit,mode,fault,skip]
 for d in dom:args +=[len(d)]+d
 args+=fixed
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,args))+'\n')
 t=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:p=subprocess.run([str(G/'engine')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+30)
 elapsed=time.monotonic()-t;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 charge(name,elapsed,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
 assert p.returncode==0,(name,p.returncode,p.stderr)
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];h=rows[:-1];assert s['summary']
 s.update(name=name,cap_seconds=cap,wall_seconds=elapsed,input_sha256=sha(ip),output_sha256=sha(op),N=N,A=A,domain=math.prod(map(len,dom)))
 if s['exhaustive']and fault!=2:assert s['words']==s['domain'],'keyword coverage'
 # A malformed mutant witness is deliberately recorded before replay rejects it.
 with(G/'calls.jsonl').open('a')as f:f.write(canon(s)+'\n')
 t=time.monotonic()
 for row in h:
  replay(row['w'],row['q'],row['text'],ct,N,A)
  assert all(b[:len(c)]==c for b,c in zip(row['text'],crib))
 charge(name+'_independent_replay',time.monotonic()-t)
 print(name,s['status'],s['hits'],round(elapsed,3),flush=True)
 return s,h
def keyset(h):return{(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in h}
