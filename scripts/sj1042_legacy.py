"""Literal v3 equations and thresholds; models copied or rebuilt locally."""
from sj1042_common import *
import numpy as np, pickle, urllib.request
BASE={27:(-2007.5453470565105,2076.646370214399,-2.5039815487179156,.07380952380952381,.6561797752808989),
      30:(-1987.1203090223626,1860.125972130717,-2.5761521789367476,.13333333333333333,.6909090909090909)}
def locate(rel,clones=(3,1,2)):
    for i in clones:
        root=ROOT.with_name('NoitaEyePuzzle'+('' if i==1 else '-lane'+str(i)))
        p=root/rel
        if p.is_file():return p
    return None
def build():
    import shutil
    from sj1042_books import strip_pg
    receipt=[]
    for A,bids in [(27,[11,84]),(30,[13662,13691])]:
        texts=[]
        for b in bids:
            rel=(f'results/language_naming_1013_20261104/generated/books/text{b}.txt' if A==27 else f'results/finnish_gate_a30_20261102/generated/books/text{b}.txt')
            old=locate(rel);q=G/'books'/f'legacy_A{A}_{b}.txt'
            if old:shutil.copyfile(old,q);receipt.append(pin(old))
            else:
                p=G/'books'/f'legacy_pg{b}.txt'
                if not p.exists():p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt',timeout=45).read())
                q.write_text(normalise(strip_pg(p.read_bytes()),A))
            texts.append(q.read_text());receipt.append(pin(q))
        counts=collections.Counter(w for s in texts for w in s.split())
        pairs=collections.Counter((u,v) for s in texts for u,v in zip(s.split(),s.split()[1:]))
        old=locate('results/language_naming_1013_20261104/generated/lm27.npy') if A==27 else locate('results/finnish_gate_a30_20261102/generated/books/lm30.npy')
        q=G/'models'/f'legacy{A}.npy'
        if old:shutil.copyfile(old,q);receipt.append(pin(old))
        else:
            prev=None
            for n in range(1,5):
                count=np.zeros(A**n,dtype=np.float64)
                for s in texts:
                    a=np.fromiter((ABC[A].index(c) for c in s),dtype=np.int64);code=np.zeros(len(a)-n+1,dtype=np.int64)
                    for j in range(n):code=code*A+a[j:j+len(code)]
                    count+=np.bincount(code,minlength=A**n)
                if n==1:prev=(count+.1)/(count.sum()+A*.1)
                else:
                    mat=count.reshape(-1,A);prev=((mat+10*np.tile(prev.reshape(-1,A),(A,1)))/(mat.sum(axis=1)[:,None]+10)).ravel()
            np.save(q,np.log(prev))
        with (G/'models'/f'legacy{A}.pkl').open('wb') as f:pickle.dump((counts,pairs),f)
        receipt.append(pin(q))
    write(R/'LEGACY_MODELS1042.json',dict(files=receipt,equations=pin(ROOT/'scripts/hy1019_v3.py'),
      thresholds=BASE,length_policy='Literal original unscaled packet thresholds, applied to a single body. Short-length results are anatomy only; original rule was calibrated on nine bodies totaling1027 characters.'))
class Legacy:
    def __init__(self,A):
        self.A=A;self.lp=np.load(G/'models'/f'legacy{A}.npy')
        with (G/'models'/f'legacy{A}.pkl').open('rb') as f:self.count,self.pair=pickle.load(f)
        self.N=sum(self.count.values());self.V=len(self.count)
    def score(self,texts):
        if isinstance(texts,str):texts=[texts]
        A=self.A;score=cost=oov=llr=0.;npair=asc=nt=repeat=0
        for s in texts:
            a=np.fromiter((ABC[A].index(c) for c in s),dtype=np.int64)
            if len(a)>=4:
                ix=((a[:-3]*A+a[1:-2])*A+a[2:-1])*A+a[3:];score+=float(self.lp[ix].sum())
            ws=[w for w in s.split(' ')[1:-1] if w]
            ts=list(zip(ws,ws[1:],ws[2:]));nt+=len(ts);repeat+=len(ts)-len(set(ts))
            for w in ws:
                c=self.count[w];cost+=math.log((self.N+.1*(self.V+1))/(c+.1));oov+=len(w) if not c else 0
            for u,v in zip(ws,ws[1:]):
                npair+=1;asc+=u<=v;p=(self.count[v]+.1)/(self.N+.1*(self.V+1))
                llr+=math.log((self.pair[u,v]+p)/(self.count[u]+1)/p)
        values=dict(character=score,word_cost=cost+2*oov,llr=llr/max(1,npair),repeat=repeat/max(1,nt),ascending=asc/max(1,npair))
        floor,ceiling,order,rep,ascending=BASE[A]
        fails=[k for k,b in [('character',score<floor),('word_cost',values['word_cost']>ceiling),('llr',values['llr']<order),('repeat',values['repeat']>rep),('ascending',values['ascending']>ascending)] if b]
        return dict(**values,accepted=not fails,failures=fails)
