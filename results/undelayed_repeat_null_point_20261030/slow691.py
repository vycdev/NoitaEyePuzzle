"""Slow independent passage discovery and lag recount for synthetic packets."""
import itertools

def discover(S):
    cuts=[]
    for i,a in enumerate(S):
        found=[0]
        for b in S[:i]:
            d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            found.append(d)
        cuts.append(max(found))
    result=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=S[i],S[j]
        for shift in range(1-len(a),len(b)):
            lo=max(cuts[i],cuts[j]-shift,0,-shift);hi=min(len(a),len(b)-shift)
            if hi-lo<24:continue
            previous=-1
            for left in range(lo,hi):
                f={};inv={};right=left;equal=0
                while right<hi:
                    x,y=a[right],b[right+shift]
                    if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):break
                    f[x]=y;inv[y]=x;equal+=x==y;right+=1
                n=right-left
                if right!=previous and n>=24 and 4*equal<=n and n-len(f)>=3:
                    result.append({'i':i,'j':j,'start':left,'end':right,'other_start':left+shift,'other_end':right+shift,'offset':shift,'length':n,'strength':n-len(f),'distinct':len(f),'literal_equalities':equal,'arrows':[list(x) for x in sorted(f.items())]})
                previous=right
    return result

def lags(S):
    hit=[0]*64;opp=[0]*64
    for j in range(9):
        for i in range(j):
            a,b=S[i],S[j];d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
            if d==0 or d==min(len(a),len(b)):continue
            for t in range(d+1,min(d+65,len(a),len(b))):opp[t-d-1]+=1;hit[t-d-1]+=a[t]==b[t]
    return hit,opp
