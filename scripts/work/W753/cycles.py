"""Follow-up 9. Every cyclic phase independently chosen per panel.
A normalizes space; B keeps the original digit and space coordinates.
"""
from collections import Counter
import itertools as it
import random
import time

from decision import Cap, LIMIT
import frames as F
import floor as D


def by_word(row,digits,phase,space,n,a,k):
    used=0
    start=0
    while start<len(row):
        b=(digits[phase]+space)%n
        end=row.find(bytes([b]),start)
        if end<0:
            end=len(row)
        if not 1<=end-start<=k:
            return None
        for z in row[start:end]:
            used|=1<<((z-b)%n)
        if used.bit_count()>=a:
            return None
        phase=(phase+1)%len(digits)
        start=end+1
    return used


def by_character(row,digits,phase,space,n,a,k):
    used=set()
    letters=0
    for z in row:
        v=(z-digits[phase%len(digits)])%n
        if v==space:
            if not letters:
                return None
            letters=0
            phase+=1
        else:
            used.add(v)
            letters+=1
            if len(used)>=a or letters>k:
                return None
    return frozenset(used)


def test(rows,digits,n,a,k,route):
    totalphases=complete=nodes=common=0
    f=by_character if route else by_word
    def cover(lists,acc):
        nonlocal nodes
        if not lists:
            return True
        if nodes>=LIMIT:
            raise Cap
        nodes+=1
        for candidate in lists[0]:
            new=acc|candidate
            if (len(new) if route else new.bit_count())<a and cover(lists[1:],new):
                return True
        return False

    for space in (reversed(range(n)) if route else range(n)):
        groups=[]
        for row in rows:
            options=[]
            for phase in range(len(digits)):
                x=f(row,digits,phase,space,n,a,k)
                totalphases+=1
                if x is not None:
                    options.append(x)
                    complete+=1
            groups.append(options)
        if not all(groups):
            continue
        if route:
            groups.reverse()
        else:
            groups.sort(key=len)
        common+=int(cover(groups,frozenset() if route else 0))
    return common,complete,totalphases,nodes


def check(rows,digits,n,a,k):
    x=test(rows,digits,n,a,k,0)
    y=test(rows,digits,n,a,k,1)
    assert x[:3]==y[:3]
    return [*x,y[3]]


def tiny():
    n=3
    for key in [(0,),(0,1),(2,0,1)]:
        expected=Counter()
        for space in range(n):
            seen=set()
            for letter in range(n):
                if letter==space:
                    continue
                def enc(h):
                    options=set()
                    for text in it.product([space,letter],repeat=h):
                        if text[0]==space or (h>2 and space not in text):
                            continue
                        if any(a==b==space for a,b in zip(text,text[1:])):
                            continue
                        for r in range(len(key)):
                            options.add(bytes((v+key[(r+text[:j].count(space))%len(key)])%n
                                              for j,v in enumerate(text)))
                    return options
                seen.update(it.product(enc(3),enc(2)))
            expected.update(seen)
        for packet in it.product(map(bytes,it.product(range(n),repeat=3)),
                                 map(bytes,it.product(range(n),repeat=2))):
            yield packet,key,3,2,2,expected[packet]


def plants():
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for key in F.K.KEYWORDS:
            x=dict(zip(a,rng.sample(range(82),len(a))))
            rows=[]
            for j in range(9):
                start=source.index(" ",rng.randrange(len(source)-150))+1
                text=source[start:start+rng.randint(80,125)]
                if j==0:
                    text=text[:text.rindex(" ")+1]
                if j==1:
                    text=text.rstrip()
                assert max(map(len,text.split()))<=32
                phase=j%len(key)
                rows.append(bytes((x[ch]+ord(key[(phase+text[:u].count(" "))%len(key)]))%82
                                  for u,ch in enumerate(text)))
            yield rows,tuple(ord(ch)%82 for ch in key),len(a)


if __name__=="__main__":
    start=time.process_time()
    count=0
    for packet,digits,n,a,k,expected in tiny():
        assert check(packet,digits,n,a,k)[0]==expected
        count+=1
    for rows,digits,a in plants():
        assert check(rows,digits,82,a,32)[0]>0
    controls=time.process_time()-start
    print(count,controls,flush=True)
    words=[tuple(ord(ch)%82 for ch in key) for key in F.K.KEYWORDS]
    # Two scalar shift words agree here if their reduced periods are
    # rotations of one another up to addition of a common constant.
    def canon(w):
        p=next(j for j in range(1,len(w)+1) if w[j:]+w[:j]==w)
        return min(tuple((w[(i+j)%p]-w[i])%82 for j in range(p)) for i in range(p))
    out={}
    for name,rows in D.packets().items():
        out[name]={a:[check(rows,w,82,a,32) for w in words] for a in (37,30,27)}
        F.guard(start)
    totals=[sum(r[i] for t in out.values() for g in t.values() for r in g) for i in range(5)]
    print(totals, time.process_time()-start)
    F.save("cycles.json",dict(tiny=count,plants=16,keys=F.K.KEYWORDS,distinct=len(set(map(canon,words))),
            controls_cpu=controls,results=out,totals=totals,python_cpu=time.process_time()-start))
