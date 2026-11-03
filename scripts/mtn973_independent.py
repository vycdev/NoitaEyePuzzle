from mtn973_common import *
LENGTHS=L
def lcp(a,b):
 n=0
 for x,y in zip(a,b):
  if x!=y:break
  n+=1
 return n
def pattern(b):
    seen={};return [seen.setdefault(x,len(seen))for x in b]
def equivalent(a,b):return pattern(a)==pattern(b)
def independent_blocks(parent):
    cuts=[0]+[max(lcp(parent[i],parent[j])for i in range(j))for j in range(1,9)]
    hits=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=parent[i],parent[j]
        for d in range(24-len(a),len(b)-23):
            lo=max(cuts[i],cuts[j]-d);hi=min(len(a),len(b)-d)
            for s in range(lo,hi-23):
                f={};back={};end=s
                while end<hi:
                    x,y=a[end],b[end+d]
                    if (x in f and f[x]!=y)or(y in back and back[y]!=x):break
                    f[x]=y;back[y]=x;end+=1
                if end-s<24:continue
                if s>lo and equivalent(a[s-1:end],b[s-1+d:end+d]):continue
                n=end-s;rich=n-len(f);literal=sum(x==y for x,y in zip(a[s:end],b[s+d:end+d]))
                if rich>=3 and 4*literal<=n:
                    hits.append(dict(i=i,j=j,s=s,t=end,u=s+d,v=end+d,d=d,n=n,rich=rich,literal=literal))
    return sorted(hits,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))
