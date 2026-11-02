"""T-only lexical models, prefix-monotone costs, and unchanged759 Gibbs."""
from finnish_v4_929_legacy_filler import *
P=C.c_void_p
LIB=C.CDLL(str(G/'source759.dylib'));LIB.sample759.argtypes=[C.c_int,C.c_int,P,P,P,P,C.c_int,P,C.c_int,P,C.c_uint64,P]
PL=read(G/'OPENINGS.json');PLANARR=[np.ascontiguousarray(PL[k],np.int32) for k in ['ids','neq','clauses']]
MODELS={}
def models(A):
 if A not in MODELS:
  texts=[(O/f'text{bid}.txt').read_text().split() for bid in SETS[A]['T']]
  counts=collections.Counter(w for ws in texts for w in ws);lex=set(read(O/f'lex{A}.json'));assert set(counts)==lex
  pairs=collections.Counter((a,b) for ws in texts for a,b in zip(ws,ws[1:]));total=sum(counts.values());V=len(counts)
  MODELS[A]=dict(lp=np.load(O/f'lm{A}.npy'),counts=counts,pairs=pairs,total=total,V=V,lex=lex,unknown_cost=math.log((total+.1*(V+1))/.1))
 return MODELS[A]
def gibbs(A,seed):
 m=models(A);ids,neq,clauses=PLANARR;vals=np.empty(len(PL['groups']),np.int32);offs=np.array(OFF,np.int32);lens=np.array(L,np.int32)
 for attempt in range(100):
  rc=LIB.sample759(A,len(vals),ids.ctypes.data,offs.ctypes.data,lens.ctypes.data,neq.ctypes.data,len(neq),clauses.ctypes.data,0,m['lp'].ctypes.data,seed+1000000*attempt,vals.ctypes.data);assert rc==0
  pt=split(vals[ids].tolist())
  if not any(pt[i][t:t+24]==pt[j][t:t+24] for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23)):return pt,attempt+1
 raise RuntimeError('Gibbs no24 retry cap')
def features(pt,A):
 m=models(A);abc=alphabet(A);ll=0.;oov=0;knownlong=0;closed=0;nt=0;uni=0.;bi=0.;unk=0
 for body in pt:
  s=np.asarray(body,np.int64);ix=((s[:-3]*A+s[1:-2])*A+s[2:-1])*A+s[3:];ll+=float(m['lp'][ix].sum());prev=None
  for w in ''.join(abc[x] for x in body).split(' ')[1:-1]:
   if not w:continue
   n=len(w);closed+=n;nt+=1;c=m['counts'].get(w,0)
   if not c:oov+=n;unk+=1
   elif n>=4:knownlong+=n
   u=math.log((m['total']+.1*(m['V']+1))/(c+.1));uni+=u
   # Interpolated word-bigram; conditioning and every weight are T-only.
   prob=(c+.1)/(m['total']+.1*(m['V']+1))
   if prev is not None:prob=(m['pairs'].get((prev,w),0)+10*prob)/(m['counts'].get(prev,0)+10)
   bi-=math.log(prob);prev=w
 return dict(score=ll,oov_chars=oov,long_known_chars=knownlong,closed_chars=closed,closed_tokens=nt,unknown_tokens=unk,unigram_cost=uni,bigram_cost=bi)
