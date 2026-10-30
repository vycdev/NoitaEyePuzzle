import itertools as it, subprocess, json, time, hashlib, pathlib, math
P=pathlib.Path(__file__).parent
exe=P/'generated/counter'
def factors(n,a,allr=True):
 ps=list(it.permutations(range(n))); ts=[]
 for i in range(n):
  for j in range(i+1,n):
   t=list(range(n));t[i],t[j]=t[j],t[i];ts.append(t)
 rs=it.permutations(range(n),a) if allr else [tuple(range(a))]
 for r in rs:
  for s in ps:
   x=0; seen=set()
   while x not in seen: seen.add(x);x=s[x]
   if x!=0 or len(seen)!=n or any(s[x] in r for x in r):continue
   opts=[[tuple(s[t[i]] for i in range(n)) for t in ts if all(s[t[y]]!=r[x] for y in r)] for x in range(a)]
   for u in it.product(*opts):
    for d in ps: yield (d,r,s,u)
def forward(key,word,lf):
 d,r,s,u=key; d=list(d); h=[];prev=None; out=[]; q=next(x for x in range(len(d)) if x not in r)
 for a in word:
  deck=d.copy()
  if lf and prev is not None:
   p=deck.index(prev)
   if p in r:deck[p],deck[q]=deck[q],deck[p]
  face=deck[r[(sum(h)-a)%len(r)] if lf else r[a]];out.append(face);prev=face
  d=[d[u[a][i]] for i in range(len(d))];h=(h+[a])[-3:]
 return tuple(out)
def count(n,a,lf,bodies,edges,allr=False):
 inp=f'{n} {a} {int(lf)} {int(allr)} {len(bodies)} {len(edges)}\n'+''.join(str(len(b))+' '+' '.join(map(str,b))+'\n' for b in bodies)+''.join(' '.join(map(str,e))+'\n' for e in edges)
 return list(map(int,subprocess.check_output([str(exe)],input=inp,text=True).split()))
def main():
 t=time.monotonic(); checks=[]
 for lf in (False,True):
  keys=list(factors(4,2)); words=list(it.product(range(2),repeat=3)); hist={}
  for k in keys:
   for w in words:
    c=forward(k,w,lf);hist[c]=hist.get(c,0)+1
  for c in list(it.product(range(4),repeat=3)):
   got=count(4,2,lf,[c],[]); assert got[0]==len(keys) and got[1]==hist.get(c,0),(lf,c,got,hist.get(c,0))
   assert got==count(4,2,lf,[c],[],True)[:5]+[12]
  checks.append({'reader':lf,'keys':len(keys),'histogram_samples':64,'exhaustive_forward_words':len(keys)*len(words)})
 for lf in (False,True):
  c=[[0,1,2,3],[2,3,0,1]];e=[(0,0,1,0,2),(0,1,1,1,2)]
  f=count(5,2,lf,c,e);g=count(5,2,lf,c,e,True);assert f[:5]==g[:5],(f,g)
  checks.append({'n5_frame':lf,'counts':f,'literal_factor':g[-1]})
 assert count(5,3,False,[[0]],[])[0]==0
 print(json.dumps({'checks':checks,'seconds':time.monotonic()-t},indent=2))
if __name__=='__main__':main()
