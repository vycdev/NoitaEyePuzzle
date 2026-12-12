"""All 2^9 lag masks before tie selection. Independent bit-plane replay."""
from replay import *

def bitplanes(eq,n,eligible):
    bitset=int(eq[::-1] or '0',2)
    full=(1<<n)-1
    parts=[full]
    for j in range(9):
        yes=bitset>>j
        parts=[p&~yes for p in parts]+[p&yes for p in parts]
    words=sum(1<<i for i in eligible)
    return [[bin(p&m).count('1') for p in parts] for m in (full,words)]

def analyze(groups,mode,g):
    target=previous(g)
    tied=sum(1<<i for i in T)
    totals=[[0]*512 for _ in range(2)]
    result=[Counter(),Counter()]
    pairs=[(i,j) for i in range(9) for j in range(i) if g[i]==g[j]]
    for row in groups:
        t,cut,_=tape(row,mode)
        n=max(0,len(t)-36)
        elig={i for i in cut if i+28 in cut}
        eq=''.join('1' if x==y else '0' for x,y in zip(t,t[28:]))
        prev=previous(t)
        masks=bitplanes(eq,n,elig)
        direct=[[0]*512 for _ in range(2)]
        for i in range(n):
            mask=int(eq[i:i+9][::-1],2)
            word=i in elig
            direct[0][mask]+=1
            if word: direct[1][mask]+=1
            # Earliest failure by direct comparisons against earlier cells.
            k=1
            while k<28 and all((g[k]==g[j])==(t[i+k]==t[i+j]) for j in range(k)):
                k+=1
            j=1
            while j<28 and (prev[i+j] if prev[i+j]<=j else 0)==target[j]:
                j+=1
            assert k==j
            five=bin(mask&tied).count('1')==5
            if five or k==28:
                s=t[i:i+37]
                train,bound,ok,types,_=chart(s,g)
                assert train==(k==28)
                for counts in result[:1+int(word)]:
                    if five:
                        counts['five']+=1
                        counts['five_homo_first']+=all(s[x]==s[y] for x,y in pairs)
                        counts['five_homo_both']+=all(s[x]==s[y] and s[x+28]==s[y+28] for x,y in pairs)
                        counts['five_both_shapes']+=previous(s[:9])==previous(s[28:])==target[:9]
                    counts['trained']+=train
                    counts['train6']+=train and bound
                    counts['exact']+=ok
                    counts['survivors']+=ok and bound
        assert masks==direct
        for a,b in zip(totals,masks):
            for m,k in enumerate(b): a[m]+=k
    for counts,tab in zip(result,totals):
        counts['marginals']=[sum(v for m,v in enumerate(tab) if (m>>j)&1) for j in range(9)]
        counts['six']=sum(v for m,v in enumerate(tab) if m&tied==tied)
    print(result,flush=True)
    return dict(counts=result,masks=totals)

if __name__=='__main__':
    start=time.monotonic()
    g=eye()
    out={'possible_offsets':[j for j,x in enumerate(g[28:]) if x in g[:28]]}
    for lang in BOOKS:
        groups=independent(lang)
        for mode in range(2):
            out[lang+str(mode)]=analyze(groups,mode,g)
    save('masks.json',dict(out,seconds=time.monotonic()-start))
