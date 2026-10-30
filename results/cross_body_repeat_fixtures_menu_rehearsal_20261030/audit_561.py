import json,sys,pathlib
from count_561 import eq
O=[24,24,24,5,9,5,20,20,20]
def qualifying(b, same_only=False):
 hits=[]
 for i in range(9):
  for j in range(i,9):
   if same_only and i!=j:continue
   for d in range(1 if i==j else 1-len(b[i]),len(b[j])):
    lo=max(O[i]+1,O[j]+1-d);hi=min(len(b[i]),len(b[j])-d)
    if hi-lo<24:continue
    last=-1
    for a in range(lo,hi-23):
     f={};g={};equal=0;t=a
     while t<hi:
      x=b[i][t];y=b[j][t+d]
      if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
      f[x]=y;g[y]=x;equal+=x==y;t+=1
     n=t-a
     if t!=last and n>=24 and n-len(f)>=3 and 4*equal<=n:hits.append(n*(n-len(f)))
     last=t
 return sorted(hits,reverse=True)
root=pathlib.Path(sys.argv[1]);out={}
for name in ['cross16','cross24','cross32','cross40','cross48','cross_two_pairs']:
 x=json.loads((root/(name+'.json')).read_text()); b=qualifying(x['baseline']);s=qualifying(x['positive'],True)
 eq([],b);eq([],s)
 out[name]={'expected_baseline_all_windows':0,'observed':len(b),'expected_positive_same_windows':0,'observed_positive_same':len(s)}
(root/'audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('Independent exhaustive no-window audit: 12/12 PASS',flush=True)
