"""Finite exhaustive and known-positive checks. No target data."""
from common import *
from random import Random
import re
import unicodedata


def order():
    t = P-1
    factors = []
    i = 2
    while i*i<=t:
        while t%i==0:
            t //= i
            factors.append(i)
        i += 1
    if t>1:
        factors.append(t)
    assert all(P%i for i in range(2,46341))
    v = {d:pow(G,(P-1)//d,P) for d in set(factors)}
    assert 1 not in v.values() and pow(G,P-1,P)==1 and pow(G,-1,P)==1407677000
    return dict(factors=factors,proper=v)


def boundary():
    pairs = set()
    for m in range(2,83):
        for mode in (0,1):
            for i in range(1,m):
                cut = ((2*i-mode)*P)//(2*(m-mode))
                assert ordinal(cut,m,mode)==i-1 and ordinal(cut+1,m,mode)==i
                pairs.update((x,x+1) for x in range(cut-1,cut+2))
                # Count the crossed thresholds explicitly.
                for s in range(cut-1,cut+3):
                    assert ordinal(s,m,mode)==sum(2*s*(m-mode) >= (2*j-mode)*P for j in range(1,m))
    pairs.update([(1,P-1),(1,1),(P-1,P-1)])
    # Pack many pairs, including seam cases, per probe. With a=1 all m
    # are considered. Individual C++ cuts are checked in boundary.cpp.
    cases = []
    for mode in (0,1):
        for x in range(0,len(pairs),82):
            rows = sorted(pairs)[x:x+82]
            rows += [(1,P-1)]*(82-len(rows))
            cases.append((rows,1,mode,P))
    for arg,result in zip(cases,probes(cases)):
        assert oracle(*arg)==result
    return dict(pairs=len(pairs),packets=len(cases),cuts=int(command('boundary',[],'')))


def ordered_books(n,a):
    # All n! orders with all a-1 separator placements, quotient pool labels.
    for perm in itertools.permutations(range(n)):
        for cuts in itertools.combinations(range(1,n),a-1):
            groups = tuple(perm[i:j] for i,j in zip((0,)+cuts,cuts+(n,)))
            if groups==tuple(sorted(groups)):
                yield groups


def assignments(n,a):
    return [tuple((rank,len(pool),j) for pool in book for j,rank in enumerate(pool))
            for book in ordered_books(n,a)]


def tiny(rng):
    stat = Counter()
    stage = Counter()
    for prime,g in [(5,2),(7,3),(11,2),(17,3),(31,3),(67,2),(257,3)]:
        assert len(set(tape(1,prime-1,prime,g)))==prime-1
        n = 5
        widths = (1,2,4)
        traces = {'empty':[[] for _ in range(n)],'same':[[0]]*n,
                  'seam':[[i,prime-1+i,prime+i,2*prime+i] for i in range(n)]}
        for i in range(12):
            traces[str(i)]=clocks([[rng.randrange(n) for _ in range(i+1)] for k in range(i%4+1)],n)
        z = scan(traces,'forward',prime,g,prime-2,widths=widths)
        rev = scan(traces,'reverse',prime,g,1,widths=widths)
        assert z['traces']==rev['traces']
        tables={a:assignments(n,a) for a in widths}
        for k,ts in traces.items():
            direct = [0]*(n+1)
            rejects = {m+str(a):[0]*5 for m in 'FR' for a in widths}
            for start in range(1,prime):
                rows=draw_rows(ts,start,prime,g)
                for mode in (0,1):
                    for a in widths:
                        q,forced,members,bound,j=oracle(rows,a,mode,prime)
                        stage[j]+=1
                        if mode==0 and a==1:
                            direct[q]+=1
                        rejects['FR'[mode]+str(a)][j]+=1
                        bins=[{m:{ordinal(x,m,mode,prime) for x in row} for m in range(1,n+1)}
                              for row in rows]
                        ok=sum(all(bins[r][m]<={i} for r,m,i in book) for book in tables[a])
                        assert not (ok and j!=4)
                        stat['books']+=len(tables[a])
                        stat['cases']+=1
                        stat['feasible']+=bool(ok)
                        stat['inconclusive_infeasible']+=not ok and j==4
            assert z['traces'][k]['histogram']==direct and z['traces'][k]['stages']==rejects
        stat['cycles']+=1
    stat['stages']=[stage[i] for i in range(5)]
    return dict(stat)


def books():
    for path,alphabet in [(w.KAL_EN,'ABCDEFGHIJKLMNOPQRSTUVWXYZ '),
                          (w.KAL_FI,'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ')]:
        text=unicodedata.normalize('NFC', Path(path).read_text()).upper()
        text=re.sub('[^'+alphabet[:-1]+']+', ' ',text).strip()
        yield alphabet,text


def plant(rng,alphabet,text,base,rule,mode,delay,adjacent=False):
    a=len(alphabet)
    # Force space singleton and A at least size 2.
    sizes=[2]+[1]*(a-1)
    for _ in range(82-sum(sizes)):
        sizes[rng.randrange(a-1)]+=1
    deck=list(range(82))
    rng.shuffle(deck)
    pools={char:[deck.pop() for _ in range(m)] for char,m in zip(alphabet,sizes)}
    start=w.start_of(*rule)
    first=S*pow(G,delay+1,P)%P
    stream=tape(first,max(LENS))
    packet=[]
    msgs=[]
    count=0
    for i,n in enumerate(LENS):
        length=n+1-start
        off=rng.randrange(len(text)-length+1)
        raw=text[off:off+length]
        if adjacent:
            raw=(' AA AA  AA '+raw)[:length]
        vals=[]
        for t,char in enumerate(raw):
            group=pools[char]
            count+=len(group)==1
            u=stream[t]/P
            vals.append(group[int((len(group)-mode)*u+0.5*mode)])
            assert vals[-1]==group[ordinal(stream[t],len(group),mode)]
        head=[base[74+i],66,5][:start]
        enc,arg=(w.enc_sd,start) if rule[0]=='SD' else (w.enc_machine,rule[1])
        msgs.append(enc(base,vals,arg,head))
        packet.append(vals)
    replay(base,rule,packet,msgs)
    assert count>0
    return packet,count,max(sizes)


def plants(rng):
    stat=Counter()
    decks=w.decks()
    cases=[]
    for alphabet,text in books():
        for base,rule in RULES:
            for mode in (0,1):
                delay=rng.randrange(P-1)
                packet,once,largest=plant(rng,alphabet,text,decks[base],rule,mode,delay)
                stat['singleton_visits']+=once
                stat['max_pool']=max(largest,stat['max_pool'])
                stat['events']+=sum(map(len,packet))
                stat['prose']+=1
                ts=clocks(packet)
                first=S*pow(G,delay+1,P)%P
                cases.append((draw_rows(ts,first),len(alphabet),mode,P))
                for d,sign in [('forward',1),('reverse',-1)]:
                    k=rng.choice([0,1,63,64,127,255,256,511,512,65535,65536,65540])
                    anchor=first*pow(G,-sign*k,P)%P
                    # Exactly one nonzero lane at the correct offset by
                    # additionally checking that single phase below.
                    for s,width in [(anchor,k+1),(first,1)]:
                        result=scan({'plant':ts},d,first=s,limit=width)
                        u=result['traces']['plant']['stages']['FR'[mode]+str(len(alphabet))]
                        assert u[4]>=1
                        stat['packed_positives']+=1
    for arg,result in zip(cases,probes(cases)):
        assert result==oracle(*arg) and result[-1]==4
    return dict(stat)


def main():
    before=time.monotonic()
    rng=Random(732)
    result=dict(order=order(),boundary=boundary(),tiny=tiny(rng),plants=plants(rng))
    result['seconds']=time.monotonic()-before
    save('controls.json',result)
    print(result)


if __name__=='__main__':
    main()
