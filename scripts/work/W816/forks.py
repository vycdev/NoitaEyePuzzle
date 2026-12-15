"""Batch 47 return lengths. English is a practice comparison only."""
from statistics import median
from itertools import product
from pairs import *

def output(c,H,e,js):
    w=[]
    a=c.B[0] if c.frame==1 else 5
    b=None
    for t,j in enumerate(js):
        row=c.A if t==0 else (H[a]+e*H[b]+c.tape[t])%c.A
        deck=list(c.B)
        deck.remove(a)
        b,a=a,deck[c.Q[row][c.C[j]]]
        w.append(a)
    # Parallel rank indexing. The wire prefix at a c3 reset ends with 5.
    prev=[c.B[0] if c.frame==1 else 5]+w
    for t,j in enumerate(js):
        k=c.A if not t else (H[prev[t]]+e*H[prev[t-1]]+c.tape[t])%c.A
        y=c.Q[k][c.C[j]]
        assert c.B[y+int(c.B.index(prev[t])<=y)]==w[t]
    return w[20:]

def run():
    t=process_time()
    M.prepare()
    report={}
    for lang in ('EN27','FI30'):
        source=B.book(lang)
        cells=[L.Cell(i-(4 if lang=='EN27' else 0)) for i in IDS]
        menu=[(c,e,*M.key(c,word)) for c,word,e in product(cells,L.KEYS,(1,-1))]
        for k in range(1,5):
            r=rng('fork',lang,k)
            hist=Counter()
            singles=0
            for i in range(2000):
                c,e,alpha,H=menu[i%len(menu)]
                start=r.randrange(len(source)-63)
                js=[alpha.index(x) for x in source[start:start+64]]
                alt=js[:]
                for j in range(20,20+k):alt[j]=(alt[j]+r.randrange(1,c.A))%c.A
                a,b=(output(c,H,e,v) for v in (js,alt))
                assert a[0]!=b[0]
                x=next((j for j in range(1,41) if a[j:j+4]==b[j:j+4]),40)
                matches=[j for j in range(max(1,k-1),len(a)) if a[j-1:j+1]==b[j-1:j+1]]
                if matches:
                    j=matches[0]
                    assert a[j-1:]==b[j-1:]
                singles+=any(a[j]==b[j] and a[j+1]!=b[j+1] for j in range(k-1,len(a)-1))
                assert x==min(40,1+max(j for j in range(len(a)) if a[j]!=b[j]))
                hist[x]+=1
            report[lang+str(k)]=dict(median=median(hist.elements()),fast=sum(hist[x] for x in range(1,5)),
                                     censor=hist[40],single_breaks=singles,hist=hist)
            print(lang,k,median(hist.elements()),report[lang+str(k)]['fast'],hist[40],singles)
    save('forks',dict(results=report,cpu=process_time()-t))
if __name__=='__main__':run()
