"""Full legal packets, exhaustive one-cell corruption and return/replay checks."""
import time,json
from collections import Counter
import trial as T
import replay as R
import returns as U


def check_corruptions(x,p,setting,counts):
    word,end,r=setting
    b=int(end=='back')
    pos=bytes(''.join(dict.fromkeys(word+T.A)).index(c) for c in T.A)
    d=list(dict.fromkeys([T.A.index(c) for c in word]+list(range(83))))
    for j,c in enumerate(x):
        z=T.A.index(word[j%len(word)])
        assert pos[c]==(p[j]+z)%83 and d[(p[j]+z)%83]==c
        forbidden={c,x[j-1] if j else 66,*x[j+1:j+2]}
        for v in range(83):
            if v in forbidden:
                continue
            q=(pos[v]-z)%83
            assert q!=p[j] and d[(q+z)%83]==v
            counts['changed']+=1
        pos=pos.translate(R.tables[b,r*z,pos[c]])
        d.remove(c)
        d.insert(b*82,c)
        if r:
            d=d[z:]+d[:z]


def check_returns(x,p,s,counts):
    key,e,r=s
    k=tuple(map(T.A.index,key))
    b=int(e=='back')
    for i,j in U.pairs(x):
        assert p[j] in U.domain(x,i,j,k,b,r)
        counts['returns']+=1
    counts['payloads']+=1


def main():
    start=time.monotonic()
    R.build()
    raw,chart,xs=T.packet()
    verse=list(T.verse())
    early=json.loads((T.DEST/'replay.json').read_text())
    short=json.loads((T.DEST/'Short.json').read_text())
    assert len(short['cases'])==48
    report=[]
    for h,s in enumerate(T.menu(T.KEYS)):
        counts=Counter()
        word,e,r=s
        rng=T.seed('Rank',h)
        for i,v in enumerate(raw):
            while True:
                p=list(range(83))
                rng.shuffle(p)
                p.extend(rng.randrange(83) for _ in range(len(xs[i])-83))
                x=T.cipher(p,*s,encrypt=True)
                counts['attempts']+=1
                if T.legal(x):
                    break
            wire=v[:2]+[chart[c] for c in x]
            assert wire[:2]==[v[0],66] and len(wire)==len(v)
            y=[chart.index(c) for c in wire[2:]]
            assert T.inverse(y,*s)==T.cipher(y,*s)==p
            assert T.inverse(p,*s,encrypt=True)==x
            check_corruptions(x,p,s,counts)
            check_returns(x,p,s,counts)
            counts['rank_cells']+=len(p)
        for lang,text in enumerate(verse):
            idx,starts,_=early['positive'][lang*8+h]
            assert idx==h
            for a,x in zip(starts,xs):
                p=text[a:a+len(x)]
                y=T.cipher(p,*s,encrypt=True)
                assert T.legal(y)
                check_returns(y,p,s,counts)
            for place in range(3):
                case=h*6+lang*3+place
                rng=T.seed('Short',case)
                for i,(x,n) in enumerate(zip(xs,short['cases'][case]['tries'])):
                    for _ in range(n):
                        p=[rng.randrange(83) for _ in x]
                    if i in (0,3,8):
                        w=2*len(word)
                        j=(0,37,len(x)-w)[place]
                        a=100*place+(0,3,8).index(i)*w
                        p[j:j+w]=text[a:a+w]
                    y=T.inverse(p,*s,encrypt=True)
                    assert T.legal(y) and T.cipher(y,*s)==p
                    check_returns(y,p,s,counts)
        report.append(counts)
    print(sum(report,Counter()))
    result=dict(rows=report,seconds=time.monotonic()-start)
    (T.DEST/'legal.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':
    main()
