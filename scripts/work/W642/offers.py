"""Look-ahead legal continuation weights for the fixed cache alternatives."""
from primary import *
from cache import trace
from moment import histogram, partition, legal, add, paths
from fractions import Fraction
from itertools import permutations
from math import factorial

def ends(h,l,r,same):
    # All legal words ending away from r, minus those starting with l.
    if not any(h): return int(not same)
    if not l: return legal(h,r)
    rest=add(add(h,l,-1),l-1)
    return legal(h,r)-ends(rest,l-1,r-int(same),same)

def total(C,F):
    assert sum(C.values())==sum(n for n,_,_ in F)
    if not F: return 1
    if len(F)==1:
        n,l,r=F[0]
        return ends(histogram(C),C[l],C[r],l==r and l is not None)
    (n,l,r),(m,u,v)=F
    special=sorted({w for w in (l,r,u,v) if C[w]})
    rest=C.copy()
    for w in special: del rest[w]
    grouped=defaultdict(list)
    for (a,b,k),f in partition(histogram(rest),n).items():
        grouped[k].append((a,b,f))
    z=0
    for cnt in product(*(range(C[w]+1) for w in special)):
        L=Counter(dict(zip(special,cnt)))
        R=C-L
        for A,B,f in grouped[n-sum(cnt)]:
            for w in special:
                A=add(A,L[w])
                B=add(B,R[w])
            z+=f*ends(A,L[l],L[r],l==r and l is not None)*ends(B,R[u],R[v],u==v and u is not None)
    return z

def check():
    count=0
    for s in ('aaabbcd','abbbccd','aabcdd','aabbccdd'):
        W=set(permutations(s))
        for cut in [1,3,len(s)]:
            for l,r,u,v in [('a','a','c','b'),('b','c','b','b'),('z','y','a','a'),('a','d','c','z')]:
                F=[(cut,l,r)]+([(len(s)-cut,u,v)] if cut<len(s) else [])
                val=sum(prev.legal((l,)+w[:cut]+(r,)) and (cut==len(s) or prev.legal((u,)+w[cut:]+(v,))) for w in W)
                assert val==total(Counter(s),F)
                count+=1
    return count

def completions(m,segments,i,w=None):
    if w is not None and w==m[i-1]: return 0
    C=Counter(m[t] for a,b in segments for t in range(max(a,i),b))
    if w is not None:
        assert C[w]
        C[w]-=1
    F=[(b-max(a,i)-int(w is not None and a<=i),w if a<=i and w is not None else m[max(i,a)-1],
        m[b] if b<len(m) else None) for a,b in segments if b>i]
    if F[0][0]==0:
        if F[0][1]==F[0][2]: return 0
        F=F[1:]
    val=total(C,F)
    if F:
        assert val==paths.weight(C,F,None,[0]*len(F))
    return val

def main():
    start=time.perf_counter()
    x,R=prev.load()
    result=dict(toys=check(),den={},events=[])
    ratios={k:{b:Fraction(1) for b in (4,16,64,0)} for k in ('all','unequal')}
    ref=json.loads(Path('results/work/W606/exact.json').read_text())['M']['blocks']
    for p,I in prev.blocks(R,'M'):
        m=x[p]
        if max(Counter(m[i] for i in I).values())<3: continue
        segments=[(a,b) for q,a,b in R if q==p]
        D=completions(m,segments,I[0])
        assert D==next(z['den'] for z in ref if z['panel']==names[p])
        result['den'][names[p]]=D
        for i,offer,actual,n,d in trace(m,segments,'depth',True):
            assert len(offer)==1 and actual not in offer
            w=offer[0]
            a,b=next((a,b) for a,b in segments if a<=i<b)
            j,k=[t for t in range(a,i) if m[t]==w][-2:]
            assert len(set(m[j+1:k]))==len(set(m[k+1:i]))
            den=completions(m,segments,i)
            num=completions(m,segments,i,w)
            assert den>num>=0
            unequal=k-j!=i-k
            result['events'].append(dict(panel=names[p],sites=[j,k,i],rank=w,actual=actual,
                                     unequal=unequal,offered=num,den=den,prob=num/den))
            print(names[p],j,k,i,w,actual,unequal,num/den,flush=True)
            for key,vals in ratios.items():
                if key=='unequal' and not unequal: continue
                for odds in vals:
                    vals[odds]*=Fraction(den,den+(odds-1)*num) if odds else int(not num)
            if num and ('first' not in result or (unequal and 'firstUnequal' not in result)):
                for t in I:
                    if t<=i or m[t]!=w: continue
                    alt=m[:]
                    alt[i],alt[t]=alt[t],alt[i]
                    if prev.legal(alt):
                        assert Counter(m)==Counter(alt)
                        T=stack([alt],[(0,a,b)])[0]
                        assert any(z[1:5]==(w,j,k,i) and z[5]==z[6] for z in T)
                        result.setdefault('first',[names[p],i,t])
                        if unequal: result.setdefault('firstUnequal',[names[p],i,t])
                        break
                else: raise AssertionError('need non-swap witness')
    result['ratios']={k:{b:[str(f),float(f)] for b,f in d.items()} for k,d in ratios.items()}
    result['seconds']=time.perf_counter()-start
    print(result['ratios'],result['seconds'])
    (OUT/'offers.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
