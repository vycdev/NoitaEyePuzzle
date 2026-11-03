from cll988_common import *
from lfnm984_physical import replay
VARIANTS={'baseline':0,'a_forward':1,'b_domains':2,'c_shared':4,'d_order':8,'e_nogood':16,'all':31,'no_a':30,'no_b':29,'no_c':27,'no_d':23,'no_e':15}
def keyset(h):return{(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in h}
def call(name,ct,crib,cap=60,N=83,A=27,base=27,dom=None,fixed=None,mode=0,fault=0,skip=-1,limit=100000,flags=31,horizon=12,probe_budget=128,truthq=None,original=False,engine=None):
 check_new(cap);dom=dom or[list(range(base))for _ in range(4)];fixed=[-1]*N if fixed is None else fixed
 args=[N,A,len(ct),base,cap,limit,mode,fault,skip]
 if not original:args +=[flags,horizon,probe_budget,int(truthq is not None)]
 for d in dom:args +=[len(d)]+d
 args+=fixed
 if truthq is not None and not original:args+=truthq
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,args))+'\n')
 binary=engine or (Path(read(R/'PINS988.json')['files']['results/leading_free_naming_981_20261103/generated/engine']['path'])if original else G/'engine')
 start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:p=subprocess.run([str(binary)],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+30)
 duration=time.monotonic()-start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 charge(name,duration,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
 assert p.returncode==0,(name,p.returncode,p.stderr)
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];h=rows[:-1];assert s['summary']
 s.update(name=name,cap_seconds=cap,wall_seconds=duration,input_sha256=sha(ip),output_sha256=sha(op),N=N,A=A,base=base,domain=math.prod(map(len,dom)),flags=flags,original=original,engine_sha256=sha(binary),horizon=horizon,probe_budget=probe_budget)
 if s['exhaustive']and fault!=2:assert s['words']==s['domain'],'keyword coverage'
 append(R/'CALLS988.jsonl',s)
 for row in h:
  replay(row['w'],row['q'],row['text'],ct,N,A)
  assert all(b[:len(c)]==c for b,c in zip(row['text'],crib))
 print(name,s['status'],s['hits'],round(duration,3),s['nodes'],flush=True)
 return s,h
