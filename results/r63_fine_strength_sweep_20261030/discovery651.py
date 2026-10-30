"""Independent slow discovery adapted from the 611 audit."""
def slow_detect(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   vals.append(d)
  cuts.append(max(vals))
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for off in range(1-len(a),len(b)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(a),len(b)-off)
    if hi-lo<24:continue
    previous=-1
    for start in range(lo,hi):
     f={};rev={};end=start;eq=0
     while end<hi:
      x,y=a[end],b[end+off]
      if (x in f and f[x]!=y) or(y in rev and rev[y]!=x):break
      f[x]=y;rev[y]=x;eq+=x==y;end+=1
     length=end-start
     if end!=previous and length>=24 and 4*eq<=length and length-len(f)>=3:
      out.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
     previous=end
 return out
