"""946 full-text v3 acceptance; copied feature routines, original thresholds."""
from dnam961_t2_framecommon import *
import numpy as np
O=G/'v3';BASE=read(ROOT/'results/a27_speed_20261102/CALIBRATION.json')['rules'];RULE=read(ROOT/'results/a27_speed_20261102/READABILITY_FREEZE.json')['rules']['27'];MODEL=None
alphabet=lambda A:ABC

def models(A):
 global MODEL
 if MODEL is None:
  texts=[(O/f'text{b}.txt').read_text().split()for b in [11,84]];counts=collections.Counter(w for ws in texts for w in ws);pairs=collections.Counter((a,b)for ws in texts for a,b in zip(ws,ws[1:]));total=sum(counts.values());V=len(counts);MODEL=dict(counts=counts,pairs=pairs,total=total,V=V,lp=np.load(O/'lm27.npy'))
 return MODEL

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

ALPHAS=[1.,10.,100.]
def features_v3(pt,A):
 f=features(pt,A);m=models(A);abc=alphabet(A);pairs=0;ascending=0;tri=0;repeat=0;llr={a:0. for a in ALPHAS}
 for body in pt:
  ws=[w for w in ''.join(abc[x] for x in body).split(' ')[1:-1] if w]
  ts=list(zip(ws,ws[1:],ws[2:]));tri+=len(ts);repeat+=len(ts)-len(set(ts))
  for u,v in zip(ws,ws[1:]):
   pairs+=1;ascending+=u<=v;p=(m['counts'].get(v,0)+.1)/(m['total']+.1*(m['V']+1));c=m['counts'].get(u,0);b=m['pairs'].get((u,v),0)
   for a in ALPHAS:llr[a]+=math.log((b+a*p)/(c+a)/p)
 f.update(pair_count=pairs,repeat_trigram_fraction=repeat/max(1,tri),ascending_pair_fraction=ascending/max(1,pairs),llr={str(a):v/max(1,pairs) for a,v in llr.items()})
 return f

def accepts_v3(f,rule,A):
 b=BASE[str(A)]
 return f['score']>=b['ngram_floor'] and f['unigram_cost']+2*f['oov_chars']<=b['word_ceiling'] and f['llr'][str(rule['alpha'])]>=rule['llr_floor'] and f['repeat_trigram_fraction']<=rule['repeat_ceiling'] and f['ascending_pair_fraction']<=rule['ascending_ceiling']

def accepted(pt):return bool(accepts_v3(features_v3(pt,27),RULE,27))
