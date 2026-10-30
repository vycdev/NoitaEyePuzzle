"""Independent literal enumeration of canonical aligned isomorph windows."""
import itertools

def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def discover(S):
 cuts=[max([lcp(S[i],S[j]) for j in range(i)] or [0]) for i in range(len(S))];out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for off in range(1-len(a),len(b)):
   low=max(cuts[i],cuts[j]-off,0,-off);high=min(len(a),len(b)-off);previous=-1
   if high-low<24:continue
   for left in range(low,high-23):
    forward={};backward={};equal=0;right=left
    while right<high:
     x,y=a[right],b[right+off]
     if (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):break
     forward[x]=y;backward[y]=x;equal+=x==y;right+=1
    length=right-left
    if right!=previous and length>=24 and equal*4<=length and length-len(forward)>=3:
     out.append({'i':i,'j':j,'start':left,'end':right,'other_start':left+off,'other_end':right+off,'offset':off,'length':length,'strength':length-len(forward),'distinct':len(forward),'literal_equalities':equal,'arrows':sorted([list(x) for x in forward.items()])})
    previous=right
 return out
