"""Count guaranteed no-double schedules on the alphabetic restriction."""
from collections import defaultdict
from transitions import (WORDVAL,OUT,KEYS,arbitrary,books,it,json,rng_for,time,
                         transitions)


def cycle_counts(w,word):
    n=len(w)
    k=len(word)
    nbr=[[j for j,x in enumerate(row) if not x] for row in w]
    adj=[[int(x==0) for x in row] for row in w]

    def product(a,b):
        return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]

    power=adj
    for _ in range(k-1):
        power=product(power,adj)
    total=sum(row[i] for i,row in enumerate(power))
    count=0
    highest=-1
    for first in range(n):
        state={(first,0):1}
        for target in word:
            nxt=defaultdict(int)
            for (a,score),mult in state.items():
                for j in nbr[a]:
                    nxt[j,score+(a==target)]+=mult
            state=nxt
        for (j,score),mult in state.items():
            if j==first:
                count+=mult
                highest=max(highest,score)
    assert total==count

    # Start at the middle and go backwards on the transpose.
    second=-1
    mid=k//2
    for first in range(n):
        state={first:0}
        for h in range(k):
            state={a:max(state[j] for j in row if j in state)+(a==word[(mid-h-1)%k])
                   for a,row in enumerate(nbr) if any(j in state for j in row)}
        second=max(second,state.get(first,-1))
    assert second==highest
    if not count:
        return [0,0,0,None,0]

    def diversity(backwards):
        steps=nbr if not backwards else [[i for i in range(n) if j in nbr[i]] for j in range(n)]
        all_count=diff=largest=states=0
        for first in range(n):
            if not power[first][first]:
                continue
            dp={(first,1<<first):1}
            for h in range(1,k):
                nxt=defaultdict(int)
                for (a,mask),mult in dp.items():
                    for j in steps[a]:
                        if power[j][j] and (h<k-1 or first in steps[j]):
                            nxt[j,mask|(1<<j)]+=mult
                dp=nxt
                states+=len(dp)
                if states>2000000:
                    raise TimeoutError
            for (last,mask),mult in dp.items():
                d=bin(mask).count('1')
                largest=max(largest,d)
                all_count+=mult
                if d==k:
                    diff+=mult
        assert all_count==total
        return diff,largest,states
    try:
        diff,largest,states=diversity(False)
        other=diversity(True)
        assert (diff,largest)==other[:2]
        return [total,diff,largest,highest,max(states,other[2])]
    except TimeoutError:
        return [total,None,None,highest,None]


def main():
    start=time.perf_counter()
    rng=rng_for('alphabetic')
    for test in range(60):
        n=2+test%4
        word=[rng.randrange(n) for _ in range(3+test%3)]
        w=[[rng.randrange(2) for j in range(n)] for i in range(n)]
        legal=[s for s in it.product(range(n),repeat=len(word))
               if all(w[i][j]==0 for i,j in zip(s,s[1:]+s[:1]))]
        answer=cycle_counts(w,word)
        assert answer[:4]==[len(legal),sum(len(set(s))==len(s) for s in legal),
                            max((len(set(s)) for s in legal),default=0),
                            max((sum(x==y for x,y in zip(s,word)) for s in legal),default=None)]
    pals=[]
    for lang,poems in books():
        alphabet=list(range(26 if lang=='EN' else 29))+[29]
        pals.extend([set(it.product(alphabet,repeat=2)),
                     {pair for poem in poems for pair in zip(poem,poem[1:])}])
    results={}
    for key in [k[1:] for k in KEYS if k[0]=='F']:
        arr=[]
        for grid in transitions(key,pals)[:4]:
            w=[row[1:27] for row in grid[1:27]]
            cost,count=arbitrary(w,10)
            summary=cycle_counts(w,[x-1 for x in WORDVAL])
            assert summary[0]==(count if cost==0 else 0)
            arr.append([cost,*summary])
        print(key,arr,flush=True)
        results[key]=arr
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'alphabetic.json').write_text(json.dumps(dict(results=results,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
