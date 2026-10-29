"""Independent implementation of the written step 282 passage corruption policy."""
import hashlib,itertools,json,random
QUOTAS=((0,1),(1,10),(1,4),(1,2),(3,4))
def kernel(packet,h):
 a=packet[h['i']][h['start']:h['end']]; b=packet[h['j']][h['other_start']:h['other_end']]
 assert len(a)==len(b)==h['length']
 return all((a[x]==a[y])==(b[x]==b[y]) for x in range(len(a)) for y in range(x))
def order(trial,count):
 raw=json.dumps([360000000,'passages',trial],separators=(',',':')).encode()
 ids=list(range(count));random.Random(int.from_bytes(hashlib.sha256(raw).digest(),'big')).shuffle(ids);return ids
def protection(packet):
 def prefix(a,b):
  for i,(x,y) in enumerate(zip(a,b)):
   if x!=y:return i
  return min(len(a),len(b))
 return [max(prefix(a,b) for j,b in enumerate(packet) if j!=i) for i,a in enumerate(packet)]
def damage(original,witnesses,trial,quota):
 p=[x[:] for x in original];cuts=protection(original);ids=order(trial,len(witnesses)); n=len(ids)*quota[0]//quota[1];log=[]
 def no_double(row,t):return (t==0 or row[t]!=row[t-1]) and (t+1==len(row) or row[t]!=row[t+1])
 for idx in ids[:n]:
  h=witnesses[idx];j=h['j'];row=p[j]
  if not kernel(p,h):log.append({'id':idx,'status':'already_broken','edits':[]});continue
  sites=range(max(h['other_start'],cuts[j]),h['other_end']);choice=None;attempts=[]
  for prefer in (True,False):
   for t in sites:
    old=row[t]
    for v in range(83):
     if v==old:continue
     row[t]=v;eligible=not prefer or no_double(row,t);broken=not kernel(p,h) if eligible else None;row[t]=old
     attempts.append([int(prefer),t,v,eligible,broken]);ok=eligible and broken
     if ok:choice=[(t,v)];break
    if choice:break
   if choice:break
  if choice is None:
   for prefer in (True,False):
    for t,u in itertools.combinations(sites,2):
     a,b=row[t],row[u]
     for v in range(83):
      if v==a:continue
      row[t]=v
      for w in range(83):
       if w==b:continue
       row[u]=w
       eligible=not prefer or (no_double(row,t) and no_double(row,u));broken=not kernel(p,h) if eligible else None
       attempts.append([int(prefer),t,v,u,w,eligible,broken])
       if eligible and broken:choice=[(t,v),(u,w)]
       row[u]=b
       if choice:break
      row[t]=a
      if choice:break
     if choice:break
    if choice:break
  changes=[]
  if choice:
   for t,v in choice:changes.append([j,t,row[t],v]);row[t]=v
  log.append({'id':idx,'status':'broken' if choice else 'UNBREAKABLE','edits':changes,'attempts':attempts})
 broken=[i for i,h in enumerate(witnesses) if not kernel(p,h)]
 for e in log:e['final_broken']=e['id'] in broken
 return p,log,broken
