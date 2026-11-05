"""Local A27v3 report-only card, copied from permitted m62 scalar equations."""
from m82_1061_common import *
import numpy as np
_MODEL=None
def model():
    global _MODEL
    if _MODEL is None:
        texts=[(G/f'books/A27_{bid}.txt').read_text() for bid in [11,84]]
        counts=collections.Counter(w for s in texts for w in s.split())
        pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]))
        seqs=[np.fromiter((ALPH.index(c) for c in s),np.int64) for s in texts];grams=[]
        for n in range(1,5):
            total=np.zeros(27**n,np.int64)
            for seq in seqs:
                ix=np.zeros(len(seq)-n+1,np.int64)
                for j in range(n):ix=ix*27+seq[j:j+len(ix)]
                total+=np.bincount(ix,minlength=27**n)
            grams.append(total.reshape((27,)*n))
        prob=(grams[0]+.1)/(grams[0].sum()+.1*27)
        for n in range(2,5):prob=(grams[n-1]+10*np.expand_dims(prob,0))/(grams[n-1].sum(axis=-1,keepdims=True)+10)
        lp=np.ascontiguousarray(np.log(prob).ravel());np.save(G/'readability27.npy',lp)
        _MODEL=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=lp)
    return _MODEL
def features(pt):
    m=model();grams=[];cost=[];unknown=0;ratios=[];ascending=[];repeats=0;triples=0
    for body in pt:
        for j in range(len(body)-3):
            ix=0
            for v in body[j:j+4]:ix=27*ix+v
            grams.append(float(m['lp'][ix]))
        ws=[w for w in ''.join(ALPH[v] for v in body).split(' ')[1:-1] if w]
        local=[tuple(ws[j:j+3]) for j in range(len(ws)-2)];triples+=len(local);repeats+=len(local)-len(set(local))
        for w in ws:
            c=m['counts'][w];cost.append(-math.log((c+.1)/(m['total']+.1*(m['V']+1))));unknown+=len(w) if c==0 else 0
        for u,v in zip(ws,ws[1:]):
            p=(m['counts'][v]+.1)/(m['total']+.1*(m['V']+1))
            ratios.append(math.log((m['pairs'][u,v]+p)/(m['counts'][u]+1)/p));ascending.append(u<=v)
    f=dict(score=math.fsum(grams),unigram_cost=math.fsum(cost),oov_chars=unknown,
           pair_count=len(ratios),llr=math.fsum(ratios)/max(1,len(ratios)),
           repeat_trigram_fraction=repeats/max(1,triples),ascending_pair_fraction=sum(ascending)/max(1,len(ascending)))
    f['accepted_v3']=(f['score']>=-2007.5453470565105 and f['unigram_cost']+2*unknown<=2076.646370214399
        and f['llr']>=-2.5039815487179156 and f['repeat_trigram_fraction']<=0.07380952380952381
        and f['ascending_pair_fraction']<=0.6561797752808989)
    return f
def prepare():
    from m82_1061_sources import fetch
    books=[fetch(bid) for bid in [11,84]];model()
    write(R/'READABILITY_CARD1061.json',dict(status='FROZEN_BEFORE_PILOT',
       equations=pin(Path(__file__)),permitted_prior=pin(ROOT/'scripts/m62_readability.py'),training_books=books,
       table=pin(G/'readability27.npy'),thresholds=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399,llr_floor=-2.5039815487179156,repeat_ceiling=0.07380952380952381,ascending_ceiling=0.6561797752808989),
       use='Report every legal candidate verdict. Selection and recovery use exact legality and lexicographic key only; null requirement is stronger:0legal emissions. No score prunes any key.',
       qualification='Same A27v3 equations/thresholds from permitted scalar source. Training bytes regenerated under1061 NFKD normalization,pinned here; no claim of byte identity to historical LM. No protected long-job path read.'))
if __name__=='__main__':prepare()
