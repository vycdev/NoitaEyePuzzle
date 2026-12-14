"""Finite two-stack invariants and PM phase checks. No re-seeding."""
import itertools
import json
import math
import time
from history import R,save
from deal import S,A,P,more,ref,eyes
from recording import args


def prime_factors(n):
    k=2
    while k*k<=n:
        if n%k==0:
            yield k
            while n%k==0:
                n//=k
        k+=1
    if n>1:
        yield n


def stack_check():
    counts=[]
    for n in range(1,7):
        triples=0
        for perm in itertools.permutations(range(n)):
            reachable={(perm,tuple())}
            todo=list(reachable)
            while todo:
                a,b=todo.pop()
                for rev in (0,1):
                    left,right=(b,a) if rev else (a,b)
                    cost=0
                    if left:
                        right=right+(left[-1],)
                        left=left[:-1]
                        cost=2
                    down,up=(right,left) if rev else (left,right)
                    assert down+up[::-1]==perm
                    assert (cost-2*(len(up)-len(b)))%4==0
                    if (down,up) not in reachable:
                        reachable.add((down,up))
                        todo.append((down,up))
                    triples+=1
            assert len(reachable)==n+1
        counts.append(triples)
    return counts


def first(start,step,goal,period):
    # First hit among start+step*b, b>=0.
    g=math.gcd(step,period)
    if (goal-start)%g:
        return None
    return ((goal-start)//g)*pow(step//g,-1,period//g)%(period//g)


def phase():
    period=P-1
    proof={p:pow(A,period//p,P) for p in prime_factors(period)}
    assert pow(A,period,P)==1 and 1 not in proof.values()
    saved=json.loads((R/'deal.json').read_text())
    cases=[]
    for skip in [0,2]:
        base=2-skip+2*83+2*9
        for stop in (9,82,83):
            b=first(base,4,stop,period)
            # Other route: intersect congruent draw counts, checking all residues mod 4.
            possible=[(stop+k*period-base)//4 for k in range(1,5)
                      if (stop+k*period-base)%4==0]
            assert b==min(possible,default=None)
            if b is not None:
                x=S*pow(A,base+4*b,P)%P
                ctrl=saved['controls']['R'][str(stop)]
                assert x==ctrl['stop'] and more(x)==[r[0] for r in ctrl['next10']]
            cases.append(dict(undo=skip,base=base,goal=stop,rev=b,moves=9+2*b if b is not None else None))
    return proof,cases


def coin():
    # Two PM advances separate successive index draws. Check their indices at these starts.
    c0,_=eyes()
    data=[]
    for undo in [0,2]:
        s=args(undo)[0]
        for width in [5,83]:
            x=more(s,3)[-1]
            labels=[]
            for _ in range(9):
                labels.append(ref.pick(x,width-1,'T'))
                x=(A*A%P)*x%P
            assert x==more(s,21)[-1]
            rows=json.loads((R/'viewer.json').read_text())['coins']
            row=next(row for row in rows if row['argument']==s and row['size']==width)
            assert labels==row['clicks'] and x==row['finish'][2][0]
            repeats=[(i,j) for i in range(9) for j in range(i) if labels[i]==labels[j]]
            assert repeats and len(set(c0))==9
            data.append([undo,width,repeats,labels==c0,labels[::-1]==c0])
    return data


if __name__=='__main__':
    start=time.monotonic()
    proof,rows=phase()
    result=dict(order=proof,cases=rows,small_transitions=stack_check(),coin=coin())
    save(R/'lifetime.json',result)
    print(result)
    print('elapsed',time.monotonic()-start)
