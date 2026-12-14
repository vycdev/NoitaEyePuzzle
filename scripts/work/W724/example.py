"""A finite physical contradiction for one start, independent of the C++ code."""
from prepare import deal,lines,O
from time import process_time
import json
from itertools import combinations

def sweep(bits,back):
    # Cover 0..82 by doubling to 0..63, then adding 19.
    for n in (1,2,4,8,16,32,19):
        bits |= bits>>n if back else bits<<n
    return bits

def demonstrate(batch):
    d,tape=deal()
    start=61380
    bank={1+(6+3*k)%82 for k in range(37)}
    def move(deck,t):
        i,j=tape[t%82]
        if j:deck[i],deck[j]=deck[j],deck[i]
    for t in range(start):
        move(d,t)
    base={m:d[:] for m in batch}
    visit={}
    kids={():[]}
    at={():1}
    full=[]
    for depth in range(max(map(len,batch.values()))):
        if process_time()>9.8: raise TimeoutError
        for m,row in batch.items():
            if depth>=len(row):continue
            prefix=tuple(row[:depth+1])
            card=row[depth]
            a=base[m]
            if prefix not in kids:
                kids[prefix]=[]
                kids[prefix[:-1]].append(prefix)
                # Replay all earlier holds at zero delay. They commute
                # with every charged swap, since no swap touches zero.
                live=a[:]
                times={}
                for j in range(82*depth+1):
                    r=live.index(card)
                    if r in bank:times[r]=times.get(r,0)|(1<<j)
                    move(live,start+j)
                visit[prefix]=(m,depth,times,sum(times.values()))
                full.append(prefix)
            r=a.index(card)
            a[0],a[r]=a[r],a[0]
        before={}
        after={}
        for node in reversed(full):
            possible=visit[node][-1]
            if kids[node]:
                child=-1
                for c in kids[node]:child&=before[c]
                after[node]=child
                possible &= sweep(child,True)
            before[node]=possible
        assert all(before[c]&1 for c in kids[()])
        extreme=[{},{}]
        for node in full:
            p=node[:-1]
            prior=at[p]&before[node]
            assert prior
            if node not in after:continue
            reach=after[node]
            at[node]=sweep(prior,False)&reach
            m,index,masks,_=visit[node]
            # Both extreme count claims are tested against all 83 choices.
            for side,n in enumerate((0,82)):
                if not prior&(reach>>n):continue
                if any(prior&(reach>>v) for v in range(83) if v!=n): continue
                forced=[r for r,z in masks.items() if z&prior]
                if len(forced)==1:
                    extreme[side].setdefault(forced[0],(m,index))
        shared=extreme[0].keys() & extreme[1].keys()
        if shared:
            r=min(shared)
            # Just the conflicting locations, with no schedule or reader path.
            return dict(prefix=depth+1,zero=extreme[0][r],full=extreme[1][r],same_reader=True)
    return None

if __name__=='__main__':
    rows=[list(map(int,r.split()))[4:] for r in lines().splitlines()]
    result={'W2':demonstrate({3:rows[3]}),'all':demonstrate(dict(enumerate(rows))),
            'cpu':process_time()}
    for size in range(1,10):
        witnesses=[]
        for subset in combinations(range(9),size):
            test=demonstrate({m:rows[m][:9] for m in subset})
            if test:
                witnesses.append((subset,test))
        if witnesses:
            result.update(minimum=size,n_minimum=len(witnesses),first=witnesses[0])
            break
    result['cpu']=process_time()
    print(result)
    (O/'example.json').write_text(json.dumps(result)+'\n')
