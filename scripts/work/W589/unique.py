"""One sign per literal unit, no homophones. W589 specificity control."""
from collections import Counter
import json,time,sys
from statistics import mean
from test_flanks import inputs, rng, draw, matrices, score, perm, OUT, K, legal, joins
from replay import groupings
from verse import book,twin_of
from dose import calls,mapped
from repeated import scores,holm

def tokenize(lang):
    poems,seats=book(lang)
    units=set(seats)
    rows=list(map(list,poems))
    merges=[]
    while len(units)<83:
        freq=Counter(pair for m in rows[:16] for pair in zip(m,m[1:]))
        a,b=min((p for p in freq if ''.join(p) not in units),key=lambda p:(-freq[p],p))
        merges.append([a,b,freq[a,b]])
        units.add(a+b)
        for k,m in enumerate(rows):
            j=0
            new=[]
            while j<len(m):
                if m[j]==a and j+1<len(m) and m[j+1]==b:
                    new.append(a+b)
                    j+=2
                else:
                    new.append(m[j])
                    j+=1
            rows[k]=new
    assert [''.join(m) for m in rows]==poems
    assert len(units)==83
    return rows[16:],sorted(units),merges

def starts(rows,lengths):
    idx={}
    for k,m in enumerate(rows):
        run=0
        for n in set(lengths): idx[k,n]=[]
        for i in reversed(range(len(m))):
            run=1 if i+1==len(m) or m[i]==m[i+1] else run+1
            for n in lengths:
                if n<=run: idx[k,n].append(i)
    for k,n in idx:
        # Even removing the most frequent initial token must leave some starts.
        a=idx[k,n]
        assert len({rows[k][i] for i in a})>=2,(k,n,len(a))
    return idx

def generate(arm,i,rows,units,idx,lengths):
    r=rng(arm+'-key',i)
    vocab=r.sample(units,83)
    key={s:j for j,s in enumerate(vocab)}
    assert len(key)==83
    r=rng(arm+'-window',i)
    chosen=r.sample(range(len(rows)),9)
    y=[]
    for k,n in zip(chosen,lengths):
        m=rows[k]
        j=r.choice([t for t in idx[k,n] if m[t]!=vocab[66]])
        src=m[j:j+n]
        packet=[66]+[key[s] for s in src]
        assert legal(packet) and [vocab[a] for a in packet[1:]]==src
        y.append(packet)
    return y

def combined(gram,h=K):
    return [sum(mapped(*gram,h)),*scores(*gram,h)]

def check(y,e,result,h=K):
    inv=[0]*83
    for a,b in enumerate(h): inv[b]=a
    U,V=[Counter((a,b) for _,a,b,_ in motifs)
         for motifs in joins(twin_of(y,inv),e)]
    z=U+V
    assert result==[sum(z.values()),sum(v*(v-1)//2 for v in z.values()),sum(U[k]*V[k] for k in z)]

def trial(y,f,e,arm,i):
    g=matrices(y,e)
    obs=combined(g)
    check(y,e,obs)
    groups=groupings(y,f)[0]
    refs=[[],[],[]]
    for j in range(199):
        z=draw(y,f,rng(arm+'-N',i*199+j))
        a=combined(matrices(z,e))
        if not j: check(z,e,a)
        refs[0].append(a)
        for k,tag in enumerate(['P','Q']):
            h=perm(groups[k],rng(arm+'-'+tag,i*199+j))
            b=combined(g,h)
            if not j: check(y,e,b,h)
            refs[k+1].append(b)
    counts=[[1+sum(a[j]>=v for a in ref) for ref in refs] for j,v in enumerate(obs)]
    return dict(obs=obs,counts=counts,NP=[calls(counts[0])[0],*holm(counts[1:],1)],
                NQ=[calls(counts[0])[1],*holm(counts[1:],2)],
                types=len(set(sum([m[1:] for m in y],[]))),
                means=[[mean(a[j] for a in ref) for ref in refs] for j in range(3)])

def main(lang):
    start=time.monotonic()
    x,f,e,_=inputs()
    lengths=[len(m)-1 for m in x]
    rows,units,merges=tokenize(lang)
    idx=starts(rows,lengths)
    arm='unique-'+lang
    out=[]
    for i in range(128):
        y=generate(arm,i,rows,units,idx,lengths)
        out.append(trial(y,f,e,arm,i))
        if (i+1)%32==0: print(lang,i+1,time.monotonic()-start,flush=True)
    data=dict(seconds=time.monotonic()-start,units=units,merges=merges,rows=out,
              min_starts=min(map(len,idx.values())),test_types=len(set(sum(rows,[]))))
    for field in ['obs','NP','NQ']:
        print(lang,field,list(map(sum,zip(*(r[field] for r in out)))),flush=True)
    (OUT/('unique_'+lang+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]: main(lang)
