"""Independent partial-bijection windows on original indexed ciphertext bodies."""
from collections import Counter
from itertools import combinations

def prefixes(bodies):
    cuts=[]
    for i,s in enumerate(bodies):
        def lcp(t):
            return next((j for j,(a,b) in enumerate(zip(s,t)) if a!=b), min(len(s),len(t)))
        cuts.append(max((lcp(t) for t in bodies[:i]),default=0))
    return cuts

def windows(a,b,lo_a=0,lo_b=0,minlen=24,minimum_repeat=3):
    """Each diagonal; maximal with respect to either one-step extension."""
    result=[]
    for offset in range(lo_b-len(a)+1,len(b)-lo_a):
        start=max(lo_a,lo_b-offset); end=min(len(a),len(b)-offset)
        if start>=end: continue
        x2y={}; y2x={}; counts=Counter(); left=start
        for right in range(start,end):
            x,y=a[right],b[right+offset]
            while (x in x2y and x2y[x]!=y) or (y in y2x and y2x[y]!=x):
                u,v=a[left],b[left+offset]; counts[u,v]-=1
                if not counts[u,v]: del counts[u,v]; del x2y[u]; del y2x[v]
                left+=1
            x2y[x]=y; y2x[y]=x; counts[x,y]+=1
            # Emit only when right extension fails or ends. left is minimal for this right.
            if right+1<end:
                u,v=a[right+1],b[right+1+offset]
                if (u not in x2y or x2y[u]==v) and (v not in y2x or y2x[v]==u): continue
            n=right-left+1
            if n>=minlen and n-len(x2y)>=minimum_repeat and 4*sum(a[t]==b[t+offset] for t in range(left,right+1))<=n:
                result.append((left,right+1,left+offset,right+1+offset))
    return result

def detect(bodies):
    cuts=prefixes(bodies); out=[]
    for i,j in combinations(range(len(bodies)),2):
        out.extend((i,j,*w) for w in windows(bodies[i],bodies[j],cuts[i],cuts[j]))
    return cuts,out
