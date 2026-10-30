import itertools as it, math, json
out=[]
for n,a in [(4,2),(5,2),(5,3),(6,2),(6,3)]:
 r=tuple(range(a)); ss=[];opts=[]
 for tail in it.permutations(range(1,n)):
  path=(0,)+tail;s=[0]*n
  for i in range(n):s[path[i]]=path[(i+1)%n]
  if not set(r).isdisjoint(s[x] for x in r):continue
  ss.append(s); per=[]
  for x in range(a):
   num=0
   for i in range(n):
    for j in range(i+1,n):
     t=list(range(n));t[i],t[j]=t[j],t[i]
     num+=all(s[t[y]]!=r[x] for y in r)
   per.append(num)
  opts.append(per)
 frames=math.prod(range(n-a+1,n+1));k=math.factorial(n)*frames*sum(math.prod(x) for x in opts)
 out.append({'n':n,'a':a,'cycles':len(ss),'action_counts':sorted(set(tuple(x) for x in opts)),'K':k})
assert [x['K'] for x in out]==[9216,1843200,0,262828800,1791590400]
print(json.dumps(out,indent=2))
