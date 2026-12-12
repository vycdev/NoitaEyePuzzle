"""Support obstructions to close wording under unit Levenshtein edits."""
from collections import defaultdict
from functools import lru_cache
import itertools,json,time
from screen import PH,OUT,data,NAMES,tags,canon,rng

def gain(t,d,c):
    # At fixed net length d and total cost c, the remaining budget buys
    # substitutions or a paired insertion/deletion. Maximize support gain.
    r=c-abs(d)
    if r<0:return -10000
    return max(2*d,-d)+(2*r if t=='V' else 3*(r//2)+r%2)

def audit():
    for t in 'VI':
        by=defaultdict(int)
        for i in range(60):
            for d in range(60-i):
                for s in range(60-i-d):
                    by[i-d,i+d+s]=max(by[i-d,i+d+s],2*i+d+(2 if t=='V' else 1)*s)
        assert all(gain(t,d,c)==v for (d,c),v in by.items())
        for s in PH:
            old=len(set(tags(s,t)))
            for i,c in enumerate(s):
                opts=[s[:i]+'E'+s[i:],s[:i]+'K'+s[i:]]
                if c!=' ':opts.extend([s[:i]+s[i+1:],s[:i]+'R'+s[i+1:]])
                if t=='I' and c==' ':opts.append(s[:i]+s[i+1:])
                if t=='I' and i and ' ' not in s[i-1:i+1]:opts.append(s[:i]+' '+s[i:])
                for u in opts:
                    assert len(set(tags(u,t)))-old<=gain(t,len(u.replace(' ',''))-len(s.replace(' ','')),1)

def pop(mask):return bin(mask).count('1')

def search(p,end,words,t,free):
    x,z=[tags(w,t) for w in words]
    a,b=len(x),len(z)
    A,B,J=map(lambda u:len(set(u)),(x,z,x+z))
    # Greedy prefix/suffix masks from opposite ends. Free starts allow gaps.
    starts=range(end-1) if free else [0]
    stops=range(2,end+1) if free else [end]
    def side(n,support,reverse,outer):
        rows=[]
        for i in outer:
            mask=0
            for length in range(1,(i if reverse else end-i)+1):
                mask|=1<<p[i-length if reverse else i+length-1]
                d=length-n
                c=abs(d)
                while support+gain(t,d,c)<pop(mask):c+=1
                rows.append((c,d,i-length if reverse else i+length,mask))
        return sorted(rows)
    L=side(a,A,False,starts)
    R=side(b,B,True,stops)
    best=60
    example=None
    for ca,da,u,X in L:
        if ca+R[0][0]>=best:break
        for cb,db,v,Y in R:
            if ca+cb>=best:break
            if u>v:continue
            need=pop(X|Y)-J
            if gain(t,da,best-cb-1)+gain(t,db,best-ca-1)<need:continue
            for c in range(ca+cb,best):
                if any(gain(t,da,j)+gain(t,db,c-j)>=need for j in range(ca,c-cb+1)):
                    best=c
                    example=[u-a-da+1,u+1,v+1,v+b+db+1]
                    break
    assert example
    return best,example

def verify(p,end,words,t,free,expected):
    # Explicit edit triples, direct interval sets, complementary budgets.
    x,z=[tags(w,t) for w in words]
    mx=defaultdict(lambda:-1)
    for i,d,s in itertools.product(range(expected+1),repeat=3):
        c=i+d+s
        if c<=expected:
            mx[c,i-d]=max(mx[c,i-d],2*i+d+s*(1+(t=='V')))
    def candidates(src,first):
        allowed=defaultdict(list)
        for (c,d),g in mx.items():
            n=len(src)+d
            if not 1<=n<end:continue
            for i in (range(end-n+1) if free else [0 if first else end-n]):
                w=frozenset(p[i:i+n])
                if len(w)<=len(set(src))+g:allowed[c].append((i+n if first else i,g,w))
        return allowed
    left,right=candidates(x,True),candidates(z,False)
    J=len(set(x+z))
    for cost in range(expected+1):
        for c in range(cost+1):
            for u,g,X in left[c]:
                for v,f,Y in right[cost-c]:
                    if u<=v and len(X|Y)<=J+g+f:
                        assert cost==expected
                        return
    raise AssertionError

def main():
    start=time.perf_counter()
    audit()
    for k in range(24):
        t='IV'[k%2]
        g=rng('edits',k)
        src=[w[:2]+'AL'+w[3:] if g.randrange(2) else w[:-1] for w in PH]
        p=canon(tags(src[0],t)+tags(src[1],t))
        v,_=search(p,len(p),PH,t,False)
        assert v<=4
        verify(p,len(p),PH,t,False,v)
    h,seqs,ends=data()
    out=[]
    for order,words in zip(['AB','BA'],[PH,PH[::-1]]):
        for tag,l in itertools.product('VI',('last','full','physical','free')):
            vals=[]
            for name,p,e in zip(NAMES,seqs,ends):
                end=e.get(l,len(p)+1)-1
                v,span=search(p,end,words,tag,l=='free')
                verify(p,end,words,tag,l=='free',v)
                vals.append(v)
                out.append(dict(panel=name,tag=tag,order=order,end=l,bound=v,clocks=span))
            print(order,tag,l,vals,round(time.perf_counter()-start,2),flush=True)
    (OUT/'edits.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,rows=out),indent=1)+'\n')
if __name__=='__main__':main()
