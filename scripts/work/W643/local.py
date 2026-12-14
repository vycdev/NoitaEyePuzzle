from collections import defaultdict
from check import *
P=257

def subsets(s):
    groups=defaultdict(list)
    for i,w in enumerate(s):
        for j in range(len(w)):
            groups[tuple(w[:j])].append(i)
    choices=[]
    for prefix,I in groups.items():
        n=len(prefix)
        if len(I)>=3 and len(set(s[i][n] for i in I))>=2:
            choices.append((n,I))
    return sorted(choices,key=lambda z:-len(z[1]))

def reduced(w,r,v):
    a,b,c,d=1,(w[0]-r)%P,0,1
    j=1
    while j<len(w):
        x=w[j]-r
        if not x and j+1<len(w):
            z=w[j+1]-r
            if v<0:
                a,b,c,d=z*a%P,z*b%P,a,b
            else:
                h,k=(v*a+c)%P,(v*b+d)%P
                a,b,c,d=(a+z*h)%P,(b+z*k)%P,h,k
            j+=2
        else:
            a,b,c,d=x*a%P,x*b%P,a,b
            j+=1
    return (a,b,c,d)

def replay(w,r,v):
    # Evaluate an undivided integer word. Precision includes every division.
    t=P**2
    u=P if v<0 else v*t
    factor=(P if v<0 else t)**w[1:-1].count(r)
    q=P*factor
    a,b,c,d=1,0,0,1
    for x in w[:0:-1]:
        k=x-r+u
        a,b,c,d=(k*a+b)%q,t*a%q,(k*c+d)%q,t*c%q
    m=(a,(a*(w[0]-r+u)+b)%q,c,(c*(w[0]-r+u)+d)%q)
    assert all(x%factor==0 for x in m)
    return tuple(x//factor for x in m)

def line(a,b):
    return a*pow(b,-1,P)%P if b else P

def pair(m):
    a,b,c,d=m
    if not any(m) or det(m,P):return None
    y=line(a,c) if a or c else line(b,d)
    h=line(-b,a) if a or b else line(-d,c)
    return h,y

def contradiction(rel):
    if not rel:return False
    # A potential start outside the observed kernels imposes all images.
    return all(len({y for x,y in rel if x!=h})>1 for h,_ in rel)

def cover(s):
    choices=subsets(s)
    missing=[]
    used=Counter()
    for r in range(P):
        for v in (range(-1,P) if r<83 else [-1]):
            for n,I in choices:
                mats=[reduced(s[i][n:],r,v) for i in I]
                rel=[pair(m) for m in mats if pair(m)!=None]
                if contradiction(rel):
                    used[n,tuple(I)]+=1
                    for i,m in zip(I,mats):assert replay(s[i][n:],r,v)==m
                    # Independent dual test by choosing the common image first.
                    assert all(len({h for h,z in rel if z!=y})>=2 for _,y in rel)
                    break
            else:missing.append((r,v))
    return missing,used

def main():
    t=time.monotonic()
    s=frame(common.data(),2)
    print(subsets(s),flush=True)
    missing,used=cover(s)
    out=dict(used=[[n,I,z] for (n,I),z in used.items()],missing=missing,seconds=time.monotonic()-t)
    print(used,len(missing),missing[:20],out['seconds'])
    (OUT/'local.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
