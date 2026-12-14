"""Gapped seven-word common core. Test necessary endpoint equalities only first."""
from collections import Counter, defaultdict
from itertools import product
from math import comb
from time import perf_counter
import json
from screen import OUT, encode, code, V, verse, pair
from replay import load,flag

WORDS = 'LUKI SYNNYT SYITÄ MYÖTEN LUOTTEHET LOMIA MYÖTEN'.split()
ENDS = ['LI','ST','SÄ','MN','LT','LA','MN']


def options(w):
    return [''.join(choice) for choice in product(*[(c,'') if c in V and 0<i<len(w)-1
                                                     else (c,) for i,c in enumerate(w)])]


OPTS = [options(w) for w in WORDS]
WIDTHS = [sorted(set(map(len,opts))) for opts in OPTS]
for opts,end,width in zip(OPTS,ENDS,WIDTHS):
    assert width==list(range(width[0],width[-1]+1))
    assert all(flag(t)[0]+flag(t)[-1]==end for t in opts)


def ordered(row):
    # Precompute word intervals. A repeated endpoint must have enough
    # copies in the whole panel even if all constraints elsewhere are dropped.
    freq=Counter(row)
    count=Counter(''.join(ENDS))
    n=len(row)
    cand=[]
    for i,ends in enumerate(ENDS):
        before=sum(w[0] for w in WIDTHS[:i])
        after=sum(w[0] for w in WIDTHS[i+1:])
        cand.append([(a,a+k-1) for k in WIDTHS[i] for a in range(before,n-after-k+1)
                     if freq[row[a]]>=count[ends[0]] and freq[row[a+k-1]]>=count[ends[1]]])
    # Index intervals by the endpoint ranks already required by earlier words.
    # An MN interval must also recur later after at least two intervening words.
    keys = ['','','S','','LT','L','MN']
    indexes = []
    for i,intervals in enumerate(cand):
        index = defaultdict(list)
        for a,b in intervals:
            if i==3 and not any(j>b+8 and row[j]==row[a] and row[k]==row[b]
                                for j,k in cand[6]):
                continue
            ranks = dict(zip(ENDS[i],(row[a],row[b])))
            index[tuple(ranks[c] for c in keys[i])].append((a,b,ranks))
        indexes.append(index)
    out=[]
    def visit(i,path,seen):
        if i==7:
            out.append(tuple(path))
            return
        for a,b,ranks in indexes[i][tuple(seen[c] for c in keys[i])]:
            if i and a<=path[-1][1]:
                continue
            visit(i+1,path+[(a,b)],{**seen,**ranks})
    visit(0,[],{})
    return sorted(out)


def backward(row):
    # Last MN and first MN enclose LT and LA. Join repeated pairs first.
    domains=[[(j-k+1,j) for j in range(len(row)) for k in range(lo,hi+1) if j+1>=k]
             for lo,hi in [(3,4),(4,6),(3,5),(3,6),(5,9),(3,5),(3,6)]]
    assert [sorted({j-i+1 for i,j in dom}) for dom in domains]==WIDTHS
    out=[]
    for z in domains[6]:
        for m in domains[3]:
            if m[1]>=z[0] or row[m[0]]!=row[z[0]] or row[m[1]]!=row[z[1]]:
                continue
            for a in domains[5]:
                if not m[1]<a[0]<=a[1]<z[0]:
                    continue
                for t in domains[4]:
                    if not m[1]<t[0]<=t[1]<a[0] or row[t[0]]!=row[a[0]]:
                        continue
                    for y in domains[2]:
                        if y[1]>=m[0]:
                            continue
                        for s in domains[1]:
                            if s[1]>=y[0] or row[s[0]]!=row[y[0]] or row[s[1]]!=row[t[1]]:
                                continue
                            for q in domains[0]:
                                if q[1]<s[0] and row[q[0]]==row[t[0]]:
                                    out.append((q,s,y,m,t,a,z))
    return sorted(out)


def total(n):
    dp=[1]*(n+1)
    for widths in WIDTHS:
        new=[0]
        for j in range(1,n+1):
            new.append(new[-1]+sum(dp[j-k] for k in widths if k<=j))
        dp=new
    assert dp[-1]==sum(comb(n-sum(w)+7,7) for w in product(*WIDTHS) if sum(w)<=n)
    return dp[-1]


def exact(row,path):
    y=[r for a,b in path for r in row[a:b+1]]
    found=[]
    for words in product(*[[t for t in opts if len(t)==b-a+1]
                           for opts,(a,b) in zip(OPTS,path)]):
        x=flag(''.join(words))
        k=pair(x,y)[0]
        assert (k==len(x))==(code(x)==code(y))
        if k==len(x):
            cut=sum(map(len,words[:4]))
            found.append([words,sum(c in x[:cut] for c in x[cut:])])
    return found


def main():
    start=perf_counter()
    src=dict(verse())
    assert src[2985]+src[2986]==WORDS
    print(WIDTHS)
    for compact in (True,False):
        texts,x=encode([[w] for w in WORDS],compact)
        row=[]
        path=[]
        tape=list(code(x))
        for i,t in enumerate(texts):
            row.append(70+i)
            path.append((len(row),len(row)+len(t)-1))
            row.extend(tape[:len(t)])
            del tape[:len(t)]
        assert tuple(path) in ordered(row)==backward(row)
        assert any(list(ws)==texts and f>=4 for ws,f in exact(row,path))
        row[-1]=82
        assert tuple(path) not in ordered(row)==backward(row)
    out={}
    for name,row in load().items():
        paths=ordered(row)
        assert paths==backward(row)
        out[name]=dict(total=total(len(row)),endpoints=len(paths),
                       survivors=[(p,exact(row,p)) for p in paths])
        print(name,out[name]['total'],len(paths),flush=True)
    out['seconds']=perf_counter()-start
    (OUT/'gaps.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')
    print(out['seconds'])


if __name__=='__main__':
    main()
