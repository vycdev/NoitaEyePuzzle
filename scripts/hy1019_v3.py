import sys;sys.dont_write_bytecode=True
"""Unchanged904/917 A27 v3 equations and thresholds, rebuilt T-only."""
from hy1019_common import *
import collections
OFF=[sum(L[:i])for i in range(9)]
ABC=ALPH[27]
import numpy as np

_MODEL=None

def model():
    global _MODEL
    if _MODEL is None:
        texts=[(PG/'books'/f'text{bid}.txt').read_text() for bid in [11,84]]
        counts=collections.Counter(w for s in texts for w in s.split())
        pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]))
        path=PG/'lm27.npy'
        assert path.exists(), "Pinned read-only model asset missing"
        if path.exists():
            lp=np.load(path)
        else:
            seqs=[np.fromiter((ABC.index(c) for c in s),np.int64) for s in texts]
            grams=[]
            for n in range(1,5):
                total=np.zeros(27**n,np.int64)
                for seq in seqs:
                    ix=np.zeros(len(seq)-n+1,np.int64)
                    for j in range(n):ix=ix*27+seq[j:j+len(ix)]
                    total+=np.bincount(ix,minlength=27**n)
                grams.append(total.reshape((27,)*n))
            prob=(grams[0]+.1)/(grams[0].sum()+.1*27)
            for n in range(2,5):
                prob=(grams[n-1]+10*np.expand_dims(prob,0))/(grams[n-1].sum(axis=-1,keepdims=True)+10)
            lp=np.ascontiguousarray(np.log(prob).ravel())
            np.save(path,lp)
        rules={'base904': {'27': {'ngram_floor': -2007.5453470565105, 'word_ceiling': 2076.646370214399}}, 'word_order': {'27': {'alpha': 1, 'llr_floor': -2.5039815487179156, 'repeat_ceiling': 0.07380952380952381, 'ascending_ceiling': 0.6561797752808989}}}
        _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),
            lp=lp,base=rules['base904']['27'],rule=rules['word_order']['27'])
    return _MODEL

def features(pt):
    m=model();score=0.;cost=0.;oov=0;pairs=0;asc=0;trigrams=0;repeat=0;llr=0.
    for body in pt:
        a=np.asarray(body,np.int64)
        ix=((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]
        score+=float(m['lp'][ix].sum())
        words=[w for w in ''.join(ABC[v] for v in body).split(' ')[1:-1] if w]
        ts=list(zip(words,words[1:],words[2:]))
        trigrams+=len(ts);repeat+=len(ts)-len(set(ts))
        for w in words:
            count=m['counts'].get(w,0)
            cost+=math.log((m['total']+.1*(m['V']+1))/(count+.1))
            if not count:oov+=len(w)
        for u,v in zip(words,words[1:]):
            pairs+=1;asc+=u<=v
            p=(m['counts'].get(v,0)+.1)/(m['total']+.1*(m['V']+1))
            alpha=m['rule']['alpha']
            llr+=math.log((m['pairs'].get((u,v),0)+alpha*p)/(m['counts'].get(u,0)+alpha)/p)
    f=dict(score=score,unigram_cost=cost,oov_chars=oov,pair_count=pairs,
        llr=llr/max(1,pairs),repeat_trigram_fraction=repeat/max(1,trigrams),
        ascending_pair_fraction=asc/max(1,pairs))
    b=m['base'];r=m['rule']
    f['accepted_v3']=(f['score']>=b['ngram_floor'] and cost+2*oov<=b['word_ceiling'] and
        f['llr']>=r['llr_floor'] and f['repeat_trigram_fraction']<=r['repeat_ceiling'] and
        f['ascending_pair_fraction']<=r['ascending_ceiling'])
    return f

def independent_features(pt):
    """Literal scalar sums, independently recounted word/tag decisions."""
    m=model();gram_values=[];uc=[];unknown=0;ratios=[];ascending=[];reps=[];triples=[]
    for body in pt:
        for j in range(len(body)-3):
            ix=0
            for v in body[j:j+4]:ix=27*ix+v
            gram_values.append(float(m['lp'][ix]))
        ws=''.join(ABC[v] for v in body).split(' ')[1:-1]
        ws=[w for w in ws if w]
        local=[tuple(ws[j:j+3]) for j in range(len(ws)-2)]
        triples.extend(local);reps.append(len(local)-len(set(local)))
        for w in ws:
            c=m['counts'][w];uc.append(-math.log((c+.1)/(m['total']+.1*(m['V']+1))))
            unknown+=len(w) if c==0 else 0
        for j in range(len(ws)-1):
            u,v=ws[j:j+2];prob=(m['counts'][v]+.1)/(m['total']+.1*(m['V']+1))
            ratios.append(math.log((m['pairs'][u,v]+prob)/(m['counts'][u]+1)/prob))
            ascending.append(int(u<=v))
    f=dict(score=math.fsum(gram_values),unigram_cost=math.fsum(uc),oov_chars=unknown,
        pair_count=len(ratios),llr=math.fsum(ratios)/max(1,len(ratios)),
        repeat_trigram_fraction=sum(reps)/max(1,len(triples)),
        ascending_pair_fraction=sum(ascending)/max(1,len(ascending)))
    f['accepted_v3']=(f['score']>=-2007.5453470565105 and
        f['unigram_cost']+2*unknown<=2076.646370214399 and f['llr']>=-2.5039815487179156 and
        f['repeat_trigram_fraction']<=0.07380952380952381 and
        f['ascending_pair_fraction']<=0.6561797752808989)
    return f
