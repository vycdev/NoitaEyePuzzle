"""T-only final-acceptance sequence features; no search pruning changes."""
from finnish_v4_929_legacy_source import *
ALPHAS=[1.,10.,100.]
BASE=read(D904/'CALIBRATION.json')['rules']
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
