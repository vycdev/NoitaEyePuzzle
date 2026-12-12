"""Conservative lower bounds without disjointness of repeat suppression."""
import itertools
import time
from screen import verse, eyes, write
from replay import parse


def required(c,v):
    return c in 'AEIOU' if v else c not in 'AEIOUYÄÖÈÉ'


def need(runs,lens,v):
    # For successive starts, the longest affordable right endpoint is monotone.
    answer = [[999] for n in lens]
    for r,s in enumerate(runs,1):
        m=len(s)
        charge = [0]+[int(required(c,v) and c!=a) for a,c in zip(s,s[1:])]
        acc = list(itertools.accumulate(charge,initial=0))
        for h,n in enumerate(lens):
            end=0
            for i in range(m-(n+1)//2+1):
                end=max(end,i+1)
                while end<m and end+1-i+acc[end+1]-acc[i+1]<=n:
                    end+=1
                k=n-(end-i)
                if k<=n//2 and k<answer[h][0]:
                    answer[h]=[k,r,i]
    return answer


def replay(runs,n,k,v):
    # Compute the minimum number of compulsory positions among all
    # windows with n-k source letters. Use only internal edges.
    w=n-k-1
    low=999
    for s in runs:
        edges=[int(a!=b and (b in 'AEIOU' if v else b not in 'AEIOUYÄÖÈÉ'))
               for a,b in zip(s,s[1:])]
        if len(edges)<w:
            continue
        total=sum(edges[:w])
        low=min(low,total)
        for a,b in zip(edges,edges[w:]):
            total+=b-a
            if total<low:
                low=total
    return low


def check():
    for s in map(''.join,itertools.product('ABY',repeat=7)):
        for mode in (False,True):
            for n,(k,*_) in zip(range(3,8),need([s],range(3,8),mode)):
                valid=[]
                for width in range((n+1)//2,n+1):
                    for i in range(len(s)-width+1):
                        z=s[i:i+width]
                        must=sum(required(c,mode) for c,_ in list(itertools.groupby(z))[1:])
                        if must+width<=n:
                            valid.append(n-width)
                assert k==min(valid,default=999)


if __name__=='__main__':
    tic=time.perf_counter()
    check()
    lens=list(map(len,eyes()))
    out={}
    for lang in ('EN','FI'):
        runs=[''.join(chr(x//4) for x in s) for s in verse(lang)]
        raw=[''.join(c for c,j in s) for s in parse(lang)]
        for arm in 'VC':
            v=arm=='V'
            rows=need(runs,lens,v)
            for n,a in zip(lens,rows):
                k=a[0]
                lower=replay(raw,n,k-1,v)
                upper=replay(raw,n,k,v)
                assert lower>k-1 and upper<=k
                a.extend([lower,upper])
            out[lang+arm]=rows
            print(lang+arm,rows,sum(a[0] for a in rows),time.perf_counter()-tic,flush=True)
    write('demand',out)
