"""Six996scalar survivors with their numeric card naming replaced by GEO."""
from geo998_common import *
from geo998_search import orders as _orders
@functools.lru_cache(None)
def orders():return _orders()
IDS=['QW','TD','RJ','LR','GJ','QR'];ALPHA={'QW':27,'TD':27,'RJ':30,'LR':27,'GJ':27,'QR':30}
LOG={pow(4,x,167):x for x in range(83)}
def steps(p):
 A=ALPHA[p]
 return [((a+1)**2%83 if p=='QW'else(a+1)*(a+2)//2%83 if p=='TD'else pow(a+1,81,83)if p=='RJ'else a+1 if p=='LR'else((a+1)^((a+1)>>1))+1 if p=='GJ'else LOG[(a+2)**2%167])for a in range(A)]
def encode(p,key,pt):
 o,m,q,b=key;deck=orders()[o]['order'];jumps=steps(p);out=[]
 for row in pt:
  x=q;body=[]
  for a in row:x=(x+m*jumps[a])%83;body.append((deck[x]+b)%83)
  out.append(body)
 return out

def physical(p,key,pt):
 # Independent original996arithmetic equations; QR uses multiplication inF167.
 o,m,q,b=key;deck=orders()[o]['order'];out=[]
 for row in pt:
  state=pow(4,q,167)if p=='QR'else q;body=[]
  for a in row:
   n=a+1
   if p=='QR':state=state*pow((a+2)**2%167,m,167)%167;position=next(z for z in range(83)if pow(4,z,167)==state)
   else:
    jump=n*n%83 if p=='QW'else sum(range(1,n+1))%83 if p=='TD'else pow(n,81,83)if p=='RJ'else n if p=='LR'else(n^(n>>1))+1
    state=(state+m*jump)%83;position=state
   body.append((deck[position]+b)%83)
  out.append(body)
 return out

def decode(p,key,ct,depth=False):
 o,m,q,b=key;inv=orders()[o]['q'];letters={m*s%83:a for a,s in enumerate(steps(p))};out=[];d=0
 for row in ct:
  x=q;body=[]
  for y in row:
   z=inv[(y-b)%83];a=letters.get((z-x)%83)
   if a is None:return(None,d)if depth else None
   d+=1;body.append(a);x=z
  out.append(body)
 return(out,d)if depth else out

def solve(name,p,ct,oset=None,ms=None,qs=None,bs=None,cap=1200):
 oset=orders()if oset is None else oset;ms=list(range(1,83))if ms is None else ms;qs=list(range(83))if qs is None else qs;bs=list(range(83))if bs is None else bs
 ip=G/'inputs'/f'{name}.in';op=G/'outputs'/f'{name}.jsonl';assert not op.exists(),('NO_REPEAT',name)
 data=[ALPHA[p],len(ct),len(oset),len(ms),len(qs),len(bs),cap,*steps(p)]
 for o in oset:data +=[o['id'],*o['q']]
 data += ms+qs+bs
 for row in ct:data +=[len(row),*row]
 ip.write_text(' '.join(map(str,data))+'\n');t=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as src,op.open('w')as dst:subprocess.run([str(G/'arithmetic')],stdin=src,stdout=dst,check=True,timeout=cap+30)
 elapsed_wall=time.monotonic()-t;after=resource.getrusage(resource.RUSAGE_CHILDREN);out=[json.loads(s)for s in op.read_text().splitlines()];s=out[-1];w=out[:-1]
 assert s['hits']==len(w)and sum(s['depth_histogram'].values())==s['keys']
 s.update(name=name,prior=p,alphabet=ALPHA[p],branch='arithmetic',wall_seconds=elapsed_wall,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,input_sha256=sha(ip),output_sha256=sha(op));append(R/'CALLS998.jsonl',s);return w,s

def replay_witness(p,w,ct):
 key=(w['order'],w['m'],w['q'],w['b']);assert physical(p,key,w['text'])==ct;return sum(map(len,ct))
