"""Literal independent frozen917 A27 final acceptance, no solver pruning."""
from joint_passages_v2_931_common import *
import collections
import numpy as np
from functools import lru_cache

@lru_cache(None)
def models():
    folder=ROOT/'results/small_key_longjob_20261102/generated/pins/books'
    files=[folder/'text11.txt',folder/'text84.txt',folder/'lm27.npy']
    assert all(p.exists() for p in files)
    ws=[p.read_text().split() for p in files[:2]]
    un=collections.Counter(w for words in ws for w in words)
    bi=collections.Counter(p for words in ws for p in zip(words,words[1:]))
    return un,bi,np.load(files[2]),sum(un.values()),len(un),files

def readability(pt):
    un,bi,lp,total,V,files=models();score=uni=llr=0.;oov=pairs=ascending=tri=repeat=0
    for body in pt:
        for t in range(3,len(body)):
            score+=float(lp[((body[t-3]*27+body[t-2])*27+body[t-1])*27+body[t]])
        words=[w for w in ''.join(ABC[x] for x in body).split(' ')[1:-1] if w]
        triples=list(zip(words,words[1:],words[2:]));tri+=len(triples);repeat+=len(triples)-len(set(triples))
        for w in words:
            uni-=math.log((un[w]+.1)/(total+.1*(V+1)))
            oov+=len(w) if w not in un else 0
        for u,v in zip(words,words[1:]):
            pairs+=1;ascending+=u<=v;prob=(un[v]+.1)/(total+.1*(V+1))
            llr+=math.log((bi[u,v]+prob)/(un[u]+1.)/prob)
    f=dict(score=score,unigram_plus2_oov=uni+2*oov,llr=llr/max(1,pairs),
           repeat=repeat/max(1,tri),ascending=ascending/max(1,pairs))
    accepted=(score>=-2007.5453470565105 and f['unigram_plus2_oov']<=2076.646370214399
      and f['llr']>=-2.5039815487179156 and f['repeat']<=.07380952380952381
      and f['ascending']<=.6561797752808989)
    return dict(accepted=accepted,features=f,rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69')

def source_pins():return [pin(p) for p in models()[-1]]
