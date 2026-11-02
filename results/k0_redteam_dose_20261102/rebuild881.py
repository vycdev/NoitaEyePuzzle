"""Independent physical K0 implementation, written before producer inspection.
Frame reference: THEORY870; support/acceptance: THEORY866/SPEC797.
Own RNG for fresh frames; actual Mulberry32 core-tape stream retained.
"""
from common881 import *
class Stream:
 def __init__(self,trial):
  self.s=int.from_bytes(hashlib.sha256(json.dumps([271000000,'core8',trial],separators=(',',':')).encode()).digest()[:4],'little')
 def word(self):
  self.s=(self.s+0x6D2B79F5)&0xffffffff;t=self.s;t=((t^(t>>15))*(t|1))&0xffffffff;t^=(t+(((t^(t>>7))*(t|61))&0xffffffff))&0xffffffff
  return (t^(t>>14))&0xffffffff
 def below(self,n):return (self.word()*n)//(1<<32)
def order(S):
 out=[];seen=set()
 for p in range(len(S)):
  while p not in seen:seen.add(p);out.append(p);p=S[p]
 return out
def supports(S,read,F,Q=False):
 o=order(S);P={p for p in read if S[p]in read}
 if Q:
  w=[];p=0;seen=set();span=0
  while p not in seen:
   seen.add(p)
   if p in F:w.append(p)
   if len(w)==14:break
   p=S[p];span+=1
  assert len(w)==14 and P<=set(w)
 else:
  W=set(P)
  for p in o:
   if len(W)>=max(14,len(P)):break
   if p in F:W.add(p)
  w=[p for p in o if p in W]
 return w,[p for p in o if p not in F][:13]
def frame(A,rng,irreg=False):
 read=rng.sample(range(83),A)
 if irreg:
  # Uniform ordered non-neighbour bank: uniform weak compositions, uniform root.
  cuts=sorted(rng.sample(range(83-A-1),A-1));marks=[-1,*cuts,83-A-1]
  gaps=[2+marks[i]-marks[i-1]-1 for i in range(1,len(marks))];p=rng.randrange(83);read=[]
  for d in gaps:read.append(p);p=(p+d)%83
  S=[(p+1)%83 for p in range(83)]
 else:S=None
 F=set(read)|set(rng.sample([p for p in range(83)if p not in read],41-A));N=set(range(83))-F
 if S is None:
  S=list(range(83))
  for region in (sorted(F),sorted(N)):
   v=region[:];rng.shuffle(v)
   for p,q in zip(region,v):S[p]=q
  k=sum(rng.random()<.015673386 for _ in range(41))
  for x,y in zip(rng.sample(sorted(F),k),rng.sample(sorted(N),k)):S[x],S[y]=S[y],S[x]
 deck=rng.sample(range(83),83)
 return dict(S=S,read=read,F=sorted(F),deck=deck)
def actions(key,trial,irreg=False,fault=None):
 S=key['S'];read=key['read'];R=set(read);wf,wn=supports(S,read,set(key['F']),key.get('Q',False));rng=Stream(trial);W=wf+wn;U=[];tapes=[];attempts=[]
 for a in range(len(read)):
  for attempt in range(1,100001):
   T=list(range(83));tape=[]
   for _ in range(8):
    x=W[rng.below(len(W))];cross=rng.below(1000000000)<15673386;pool=(wn if x in wf else wf)if cross else(wf if x in wf else wn);pool=[p for p in pool if p!=x];y=pool[rng.below(len(pool))];T[x],T[y]=T[y],T[x];tape.append([x,y])
   u=[S[T[p]]for p in range(83)]
   if fault=='legality':ucheck=[T[S[p]]for p in range(83)]
   else:ucheck=u
   if (not(set(ucheck[p]for p in R)&R)if irreg else read[a]not in {ucheck[p]for p in R}):break
  else:raise RuntimeError('CAP')
  U.append(u);tapes.append(tape);attempts.append(attempt)
 key.update(actions=U,tapes=tapes,attempts=attempts,WF=wf,WN=wn,irreg=irreg,d=key.get('d',0));return key
def make_key(trial,A,irreg=False,d=0):
 k=frame(A,random.Random(seed('frame',trial,A)),irreg);k['d']=d;return actions(k,trial,irreg)
ENC=None
def encode(pt,key):
 global ENC
 if ENC is None:
  ENC=C.CDLL(str(G/'encoder881.dylib'));ENC.encode881.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*5+[C.c_void_p]*2
 ints=lambda x:(C.c_int*len(x))(*x)
 out=(C.c_int*len(pt))();guards=C.c_int();rotate=int(key.get('irreg',key.get('kind')=='IRREG'));read=key['read'];spare=key.get('spare',next(x for x in range(83)if x not in read))
 rc=ENC.encode881(ints(pt),len(pt),ints(key['deck']),ints(read),ints(sum(key['actions'],[])),ints(key['S']),len(read),key.get('d',0),rotate,int(key.get('guard',True)),spare,out,C.byref(guards));assert rc==0,('encode',rc)
 return list(out),guards.value

def first():
 clock('A_rebuild_before');k=make_key(881000000,27);pt=[random.Random(seed('first-source',p)).randrange(27) for p in range(1027)];ct,g=encode(pt,k)
 from inverse881 import decode
 assert decode(ct,k)==pt
 from observer881 import measure
 packet=[ct[o:o+n]for o,n in zip(OFF,L)];r,h=measure(packet)
 write(D/'FIRST_OUTPUT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),key_sha=digest(k),cipher_sha=digest(ct),decoded_exact=True,guards=g,row=r,windows=len(h),scope='K0P fixed d0; Q constructive law follows before comparisons'))
 write(G/'first_key.json',k);write(G/'first_packet.json',packet);checkpoint('A_first_output')
if __name__=='__main__':first()
