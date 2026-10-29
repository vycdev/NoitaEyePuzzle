"""Independent enumeration and six structure counters on supplied sequences."""
from collections import defaultdict,Counter
from itertools import combinations
import time
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def lcp(a,b):
    k=0
    while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
    return k
def detect(S):
    cuts=[max([0]+[lcp(S[i],S[j]) for j in range(i)]) for i in range(len(S))]
    out=[]
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j]
        for off in range(1-len(a),len(b)):
            lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(a),len(b)-off)
            if hi-lo<24:continue
            end=lo; previous=-1; pairs=Counter(); left={};right={};equal=0
            for start in range(lo,hi):
                while end<hi:
                    x,y=a[end],b[end+off]
                    if (x in left and left[x]!=y) or (y in right and right[y]!=x):break
                    left[x]=y;right[y]=x;pairs[x,y]+=1; equal+=x==y;end+=1
                length=end-start; distinct=len(left)
                if end>previous:
                    if length>=24 and 4*equal<=length and length-distinct>=3:
                        out.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=length,strength=length-distinct,distinct=distinct,literal_equalities=equal,arrows=sorted([list(t) for t in left.items()])))
                    previous=end
                if start<end:
                    x,y=a[start],b[start+off]; pairs[x,y]-=1; equal-=x==y
                    if not pairs[x,y]:del left[x];del right[y]
    return out

def counters(S,H,seconds=10):
    def special(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
    offsets=defaultdict(set);direct=[]
    for k,h in enumerate(H):
        i,j=h['i'],h['j']; off=h['offset']; offsets[i,j].add(off);m=dict(h['arrows']); rev={v:k for k,v in m.items()}
        assert len(m)==len(rev) and all(m[a]==b for a,b in zip(S[i][h['start']:h['end']],S[j][h['other_start']:h['other_end']]))
        direct.append((i,j,h['start'],h['end'],off,m,2*k));direct.append((j,i,h['other_start'],h['other_end'],-off,rev,2*k+1))
    non=0
    for i in range(len(H)):
        f=dict(H[i]['arrows'])
        for j in range(i):
            if special(H[i]) and special(H[j]):continue
            g=dict(H[j]['arrows'])
            for x in f.keys() & g.keys():
                if f[x] in g and g[x] in f: non+=g[f[x]]!=f[g[x]]
    adj=defaultdict(list)
    for e in direct:adj[e[0]].append(e)
    best=bad=0; witness=None
    for e in direct:
        a,b,lo,hi,d,f,c=e
        for z in adj[b]:
            if z[1]==a:continue
            lo2=max(lo,z[2]-d);hi2=min(hi,z[3]-d)
            if lo2>=hi2:continue
            for w in adj[z[1]]:
                if w[1]!=a or d+z[4]+w[4]!=0:continue
                l=max(lo2,w[2]-d-z[4]);r=min(hi2,w[3]-d-z[4])
                if l>=r:continue
                labels=set(S[a][l:r]);num=sum(w[5][z[5][f[x]]]==x for x in labels); fail=len(labels)-num;bad+=fail
                if not fail and num>best:best=num;witness={'codes':[c,z[6],w[6]],'overlap':[l,r],'agree':num}
    begin=time.monotonic(); count=0;nodes=0;unknown=False
    def walk(root,at,seen,shift,lo,hi,first,last,depth):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes%16384==0 and time.monotonic()-begin>seconds:unknown=True;return
        for e in adj[at]:
            _,b,s,t,d,_,code=e
            if code==(last^1):continue
            l=max(lo,s-shift);r=min(hi,t-shift)
            if l>=r:continue
            n=depth+1;off=shift+d
            if b==root:
                if 2<=n<=8 and off==0 and first<(code^1):count+=1
            elif n<8 and b>root and b not in seen:walk(root,b,seen|{b},off,l,r,first,code,n)
            if unknown or count>=69:return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]<=root:continue
            walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or count>=69:break
        if unknown or count>=69:break
    values={'passages':len(H),'extras':sum(not special(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'noncommuting':non,'triangle_agreements':best}
    thresholds={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
    hits={k:(False if k=='closures' and unknown else values[k]>=v) for k,v in thresholds.items()};hits['triangle_agreements'] &= bad==0
    return {'values':values,'hits':hits,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT','triangle_failures':bad,'triangle_witness':witness,'nodes':nodes}
