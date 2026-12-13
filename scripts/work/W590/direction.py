"""Diagnostic interpreting W590 as forward reading instructions."""
from trial import *
from bounds import TRIPLES, BANKS, verified


def forward(w,pair,a):
    return bytes((w[i]+k)%83 for i,k in plan(len(w),pair,a))


def score(wires,pair,printing=None):
    vals = []
    for j,a in enumerate(ARMS):
        texts = []
        for w in wires:
            raw = forward(w,pair,a)
            assert raw==replay(w,pair,a)
            assert inverse(raw,pair,a)==bytes(w)
            texts.append(''.join(map(A.__getitem__,raw)))
        vals.append(max((len(m) for t in texts for m in RUN.findall(t)),default=0))
        if printing=='all' or printing==j:
            print(pair,j)
            print('\n'.join(texts))
    return vals


def verify():
    books=audit_books()
    count=0
    for a in ARMS:
        for p in [bytes(range(83))]+[b[1][:n] for b in books.values() for n in SIZES]:
            w=inverse(p,PAIR,a)
            assert replay(w,PAIR,a)==p
            for t,(i,k) in enumerate(plan(len(w),PAIR,a)):
                z = bytearray(w)
                z[i]=(z[i]+1)%83
                v = bytearray(p)
                v[t]=(v[t]+1)%83
                assert replay(z,PAIR,a)==v
                count+=1
    return count


def main():
    start=time.perf_counter()
    result=dict(corruptions=verify())
    wires=load()[2]
    obs=score(wires,PAIR,'all')
    result['obs']=obs
    for tag in ['N1','axes']:
        def draw(i):
            return (shuffle(wires,tag,i),PAIR) if tag=='N1' else (wires,axes(tag,i))
        tab = [score(*draw(i)) for i in range(199)]
        top=min(range(199),key=lambda i:(-max(tab[i]),str(i)))
        j=tab[top].index(max(tab[top]))
        print(tag,top)
        score(*draw(top),printing=j)
        result[tag]=dict(top=top,arm=j,numerator=1+sum(max(t)>=max(obs) for t in tab),
                         maxima=list(map(max,tab)))
    for name in ['H','L']:
        b=BANKS[name]
        rows=[]
        for a in ARMS:
            # verified subtracts shifts. Negate the gathered wire and bank.
            raw=[[(-w[i])%83 for i,k in plan(len(w),PAIR,a)] for w in wires]
            neg={(-x)%83 for x in b}
            c=verified(raw,neg)
            assert c[0]==sum(x not in b for w in wires for x in replay(w,PAIR,a))
            t=[verified([raw[i] for i in ids],neg) for ids in TRIPLES]
            rows.append([c[0],c[2],min(u[0] for u in t),min(u[2] for u in t)])
        result[name]=rows
    result['seconds']=time.perf_counter()-start
    print({k:v if k not in ('N1','axes') else v['numerator'] for k,v in result.items()})
    (OUT/'direction.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
