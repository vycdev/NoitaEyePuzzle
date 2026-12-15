"""Upper bound for a different book hiding the pauses on supplied pairs."""
from array import array
import ctypes as C
import itertools
import json
import time
from math import comb
from fractions import Fraction
from collections import Counter
from inputs806 import I, W, OUT, TMP, STATES, source, save, rng
from practice import layouts, emit

lib = C.CDLL(str(TMP/'hide.so'))
V = C.c_void_p
J = C.c_int
lib.compatible.argtypes = [J,J,J,V,J,V,V,V,J,V,C.c_double]
lib.compatible.restype = J


def forecast(t,m,s,phase,pause,r):
    if phase and m[t[0]]==1:
        return None
    result=[]
    prev=-1
    for i,x in enumerate(t):
        k=m[x]
        ban=prev if i and x==t[i-1] else -1
        if not i and phase:
            ban=0 if phase==1 else k-1
        if r:
            pool=list(range(k))
            if ban>=0:
                pool.remove(ban)
            if not pool:
                return None
            if len(pool)>1 or not pause:
                s=I.step(s)
            prev=pool[I.draw(len(pool),s)]
        else:
            k-=ban>=0
            if k<=0:
                return None
            if k>1 or not pause:
                s,q=W.draw_round(s,k)
            else:
                q=0
            prev=q+(0<=ban<=q)
        result.append(prev)
    return bytes(result)


def code(t,p,a,ids,r):
    if a is None:
        return ()
    if r:
        # Sort by alternative rank and check strict monotonicity of the old one.
        triples=sorted(set(zip(t,a,p)))
        for (x,i,j),(y,k,l) in zip(triples,triples[1:]):
            if x==y and (i>=k or j>=l):
                return ()
        return tuple(ids[row] for row in reversed(triples))
    # Insert into a sorted partial map. Equal occurrences must agree.
    field={}
    for x,i,j in zip(t,p,a):
        if field.setdefault((x,i),j)!=j:
            return ()
    ranks={}
    signature=[]
    for (x,i),j in sorted(field.items()):
        if ranks.get(x,-1)>=j:
            return ()
        ranks[x]=j
        signature.append(ids[x,i,j])
    return tuple(signature)


def prepare(strings,m,s,r):
    ids={(x,i,j):None for x,k in enumerate(m) for i in range(k) for j in range(k)}
    ids={key:i for i,key in enumerate(ids)}
    width=len(strings[0])
    records=[array('H') for _ in range(3)]
    mark=[bytearray() for _ in range(3)]
    pad=array('H',[65535])*width
    for t in strings:
        pa=[forecast(t,m,s,u,True,r) for u in range(3)]
        al=[forecast(t,m,s,u,False,r) for u in range(3)]
        for u,p in enumerate(pa):
            mark[u].append(int(p is not None and p==al[u]))
            seen=set()
            for a in al:
                key=() if p is None else code(t,p,a,ids,r)
                if key and key not in seen:
                    seen.add(key)
                    records[u].extend(key)
                    records[u].extend(pad[len(key):])
                else:
                    records[u].extend(pad)
    return records,mark


def weight(x,sizes,s):
    m=sizes[x]
    if m==1:
        return (0,0)
    _,q=W.draw_round(s,m-1)
    return q+1,m-q-1


def rank_law(n,m,g):
    return [Fraction(comb(g,r)*comb(n-g-1,m-1-r),comb(n-1,m-1)) for r in range(m)]


def weighted(strings,m,s,ans):
    """Integrate over the rank distribution of the initial owner's card.
    Scores are expressed in the same N-fold integer measure as invisible.py.
    """
    base=0
    use=[[0,0] for _ in m]
    n=sum(m)
    for i,t in enumerate(strings):
        x=t[0]
        base+=(n-2*m[x])*ans[1][2*i]+m[x]*ans[1][2*i+1]
        for j in (0,1):
            use[x][j]+=2*(ans[2+j][2*i]-ans[2+j][2*i+1])+ans[4+j][2*i+1]
    result=[]
    for g in range(n):
        score=Fraction(base)
        for x,size in enumerate(m):
            if size>1:
                cut=I.draw(size-1,I.step(s))+1
                mass=sum(rank_law(n,size,g)[:cut])
                score+=size*(mass*use[x][0]+(1-mass)*use[x][1])
        result.append(score)
    return result


