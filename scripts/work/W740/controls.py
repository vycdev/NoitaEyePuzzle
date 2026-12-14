"""Finite and full-size controls, using known inputs only."""
from itertools import permutations, product
from random import Random

from core import (Clock, inverse, bank_list, construct, build, save, book, A_SET,
                  CODES, KEYWORDS, alphabet, y_sd, check_deal, STOPS)
from screen import (decision, allowed, columns, verify, shifts, maps, literals, forward_prefix)


def tiny(panels=2):
    timer = Clock()
    sampler = valid = runs = accepted = copies = 0
    for h in range(4):
        for m in range(2,7):
            for word in product(range(4),repeat=m):
                sampler+=1
                arr = [v for v in range(4) if v!=h]
                rank = {v:word.index(v) if v in word else m for v in arr}
                arr.sort(key=rank.get)
                last = rank[arr[1]]
                k,ls,data = tiny_build(word,h)
                assert k==('late' if last==m else 'early' if last<m-1 else 'exact')
                if k=='exact':
                    assert ls==[m] and arr==data
                    valid+=1

    n = 3
    codes = [(0,1),(0,2)]
    masks = [allowed(c,n) for c in codes]
    wires = list(product(range(n),repeat=2*panels))
    for q in product(list(permutations(range(n))),repeat=n):
        b = inverse(q)
        for use_z in [False,True]:
            reference = {}
            for init in range(n):
                for ic,code in enumerate(codes):
                    reach = set()
                    same = set()
                    for k,l in product(range(n),repeat=2):
                        choices = []
                        for x,y in product(code,repeat=2):
                            z = (x+k)%n
                            p = q[init][z]
                            r = z if use_z else p
                            choices.append((p,q[r][(y+l)%n]))
                        for p1,p2 in product(choices,repeat=2):
                            for tail in (choices if panels==3 else [()]):
                                reach.add(p1+p2+tail)
                                if p1==p2:
                                    same.add(p1+p2+tail)
                    reference[init,ic] = (reach,same)
            for w in wires:
                ans,_ = decision(b,columns([w[i:i+2] for i in range(0,len(w),2)]),use_z,masks,[(0,1)])
                for init in range(n):
                    for ic in range(2):
                        reach,same = reference[init,ic]
                        ok = ans[ic][init]==2
                        copy = ans[-1][init]==2
                        assert ok==(w in reach) and (ok and copy)==(w in same)
                        runs+=1
                        accepted+=ok
                        copies+=ok and copy
            timer.check()
    return dict(words=sampler, exact=valid, programs=216*2*3*2,
                tests=runs,feasible=accepted,both_copy=copies,timing=timer.check())


def tiny_build(word,h):
    # Same production W718 routine with 79 forced leading acceptances
    # to embed the 4-label problem. No changes to the 83-label implementation.
    stream = list(range(4,83))+list(word)
    status, lengths, emitted = build(stream[::-1],[h])
    return status,[v-79 for v in lengths],emitted[79:]


def physical(B, q, seed, start, stream, use_z, code, letters, panel):
    frame = [B[74+panel]]+([66,5] if start==3 else [])
    row = seed
    prev = B[0] if start==1 else 5
    output = list(frame)
    for k,j in zip(stream,letters):
        current = B.copy()
        current.remove(prev)
        z = (code[j]+k)%82
        y = q[row][z]
        prev = current[y]
        output.append(prev)
        row = z if use_z else y
    assert len(output)==len(letters)+start
    return output


def plants():
    rng = Random(740)
    docs = {a:book(a) for a in A_SET}
    data = check_deal()
    banks,_ = construct()
    cases = [row['hold'] for row,_,_ in bank_list()]
    indexes = [cases.index(h) for h in ([22,0],[82,0],['free'],[21,1])]
    sizes = [98,102,117,101,136,123,118,119,113]
    counts = dict(literal=0,nonperiodic=0,events=0,clash=0)
    timer = Clock()
    for trial,(i,di,inv,use_z,ci,(deck,s),start) in enumerate(product(
            indexes,(1,-1),(0,1),(0,1),range(4),
            [(B,s) for B in STOPS for s in (0,)+STOPS[B]],(1,3))):
        q = banks[i][::di]
        if inv:
            q = inverse(q)
        b = inverse(q)
        B = data[deck]
        code = CODES[ci]
        a = len(code)
        word = KEYWORDS[(trial//3)%len(KEYWORDS)]
        alpha = alphabet(a,word)
        assert sorted(alpha)==sorted(A_SET[a])
        offsets = [rng.randrange(len(docs[a])-max(sizes)) for _ in sizes]
        src = [list(docs[a][o:o+l+1-start]) for o,l in zip(offsets,sizes)]
        runs = [range(i-start,j-start+1) for i,j in [(29,32),(37,49)]]
        for run in runs:
            for t in run:
                src[1][t]=src[0][t]
        letters = [bytes(alpha.index(ch) for ch in text) for text in src]
        for free in [False,True]:
            init = rng.randrange(82) if free else 0
            k = (bytes(rng.randrange(82) for _ in range(max(sizes))) if free else
                 shifts(word,max(sizes),s))
            if free:
                assert all(k[:-d]!=k[d:] for d in range(1,len(k)//2+1))
            rev,fwd = maps(code,k)
            paths = []
            for p,text in enumerate(letters):
                m = physical(B,q,init,start,k,use_z,code,text,p)
                wire = y_sd(B,m,start)[0]
                paths.append(wire)
                recovered = literals(b,wire,use_z,init,rev)
                assert recovered==text
                forward_prefix(q,B,m[:start],m[start:],use_z,init,fwd,recovered)
                counts['events']+=len(text)
            first,_ = decision(b,columns(paths),use_z,[allowed(code,82)],runs,False,init)
            assert all(f[init]==max(map(len,paths)) for f in first)
            if trial%163==0:
                first,_ = decision(b,columns(paths),use_z,[allowed(code,82)],runs)
                verify(q,paths,use_z,[code],runs,first)
            counts['nonperiodic' if free else 'literal']+=1
        # Construct a pair with a difference outside the fixed difference set.
        if trial%10==0:
            delta = next(v for v in range(82) if v not in {(x-y)%82 for x in code for y in code})
            wires = [[q[init][0]], [q[init][delta]]]
            for inputs in [wires[:1],wires[1:],wires]:
                first,_ = decision(b,columns(inputs),use_z,[allowed(code,82)],[])
                assert first[0][init]==int(len(inputs)==1)
                verify(q,inputs,use_z,[code],[],first)
            counts['clash']+=1
        timer.check()
    counts['timing']=timer.check()
    return counts


if __name__=='__main__':
    a = tiny()
    print(a,flush=True)
    c = tiny(3)
    print(c,flush=True)
    b = plants()
    print(b)
    save('controls',dict(tiny=a,tiny3=c,plants=b))
