"""Fixed-discount interpolated Kneser-Ney, with language-balanced training."""
import collections, itertools, re, unicodedata
import numpy as np
from common223 import *

HELDOUT={'en':1342,'fi':36190}
def read_books():
    out=[]
    for row in load('BOOK_PINS.json')['books']:
        path=DATA/row['path'];assert digest(path)==row['sha256']
        s=path.read_text(encoding='utf-8-sig')
        st=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
        if st:s=s[st.end():]
        en=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
        if en:s=s[:en.start()]
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if row['language']=='fi' else '')
        s=''.join(c for c in unicodedata.normalize('NFC',s).upper() if c in alpha)
        out.append({**row,'text':s,'alphabet':alpha,'heldout':row['book']==HELDOUT[row['language']]})
    return out

def rank_maps(books):
    maps={};ranks={}
    for lang in ('en','fi'):
        bs=[b for b in books if b['language']==lang and not b['heldout']]
        # Equal book weight, training books only; ties use alphabetic Unicode order.
        freq=collections.defaultdict(float)
        for b in bs:
            for c,n in collections.Counter(b['text']).items():freq[c]+=n/len(b['text'])/len(bs)
        rank=sorted(bs[0]['alphabet'],key=lambda c:(-freq[c],c));ranks[lang]=rank
        maps[lang]={str(a):{c:i%a for i,c in enumerate(rank)} for a in (6,4)}
    return maps,ranks

def mapped(book,maps,a):return np.array([maps[book['language']][str(a)][c] for c in book['text']],dtype=np.int8)

class KN:
    def __init__(self,a,streams,discount=.75):
        self.a=a;self.d=discount;c2=np.zeros((a,a));c3=np.zeros((a,a,a))
        for x in streams:
            np.add.at(c2,(x[:-1],x[1:]),1)
            np.add.at(c3,(x[:-2],x[1:-1],x[2:]),1)
        support=c2>0;cont=support.sum(axis=0).astype(float)
        self.p1=cont/cont.sum()
        def interpolate(counts,backoff):
            den=counts.sum(axis=-1,keepdims=True);types=(counts>0).sum(axis=-1,keepdims=True)
            return np.where(den>0,np.maximum(counts-discount,0)/np.maximum(den,1)+discount*types/np.maximum(den,1)*backoff,backoff)
        self.p2=interpolate(c2,self.p1)
        continuation=(c3>0).sum(axis=0).astype(float)
        lower=interpolate(continuation,self.p1)
        self.p3=interpolate(c3,lower[None,:,:])
        for table in (self.p1,self.p2,self.p3):assert np.all(table>0) and np.allclose(table.sum(axis=-1),1,atol=1e-12)
        self.logs=[np.log(t) for t in (self.p1,self.p2,self.p3)]
        self.perms=np.array(list(itertools.permutations(range(a))),dtype=np.int8)
    def named(self,rows,order=3):
        p1,p2,p3=self.logs;out=0.
        for row in rows:
            x=np.asarray(row,dtype=int)
            if not len(x):continue
            out+=float(p1[x[0]])
            if len(x)>1:out+=float(p2[x[0],x[1]])
            if len(x)>2:
                out+=float((p3[x[:-2],x[1:-1],x[2:]] if order==3 else p2[x[1:-1],x[2:]]).sum())
        return out
    def anonymous(self,rows,order=3):
        """Uniform naming marginal: logmeanexp across all A! global bijections."""
        p1,p2,p3=self.logs;s=np.zeros(len(self.perms))
        for row in rows:
            x=self.perms[:,np.asarray(row,dtype=int)]
            if not x.shape[1]:continue
            s+=p1[x[:,0]]
            if x.shape[1]>1:s+=p2[x[:,0],x[:,1]]
            if x.shape[1]>2:s+=(p3[x[:,:-2],x[:,1:-1],x[:,2:]] if order==3 else p2[x[:,1:-1],x[:,2:]]).sum(axis=1)
        m=float(s.max());return m+math.log(float(np.exp(s-m).mean()))

def build(books,maps,a):
    streams=[];receipt=[]
    for lang in ('en','fi'):
        bs=[b for b in books if b['language']==lang and not b['heldout']]
        budget=500000;perbook=budget//len(bs)
        assert all(len(b['text'])>=perbook for b in bs)
        for b in bs:
            streams.append(mapped(b,maps,a)[:perbook]);receipt.append(dict(language=lang,book=b['book'],training_characters=perbook))
    return KN(a,streams),receipt

# Shared prefix transitions are scored once; the fork keeps its own body history.
def tree_terms(rows):
    terms=[]
    for i,row in enumerate(rows):
        shared=0
        for other in rows[:i]:
            lcp=next((t for t,(x,y) in enumerate(zip(row,other)) if x!=y),min(len(row),len(other)))
            shared=max(shared,lcp)
        terms.extend(tuple(row[max(0,t-2):t+1]) for t in range(shared,len(row)))
    return terms

def tree_named(lm,rows):
    return sum(float(lm.logs[len(term)-1][term]) for term in tree_terms(rows))

def tree_anonymous(lm,rows):
    terms=tree_terms(rows);s=np.zeros(len(lm.perms))
    for term in terms:
        x=lm.perms[:,term]
        s+=lm.logs[len(term)-1][tuple(x[:,j] for j in range(x.shape[1]))]
    m=float(s.max());return m+math.log(float(np.exp(s-m).mean()))