def aggregate(strings,m,s,route,budget=1470):
    before=time.process_time()
    n=len(strings)
    first=bytes(t[0] for t in strings)
    N=sum(m)
    bank,mark=prepare(strings,m,s,route)
    weights=[weight(x,m,s) for x in range(len(m))]
    assert bank[0].itemsize==2
    exact1=sum(mark[0])**2
    exact3=0
    base=sum(mark[0])
    for x in range(len(m)):
        outside=base-sum(v for y,v in zip(first,mark[0]) if x==y)
        if m[x]==1:
            exact3+=outside**2
        else:
            for u,w in enumerate(weights[x],1):
                inside=sum(v for y,v in zip(first,mark[u]) if x==y)
                exact3+=w*(outside+inside)**2
    ans=[]
    for u,v,alt in ((0,0,1),(0,0,3),(1,0,3),(2,0,3),(1,1,3),(2,2,3)):
        raw=(J*(2*n))()
        ok=lib.compatible(n,len(strings[0]),alt,bytes(m),len(m),first,bank[u].buffer_info()[0],
                          bank[v].buffer_info()[0],route,raw,budget-time.process_time()+before)
        if not ok:
            raise TimeoutError('order comparison')
        ans.append(array('i',raw))
    c1=sum(ans[0][::2])
    c3=0
    for i,x in enumerate(first):
        # Distinct first letters x,y: N-m[x]-m[y] choices with neither
        # deleted. Identical first letters: N-m[x]. Symmetric ordered pairs.
        c3+=(N-2*m[x])*ans[1][2*i] + m[x]*ans[1][2*i+1]
        for j,w in enumerate(weights[x]):
            off=ans[2+j][2*i]-ans[2+j][2*i+1]
            same=ans[4+j][2*i+1]
            c3+=w*(2*off+same)
    return dict(c1=[exact1,c1],c3=[exact3,c3]),ans


def direct(strings,m,s):
    # Independent reference, small packs. Enumerate true initial roles,
    # compare all observation pairs within each name.
    def compatible(t,u,p,q,options):
        for a,b in options:
            if a is None or b is None:
                continue
            rows=sorted(set(zip(t+u,p+q,a+b)))
            if all(x!=y or (i<j and k<l)
                   for (x,i,k),(y,j,l) in zip(rows,rows[1:])):
                return True
        return False

    seq={(t,mode,u):forecast(t,m,s,u,mode,1) for t in strings for u in range(3) for mode in (False,True)}
    total1=total3=0
    for t,u in itertools.product(strings,repeat=2):
        a,b=seq[t,True,0],seq[u,True,0]
        if a is None or b is None:
            continue
        total1+=compatible(t,u,a,b,[(seq[t,False,0],seq[u,False,0])])
        def choice(letter,x,rank):
            if letter!=x:
                return 0
            if m[x]==1:
                return None
            return 1 if rank<I.draw(m[x]-1,I.step(s))+1 else 2
        cache={}
        for x,size in enumerate(m):
            for rank in range(size):
                h=choice(t[0],x,rank)
                k=choice(u[0],x,rank)
                if h is None or k is None:
                    continue
                if (h,k) not in cache:
                    others=itertools.product([seq[t,False,z] for z in range(3)],
                                              [seq[u,False,z] for z in range(3)])
                    cache[h,k]=compatible(t,u,seq[t,True,h],seq[u,True,k],others)
                total3+=cache[h,k]
    return total1,total3


