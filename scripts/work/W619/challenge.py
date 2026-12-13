"""Fresh disjoint-runo 8+8 transfer, with adversarial and clean controls."""
import sys,time,json
from collections import Counter
from scale import make,aggregate,panelsets,sumlist
from transfer import OUT,D,K,L,F,PAIRS,verse,rng,aliases,draw,select
import literal

def held(data,idx):
    values,v=aggregate(data,idx)
    # Independent reconstruction by summing across packets first.
    cols=[sum(sum(row[q] for row in group) for q in idx) for group in zip(*(t for r,t in data))]
    assert v==cols
    assert values[8][0]==sum(x>=cols[0] for x in cols[1:])
    return values[8]

def picks(data):
    return select(sumlist(data))

def case(lang,book,i,mode):
    tag='challenge-'+lang+'-'+mode
    data={name:[] for name in 'AUBCV'}
    for u,a,b,(g,key),(h,other) in panelsets(lang,book,i,'challenge'):
        for name,src,group,k in [('A',a,g,key),('B',b,g,key),('C',b,h,other)]:
            y=verse.encode(src,group,k,rng(tag+'-'+name,u),mode=='cycle')
            data[name].append(make(y,tag+'-'+name,u,name!='A'))
            if name in 'AB':
                twin='U' if name=='A' else 'V'
                z=draw(y,F,rng(tag+'-twin'+name,u))
                data[twin].append(make(z,tag+'-'+twin,u,name=='B'))
    flags=aliases(key)
    score=sumlist(data['A'])
    order=sorted(range(D),key=lambda q:(-score[q],PAIRS[q]))
    idx=order[:34]
    assert idx==picks(data['A'])
    foil=[q for q in order if not flags[q]][:34]
    assert all(key[PAIRS[q][0]]!=key[PAIRS[q][1]] for q in foil)
    repeat=set(idx)&set(picks([r for r,t in data['B']]))
    letters=[''.join(sorted(key[a] for a in PAIRS[q])) for q in sorted(repeat)]
    return dict(i=i,mode=mode,hits=sum(flags[q] for q in idx),letters=letters,
                shared=held(data['B'],idx),foil=held(data['B'],foil),
                changed=held(data['C'],idx),twin=held(data['V'],picks(data['U'])))

def one_to_one(lang,book,i):
    rows,vocab,starts=book
    tag='challenge-'+lang+'-literal'
    key=rng(tag+'-key',i).sample(vocab,83)
    inv={s:j for j,s in enumerate(key)}
    assert len(inv)==83
    order=rng(tag+'-split',i).sample(range(34),34)
    train,test=[],[]
    for name,group,dst in [('A',order[:17],train),('B',order[17:],test)]:
        for j in range(8):
            u=i*8+j
            r=rng(tag+'-'+name,u)
            wire=[]
            for n,k in zip(L,r.sample(group,9)):
                row=rows[k]
                pos=r.choice([v for v in starts[k,n-1] if row[v]!=key[66]])
                src=row[pos:pos+n-1]
                m=[66]+[inv[s] for s in src]
                assert [key[x] for x in m[1:]]==src and len(m)==n
                wire.append(m)
            dst.append(make(wire,tag+'-'+name,u,name=='B'))
    idx=picks(train)
    return dict(i=i,shared=held(test,idx),repeats=len(set(idx)&set(picks([r for r,t in test]))))

def run(lang):
    start=time.monotonic()
    book=verse.book(lang)
    units=literal.dictionary(lang)
    rows=[]
    unique=[]
    for i in range(64):
        for mode in ('cycle','iid'):
            rows.append(case(lang,book,i,mode))
        unique.append(one_to_one(lang,units,i))
        if (i+1)%4==0: print('challenge',lang,i+1,round(time.monotonic()-start,2),flush=True)
    (OUT/('challenge_'+lang+'.json')).write_text(json.dumps(
        dict(seconds=time.monotonic()-start,rows=rows,unique=unique),ensure_ascii=False)+'\n')

if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
