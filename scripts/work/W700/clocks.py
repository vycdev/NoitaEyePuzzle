"""No paths reconstructed. Outputs are first contradictions and reachable-time counts."""
import itertools
import random
import subprocess
from collections import Counter,defaultdict
from tape import (D,T,GEN,ALPHA,save,books,from_csv,data,check_deal)


def exhaustive(seq,first,d,line,A):
    states={(tuple(d),0)}
    for k,x in enumerate(line):
        nxt=set()
        for deck,t in states:
            r=deck.index(x)
            if r==0 or r>A:
                continue
            if k+1==len(line):
                nxt.add((deck,t))
                continue
            p=list(deck)
            if first:
                p[0],p[r]=p[r],p[0]
            for j in range(len(seq)+1):
                q=p.copy()
                if not first:
                    u=q.index(x)
                    q[u],q[0]=q[0],q[u]
                nxt.add((tuple(q),t+j))
                a,b=seq[(t+j)%len(seq)]
                if not first or (a and b):
                    p[a],p[b]=p[b],p[a]
        if not nxt:
            return k,0
        states=nxt
    return -1,len(set(t for _,t in states))


def trial(seq,first,d,line,A):
    return [len(d),first,A,len(seq),len(line),len(seq),
            *itertools.chain.from_iterable(seq),*d,*line]


def controls():
    rng=random.Random(700)
    for seq in ([(3,1),(2,0),(1,0)],[(1,0),(2,2),(3,2)],[(1,2),(3,2),(2,0)]):
        for first,A in itertools.product((0,1),(1,2,3)):
            # Every length-four input over the deck of four. Physical branch
            # enumeration includes 0,1,2,3 elementary steps at each gap.
            for line in itertools.product(range(4),repeat=4):
                d=list(range(4))
                yield trial(seq,first,d,line,A),exhaustive(seq,first,d,line,A)
    prose=books()
    for i in range(32):
        first=i%2
        t=rng.randrange(82)
        seq=[T[(t+(j if i%4<2 else -j))%82] for j in range(82)]
        alpha=list(ALPHA.values())[i//4%4]
        src=prose[i//8%2]
        off=rng.randrange(len(src)-90)
        d=list(D)
        line=[]
        k=0
        for c in src[off:off+90]:
            r=alpha.index(c)+1
            x=d[r]
            line.append(x)
            if first:
                d[0],d[r]=d[r],d[0]
            for _ in range(rng.randrange(83)):
                a,b=seq[k]
                k=(k+1)%82
                if b or not first:
                    d[a],d[b]=d[b],d[a]
            if not first:
                u=d.index(x)
                d[0],d[u]=d[u],d[0]
        yield trial(seq,first,D,line,len(alpha)),(-1,None)


def run():
    check_deal()
    wires=from_csv()
    assert data()==wires
    expected=list(controls())
    rows=[[len(x),*x] for x in wires]+[[len(expected)]]+[x for x,_ in expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    process=subprocess.Popen([GEN/'clocks'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    process.stdin.write(inp)
    process.stdin.close()
    c=loose=0
    results=defaultdict(list)
    for line in process.stdout:
        name,key,*rest=line.split()
        if name=='control':
            assert int(key)==c
            trial_row,(k,n)=expected[c]
            fail,count=map(int,rest)
            if n is None:
                assert fail==-1 and count>0
            elif trial_row[1]:
                assert (k,n)==(fail,count)
            else:
                assert fail==-1 or (k!=-1 and fail>=k)
                if k==-1:
                    assert count>=n
                loose+=int(fail!=k)
            c+=1
        elif name=='controls':
            assert int(key)==c==len(expected)
            print('controls',c,'relaxation differences',loose,flush=True)
        elif name=='elapsed':
            secs=float(key)
        else:
            t,m,h,A,failed,terminal=map(int,rest)
            results[key+','+str(A)].append([int(name),t,m,h,failed,terminal])
    assert process.wait()==0 and len(results)==6
    for key,rows in sorted(results.items()):
        assert len(rows)==1968
        print(key,Counter(r[4] for r in rows))
    save('clocks.json',dict(controls=c,tiny_different_failure_index=loose,seconds=secs,
                            group='first,A',columns='dir,t,m,h,firstFailureIndex,terminalCount',
                            rows=results))


if __name__=='__main__':
    run()