def controls(data,starts,sizes):
    r=rng('order')
    count=0
    for m in ((1,1,2),(1,2,3),(2,2,3)):
        books=list(layouts(m))
        for g in range(sum(m)):
            empirical=Counter((b[g],b[:g].count(b[g])) for b in books)
            for x,size in enumerate(m):
                for j,q in enumerate(rank_law(sum(m),size,g)):
                    assert q*Fraction(size,sum(m))==Fraction(empirical[x,j],len(books))
    for m in ((1,2,3),sizes):
        for s in STATES.values():
            if len(m)==3:
                strings=[bytes(t) for t in itertools.product(range(3),repeat=4)]
            else:
                strings=[data[i:i+64] for i in r.sample(starts,40)]
            a,ar=aggregate(strings,m,s,0)
            b,br=aggregate(strings,m,s,1)
            assert a==b and ar==br
            assert sum(weighted(strings,m,s,ar))==sum(m)*a["c3"][1]
            assert (a['c1'][1],a['c3'][1])==direct(strings,m,s)
            count+=len(strings)**2
    # Finite book control: each true pair admitting a competing physical
    # book must be included among order-compatible cases.
    checks=0
    m=(1,2,3)
    books=list(layouts(m))
    short = [bytes(x) for x in itertools.product(range(3),repeat=2)]
    for s,t,u in itertools.product(STATES.values(),short,short):
        for g in (-1,3):
            alt={(emit(b,t,g,s,'always'),emit(b,u,g,s,'always')) for b in books}
            for book in books:
                c,z=emit(book,t,g,s,'pause'),emit(book,u,g,s,'pause')
                if c is None or z is None or (c,z) not in alt:
                    continue
                ranks=[sum(1 for j in range(v) if book[j]==book[v]) for v in c+z]
                for other in books:
                    if emit(other,t,g,s,'always')!=c or emit(other,u,g,s,'always')!=z:
                        continue
                    target=[sum(1 for j in range(v) if other[j]==other[v]) for v in c+z]
                    ix={(x,i,j):1 for x,n in enumerate(m) for i in range(n) for j in range(n)}
                    assert code(t+u,ranks,target,ix,0) and code(t+u,ranks,target,ix,1)
                    checks+=1
                    break
    assert checks
    return count,checks


def main():
    before=time.monotonic()
    data,starts,sizes,_=source()
    tests=controls(data,starts,sizes)
    print('checks',tests,flush=True)
    # A repeated singleton is impossible in both frames for every book.
    strings=[data[i:i+64] for i in starts]
    strings=[t for t in strings if not any(x==y and sizes[x]==1 for x,y in zip(t,t[1:]))]
    ref=json.loads((OUT/'invisible.json').read_text())
    output=[]
    spent=[0.,0.]
    for label,s in STATES.items():
        prev=None
        for r in range(2):
            start=time.process_time()
            result,rows=aggregate(strings,sizes,s,r,1470-spent[r])
            spent[r]+=time.process_time()-start
            print(label,r,result,spent,flush=True)
            if prev is not None:
                assert prev==(result,rows)
            else:
                prev=result,rows
        scores=weighted(strings,sizes,s,rows)
        assert sum(scores)==83*result['c3'][1]
        g=I.starts()[label][0].index(5)
        for f in (1,3):
            reference=next(x for x in ref['cells'] if x['deck']==label and x['frame']==f)['stages'][-1]
            exact,upper=result['c'+str(f)]
            assert reference['equal']==exact<=upper<=reference['legal']
            fixed=scores[g] if f==3 else Fraction(upper)
            assert exact<=fixed<=reference['legal']
            output.append(dict(deck=label,frame=f,lower=exact,slot=g if f==3 else None,
                               uniform_slot_upper=upper,upper=[fixed.numerator,fixed.denominator],
                               total=reference['legal']))
            print('fixed',label,f,float(fixed/reference['legal']),flush=True)
    save('hide.json',dict(checked=tests,offsets=len(strings),cpu=spent,cells=output,wall=time.monotonic()-before))


if __name__=='__main__':
    main()
