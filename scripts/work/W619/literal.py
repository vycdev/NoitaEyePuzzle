"""Specificity on one-to-one token names."""
from transfer import L,K,OUT,rng,choose,assess
import json,time,sys,unique

def dictionary(lang):
    rows,vocab,merges=unique.tokenize(lang)
    idx=unique.starts(rows,[n-1 for n in L])
    assert len(set(vocab))==83
    return rows,vocab,idx

def encode(book,key,tag,i):
    rows,_,idx=book
    wire=[]
    r=rng(tag,i)
    inv={v:k for k,v in key.items()}
    for n,k in zip(L,r.sample(range(34),9)):
        row=rows[k]
        j=r.choice([v for v in idx[k,n-1] if row[v]!=key[66]])
        src=row[j:j+n-1]
        m=[66]+[inv[s] for s in src]
        assert [key[a] for a in m[1:]]==src
        assert len(m)==n and all(a!=b for a,b in zip(m,m[1:]))
        wire.append(m)
    return wire

def run(lang):
    t=time.monotonic()
    book=dictionary(lang)
    tag='literal-'+lang
    out=[]
    for i in range(64):
        key=dict(enumerate(rng(tag+'-key',i).sample(book[1],83)))
        a,b=[encode(book,key,tag+'-'+z,i) for z in 'AB']
        h=rng(tag+'-perm',i).sample([v for v in K if v!=66],82)
        h.insert(66,66)
        other={h[v]:key[v] for v in K}
        c=[[h[v] for v in m] for m in b]
        idx,first=choose(a,key,tag+'-A',i)
        x=assess(b,key,idx,tag+'-B',i)
        y=assess(c,other,idx,tag+'-C',i)
        assert not first[0] and not x[3] and not y[3]
        out.append(dict(i=i,first=first,shared=x,changed=y))
    data=dict(seconds=time.monotonic()-t,rows=out,vocabulary=book[1])
    (OUT/('literal_'+lang+'.json')).write_text(json.dumps(data)+'\n')
    print(lang,data['seconds'],[sum(r[k][0]<10 for r in out) for k in ('shared','changed')],flush=True)

if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
