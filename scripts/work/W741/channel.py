from check import *
import dense
from banks import catalog,canonical,bitlist
from functools import lru_cache


@lru_cache(None)
def prepare(n,A):
    banks,meta=catalog(n,A)
    assert len(banks)==meta['total']
    if n<20:
        # Directly enumerate maximal bank/step pairs for all tiny graphs.
        brute=set()
        for k in range(A,n//2+1):
            for T in combinations(range(n),k):
                if T[0]!=0:continue
                safe=[d for d in range(1,n//2+1) if all((t+d)%n not in T for t in T)]
                for j in range(2,len(safe)+1):
                    for S in combinations(safe,j):
                        if all(t in T or any((t+d)%n in T or (t-d)%n in T for d in S) for t in range(n)):
                            brute.add((S,canonical(T,n)))
        assert {(s,canonical(bitlist(T,n),n)) for s,T in banks}==brute
    # Decreasing alphabet of speeds first on the positive controls and targets.
    banks.sort(key=lambda pair:-len(pair[0]))
    entries=[x for ds,T in banks for x in [T>>64,T%(1<<64),len(ds)]+list(ds)]
    return len(banks),' '.join(map(str,entries))


def line(B,A,options,ms,stop=0):
    k,entries=prepare(len(B),A)
    return (' '.join(map(str,[len(B),A,k,len(ms),stop]+B))+' '+entries+' '+
            ' '.join(map(str,[x for m in ms for x in [len(m)]+list(m)])))


def execute(name,lines):
    assert name=='dense'
    rows,t=run('channel',lines)
    return [[r[:2] for r in z[:-1]]+[z[-1]] for z in rows],t


def go():
    # Reuse exactly the previous generator and independent tiny oracle.
    dense.line=line
    dense.run=execute
    checks=dense.controls(None)
    (OUT/'channel_controls.json').write_text(json.dumps(checks)+'\n')
    assert all(r[0]==[1,1] for r in checks['plants'])
    data=eyes()
    order=[4]+[i for i in range(9) if i!=4]
    tags=[];lines=[]
    for (name,B),f in product(DECKS.items(),(1,3)):
        tags.append([name,f])
        lines.append(line(B,37,None,[data[i][f:] for i in order],1))
    rows,t=run('channel',lines)
    print(rows,t)
    (OUT/'channel.json').write_text(json.dumps(dict(tags=tags,rows=rows,times=t))+'\n')


if __name__=='__main__':go()
