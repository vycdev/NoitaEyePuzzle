"""Frozen881 REAL plans; unchanged75932-sweep Gibbs fill with explicit public-book LM."""
from common902 import *
P=C.c_void_p
LIB=C.CDLL(str(G/'source759.dylib'))
LIB.sample759.argtypes=[C.c_int,C.c_int,P,P,P,P,C.c_int,P,C.c_int,P,C.c_uint64,P]
PLANS={n:read(G/(n+'.json')) for n in ['REAL27','REAL30','NONE']}
CACHE={}
def ptr(a):return a.ctypes.data

def sample(A,name,logp,seed):
 p=PLANS[name]
 if name not in CACHE:
  CACHE[name]=[np.ascontiguousarray(p[k],np.int32) for k in ['ids','neq','clauses']]
 ids,neq,clauses=CACHE[name];vals=np.empty(len(p['groups']),np.int32);offs=np.array(OFF,np.int32);lengths=np.array(L,np.int32)
 code=LIB.sample759(A,len(vals),ptr(ids),ptr(offs),ptr(lengths),ptr(neq),len(neq),ptr(clauses),len(p['clauses']),ptr(logp),seed,ptr(vals))
 assert code==0,('sample759',name,A,seed,code)
 pt=split(vals[ids].tolist())
 # Original881 rejects accidental24-copy suffixes. Fixed maximum attempts here;
 # caller resamples with a deterministic increment, never drops a graded record.
 bad=any(pt[i][t:t+24]==pt[j][t:t+24] for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23))
 return pt,bad

def draw(A,name,lp,seed):
 for attempt in range(1000):
  pt,bad=sample(A,name,lp,seed+1000000*attempt)
  if not bad:return pt,attempt+1
 raise RuntimeError('1000 failed no24 source attempts')

def score(pt,A,lp,lex):
 ll=0.;oov=0;chars=0;tokens=0;unknown=0
 abc=alphabet(A)
 for b in pt:
  s=np.array(b,np.int64);ix=((s[:-3]*A+s[1:-2])*A+s[2:-1])*A+s[3:];ll+=float(lp[ix].sum())
  # Only tokens bracketed by two observed spaces are irrevocably complete.
  # Both boundary fragments are ignored, even if they happen to form a word.
  text=''.join(abc[x] for x in b);ws=text.split(' ')[1:-1]
  for w in ws:
   if not w:continue
   n=len(w);chars+=n;tokens+=1
   if w not in lex:oov+=n;unknown+=1
 return dict(score=ll,oov_chars=oov,closed_chars=chars,closed_tokens=tokens,oov_tokens=unknown)

if __name__=='__main__':
 t=time.monotonic();rows=[]
 for A in [27,30]:
  lp=np.load(G/f'lm{A}.npy');lex=set(read(G/f'lex{A}.json'))
  for name in [f'REAL{A}','NONE']:
   for j in range(2):
    pt,attempts=draw(A,name,lp,90201000+A*100+j);rows.append(dict(A=A,plan=name,attempts=attempts,**score(pt,A,lp,lex)))
 write(R/'SOURCE_PREFLIGHT.json',dict(rows=rows,seconds=time.monotonic()-t,per_draw_seconds=(time.monotonic()-t)/len(rows)))
 print(canon(read(R/'SOURCE_PREFLIGHT.json')))
 charge('stage1_source_preflight',time.monotonic()-t)
