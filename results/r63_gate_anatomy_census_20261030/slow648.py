"""Direct span-by-span independent discovery and graph recount."""
import itertools

def discover(bodies):
 def prefix(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
 cuts=[max([prefix(a,b) for j,b in enumerate(bodies) if j<i],default=0) for i,a in enumerate(bodies)]
 found=[]
 for i,j in itertools.combinations(range(len(bodies)),2):
  a,b=bodies[i],bodies[j]
  for off in range(1-len(a),len(b)):
   begin=max(cuts[i],cuts[j]-off,0,-off);end=min(len(a),len(b)-off);previous=-1
   if end-begin<24:continue
   for left in range(begin,end):
    mapping={};inverse={};equal=0;right=left
    while right<end:
     x,y=a[right],b[right+off]
     if (x in mapping and mapping[x]!=y) or (y in inverse and inverse[y]!=x):break
     mapping[x]=y;inverse[y]=x;equal+=x==y;right+=1
    length=right-left;distinct=len(mapping)
    if right!=previous and length>=24 and 4*equal<=length and length-distinct>=3:
     found.append(dict(i=i,j=j,start=left,end=right,other_start=left+off,other_end=right+off,offset=off,length=length,strength=length-distinct,distinct=distinct,literal_equalities=equal,arrows=[list(x) for x in sorted(mapping.items())]))
    previous=right
 return found
