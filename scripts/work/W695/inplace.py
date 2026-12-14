"""Follow-up 3. Persistent array, including the rejected proposals."""
import itertools
import random
import time
from collections import Counter
import physical as ph
from rewind import (S,P,G,sc,NAMES,BOOKS,SIZES,inputs,
                    decode,save,sha,prose)


def walk(rows, n, inverse_read, sizes, budget):
    """rows(k) returns the kth most recent increment, k=1 is last."""
    bounds={}
    limits=[]
    for r in range(1,n) if inverse_read else (0,):
        values={r}
        x=r
        # F maps the current array's slots to final slots.
        F=bytes(range(n))
        for k in range(1,budget+1):
            p=rows(k)
            if inverse_read:
                x=p[x]
            else:
                F=bytes(F[p.index(i)] for i in range(n))
                x=F[0]
            if x==r:
                why='repeat'
                break
            values.add(x)
            size=len(values)-1
            if size>max(sizes):
                why='over'
                break
            if size in sizes and (not inverse_read or x==0):
                assert k not in bounds
                bounds[k]=size
        else:
            why='limit'
        limits.append((r,k,why,len(values)-1))
    return bounds,limits


def forward(recent,n,inverse_read,sizes):
    """From each possible identity start, append rows until the endpoint."""
    out={}
    for k in range(1,len(recent)+1):
        u=bytes(range(n))
        seen={0}
        for p in recent[:k][::-1]:
            u=p.translate(u+bytes(256-n))
            a=u.index(0) if inverse_read else u[0]
            new=a not in seen
            seen.add(a)
        if new and len(seen)-1 in sizes:
            out[k]=len(seen)-1
    return out


def carry(seed,stride,flip,inv,count=None,target=None):
    """Literal swaps on a single persistent deck, in physical time."""
    d=sc.I
    seen={0}
    bank=[]
    used=[]
    tops=[]
    for i in range(1,10001):
        tape,seed=ph.swap_tape(seed,stride)
        d=ph.apply(reversed(tape) if flip else tape,d)
        top=d.index(0) if inv else d[0]
        if top not in seen:
            used.append(i)
            row=bytes(d.index(j) for j in sc.I) if inv else d
            bank.append(row)
            seen.add(top)
        tops.append(top)
        if i==count or len(bank)==target:
            return seed,bank,used,tops
    raise AssertionError('cap')


def rewind(t,stride,flip,inv):
    jump=pow(G,-stride,P)
    states=[t]
    recent=[]
    def rows(k):
        if k>len(recent):
            assert k==len(recent)+1
            seed=states[-1]*jump%P
            p,end=sc.fy(seed)
            assert states[-1]==(end if stride==82 else G*end%P)
            states.append(seed)
            recent.append(sc.inverse(p) if flip else p)
        return recent[k-1]
    result,limits=walk(rows,83,inv,SIZES,10000)
    assert all(why!='limit' for r,k,why,m in limits)
    starts,a,b=ph.history(t,stride,len(recent))
    assert starts==states[1:][::-1]
    physical=(b if flip else a)[::-1]
    assert recent==physical
    assert forward(physical,83,inv,SIZES)==result
    answer={}
    for k,size in result.items():
        seed=states[k]
        end,bank,kept,tops=carry(seed,stride,flip,inv,target=size)
        assert end==t and kept[-1]==k and len(bank)==size
        u=sc.I
        seen={0}
        sel=[]
        for p in recent[:k][::-1]:
            u=bytes(u[j] for j in p)
            r=sc.inverse(u) if inv else u
            if r[0] not in seen:
                sel.append(r)
                seen.add(r[0])
        assert sel==bank
        answer[k]=(seed,bank,kept,tops)
    return answer,limits


def controls():
    checked=Counter()
    for n,length in [(3,5),(4,3)]:
        sizes=list(range(1,n))
        perms=list(map(bytes,itertools.permutations(range(n))))
        for seq in itertools.product(perms,repeat=length):
            for inv in [False,True]:
                cuts,_=walk(lambda k:seq[k-1],n,inv,sizes,length)
                assert cuts==forward(seq,n,inv,sizes)
                checked['tiny']+=1
                checked['legal_cuts']+=len(cuts)
    rng=random.Random(695)
    texts=prose()
    plants=[]
    for stride,flip,inv in itertools.product((82,83),(0,1),(0,1)):
        size=30 if flip else 27
        for _ in range(1000):
            seed=rng.randrange(1,P)
            t,rows,used,tops=carry(seed,stride,flip,inv,target=size)
            if 0 in tops and len(tops)-tops.count(0)>size:
                break
        else:
            raise AssertionError('plant failed')
        answers,_=rewind(t,stride,flip,inv)
        assert answers[len(tops)]==(seed,rows,used,tops)
        plants.append([stride,flip,inv,seed,t,len(tops),tops.count(0),len(tops)-tops.count(0)-size])
        letters=sc.BOOKS[2*flip]
        for d in ph.deal(t).values():
            pt=bytes(letters.index(c) for c in texts[flip][3800:3900])
            assert decode(d,rows,ph.encrypt(d,rows,pt),0)==(pt,None)
            checked['prose']+=1
    return checked,plants


def main():
    t=time.perf_counter()
    ctrl,plants=controls()
    print(ctrl,flush=True)
    decks,data=inputs()
    witnesses={}
    trials=[]
    limits={}
    summaries={}
    complete=[]
    for stride,flip,inv in itertools.product((82,83),(0,1),(0,1)):
        name=f'{stride}-{flip}-{inv}'
        ans,stops=rewind(S,stride,flip,inv)
        limits[name]=stops
        ctr=summaries[name]=Counter()
        ctr['max_cut']=max(row[1] for row in stops)
        ctr['banks']=len(ans)
        for k,(seed,bank,keep,tops) in ans.items():
            a=len(bank)
            ctr[str(a)]+=1
            key=f'{name}-{a}-{k}'
            witnesses[key]=dict(seed=seed,kept=keep,tops=tops,ordered=sha(b''.join(bank)),
                                unnamed=sha(b''.join(sorted(bank))))
            labels=[tag for tag,b in BOOKS.items() if len(b)==a]
            assert ph.deal(S)==decks
            for dk,f in itertools.product(decks,(1,3)):
                checked=[]
                for panel,msg in zip(NAMES,data):
                    pt,fail=decode(decks[dk],bank,msg,f)
                    checked.append([list(pt),fail])
                    ctr['named_panels']+=len(labels)
                    ctr['max_depth']=max(ctr['max_depth'],len(pt))
                    if fail is None:
                        for tag in labels:
                            complete.append([key,dk,f,panel,tag,''.join(BOOKS[tag][c] for c in pt)])
                trials.append([key,dk,f,labels,checked])
        print(name,ctr,flush=True)
    result=dict(checked=ctrl,plants=plants,limits=limits,groups=summaries,banks=witnesses,
                trials=trials,texts=complete,seconds=time.perf_counter()-t)
    save('inplace',result)
    print(result['seconds'],len(complete))
    for txt in complete:
        print(txt)


if __name__=='__main__':
    main()
