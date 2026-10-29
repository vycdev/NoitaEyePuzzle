"""Unedited heldout windows in the fixed nine-body opening geometry."""
import collections,itertools
from common223 import *
from language223 import mapped
from model223 import old

class Source:
    def __init__(self,books,maps):self.books=books;self.maps=maps;self.cache={}
    def stream(self,a,lang):
        key=(a,lang)
        if key not in self.cache:
            b=next(b for b in self.books if b['language']==lang and b['heldout']);x=mapped(b,self.maps,a)
            by={k:collections.defaultdict(list) for k in range(1,6)}
            # Maximum length36 at2x; omit final36 starts identically at all scales.
            for s in range(len(x)-36):
                for k in range(1,6):by[k][bytes(x[s:s+k])].append(s)
            self.cache[key]=(b,x,by)
        return self.cache[key]
    def natural(self,a,tag,scale=1):
        lang='en' if tag%2==0 else 'fi';b,x,by=self.stream(a,lang);p=old.params(11,a)
        p['lengths']=[round(L*scale) for L in p['lengths']]
        assert min(p['lengths'])>=6
        r=rng(tag,'natural');mat=[[0]*9 for _ in range(9)]
        for (i,j),v in zip(itertools.combinations(range(9),2),p['prefix']):mat[i][j]=mat[j][i]=v
        for attempt in range(10000):
            starts=[];rows=[]
            for i,L in enumerate(p['lengths']):
                if not i:choices=range(len(x)-36)
                else:
                    k=max(mat[i][:i]);ref=next(j for j in range(i) if mat[i][j]==k)
                    choices=by[k].get(bytes(rows[ref][:k]),[])
                    choices=[s for s in choices if all(x[s+mat[i][j]]!=rows[j][mat[i][j]] for j in range(i))]
                if not choices:break
                s=r.choice(choices);starts.append(s);rows.append(x[s:s+L].tolist())
            if len(rows)==9:
                assert old.tree(rows)==p['prefix']
                return p,rows,dict(language=lang,book=b['book'],starts=starts,attempts=attempt+1,scale=scale)
        raise RuntimeError('predeclared10000 natural-tree restarts exhausted')

def makekey(p,tag):return old.make_key({**p,'f':max(p['f'],p['a'])},rng(tag,'key'))
def nulltext(pt,p,tag):
    r=rng(tag,'null');opens=[0]*9
    for (i,j),v in zip(itertools.combinations(range(9),2),p['prefix']):opens[i]=max(opens[i],v);opens[j]=max(opens[j],v)
    out=[]
    for row,k in zip(pt,opens):
        tail=row[k+1:].copy();r.shuffle(tail);out.append(row[:k+1]+tail)
    assert old.tree(out)==p['prefix'] and all(collections.Counter(x)==collections.Counter(y) for x,y in zip(out,pt))
    return out
