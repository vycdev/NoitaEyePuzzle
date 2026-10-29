def direct(S):
 cuts=[]
 for i,a in enumerate(S):
  vals=[0]
  for b in S[:i]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
   vals.append(k)
  cuts.append(max(vals))
 hits=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    if hi-lo<24:continue
    last=-1
    for start in range(lo,hi):
     m={};inv={}; lit=0;end=start
     while end<hi:
      a=x[end];b=y[end+off]
      if (a in m and m[a]!=b) or (b in inv and inv[b]!=a):break
      m[a]=b;inv[b]=a;lit+=a==b;end+=1
     if end>last and end-start>=24 and 4*lit<=end-start and end-start-len(m)>=3:hits.append((i,j,off,start,end,tuple(sorted(m.items()))))
     last=max(last,end)
 return hits
def normalized(h):return (h['i'],h['j'],h['offset'],h['start'],h['end'],tuple(sorted(map(tuple,h['arrows']))))
