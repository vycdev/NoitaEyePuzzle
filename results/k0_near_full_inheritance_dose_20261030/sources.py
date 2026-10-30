"""Independent Python source and SHA-counter mask reconstruction from definitions."""
import hashlib,json,itertools
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
OPEN=[24,24,24,5,9,5,20,20,20]
M=(1<<32)-1
def mulberry(seed):
 x=seed&M
 def below(n):
  nonlocal x
  x=(x+0x6d2b79f5)&M;z=x;z=((z^(z>>15))*(z|1))&M;z^=(z+(((z^(z>>7))*(z|61))&M))&M
  return (((z^(z>>14))&M)*n)//(1<<32)
 return below
def sha_rng(seed):
 c=0;stream=b'';at=0
 def below(n):
  nonlocal c,stream,at
  limit=(2**32//n)*n
  while True:
   if at==len(stream):stream=hashlib.sha256(f'{seed}:{c}'.encode()).digest();c+=1;at=0
   v=int.from_bytes(stream[at:at+4],'little');at+=4
   if v<limit:return v%n
 return below
def shuffle(a,r):
 a=list(a)
 for i in range(len(a)-1,0,-1):j=r(i+1);a[i],a[j]=a[j],a[i]
 return a
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def tree(p):return [lcp(a,b) for a,b in itertools.combinations(p,2)]
def forks():
 pair=[[0]*9 for _ in range(9)];k=0
 for i in range(9):
  for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[k];k+=1
 for t in range(25):
  seen=set()
  for i in range(9):
   if i in seen:continue
   parent=[j for j in range(9) if j==i or pair[i][j]>=t];seen.update(parent);done=set();children=[]
   for a in parent:
    if a in done:continue
    g=[j for j in parent if j==a or pair[a][j]>t];done.update(g);children.append(g)
   yield t,parent,children
FORKS=list(forks())
def nat_source(t,book):
 text=book['text'];alphabet=book['alphabet'];A=len(alphabet);r=mulberry(202610292314+300000000+t*107)
 start=r(len(text)-400);base=[alphabet.index(x) for x in text[start:start+400]];p=[base[:n] for n in LENGTHS]
 for at,parent,groups in FORKS:
  if len(groups)>1:
   letters=shuffle(range(A),r)[:len(groups)]
   for g,v in zip(groups,letters):
    for j in g:p[j][at]=v
  elif len(parent)>1:
   for j in parent:p[j][at]=p[parent[0]][at]
 for i in range(9):
  for at in range(OPEN[i]+1,len(p[i])):
   if r(100)<12:
    a=r(A-1);p[i][at]=a+(a>=p[i][at])
 r=mulberry(202610290103+500000000+t*137);rr=mulberry(202610290201+700000000+t*151)
 originalL=24+r(17);s=r(len(text)-originalL);L=min(originalL,30);tokens=[alphabet.index(x) for x in text[s:s+L]];events=[]
 for i in range(9):
  if r(1000000)<600000:
   at=OPEN[i]+1+r(len(p[i])-OPEN[i]-originalL)
   if i not in (1,2):events.append((i,at))
 for body,gap in [(1,30),(2,35)]:
  lo=OPEN[body]+1;hi=len(p[body])-L-gap;at=lo+rr(hi-lo+1);events.extend([(body,at),(body,at+gap)])
 for body,at in events:p[body][at:at+L]=tokens
 assert tree(p)==PREFIX
 seed=json.dumps([271000000,'source','TB3',t],separators=(',',':'));r=mulberry(int.from_bytes(hashlib.sha256(seed.encode()).digest()[:4],'little'))
 rejections=[]
 for attempt in range(1,100001):
  out=[x[:] for x in p];edits=[]
  for at,parent,children in FORKS:
   if len(children)<=1:continue
   members=children[r(len(children))];s=r(len(text)-3+1);tok=[alphabet.index(x) for x in text[s:s+3]]
   for body in members:out[body][at+1:at+4]=tok
   edits.append((members,at+1,s,tok))
  if tree(out)==PREFIX:return out,{'structural_attempts':attempt,'rejected':rejections,'edits':edits,'base_start':start}
  rejections.append(attempt)
 raise RuntimeError('independent source cap')
def mask_order(t,i,n,namespace=653):
 blocks=[list(range(s,min(s+16,n))) for s in range(25,n,16)]
 return list(itertools.chain.from_iterable(shuffle(blocks,sha_rng(f'{namespace}:{t}:mask:{i}'))))
def audit(b,books,namespace=653):
 t=b['trial'];book=books[t%9];nat,meta=nat_source(t,book);assert nat==b['nat'],('NAT coordinates',t)
 if 'source_audit' in b:
  src=b['source_audit'];assert meta['structural_attempts']==src['structural_attempts'];assert len(meta['rejected'])==len(src['rejected_plans'])
  assert [(e['members'],e['at'],e['start'],e['tokens']) for e in src['edits']]==meta['edits']
 r=sha_rng(f'569000000:{t}:INDEP');coincident=0
 for i,(a,z) in enumerate(zip(nat,b['indep'])):
  n=len(a)-25;s=r(len(book['text'])-n+1);assert s==b['starts'][i]
  assert z==a[:25]+[book['alphabet'].index(x) for x in book['text'][s:s+n]]
  order=mask_order(t,i,len(a),namespace);assert order==b['orders'][i] and sorted(order)==list(range(25,len(a)))
  previous=set()
  for c in sorted(b['carriers'],key=lambda c:c['dose']):
   q=c['dose'];selected=set(order[:q*n//100]);assert previous<=selected and len(selected)==q*n//100;previous=selected
   assert c['pt'][i]==[a[j] if j in selected else z[j] for j in range(len(a))]
   assert c['pt'][i][:25]==a[:25]
  coincident+=sum(x==y for x,y in zip(a[25:],z[25:]))
 assert book['language']==b['language']
 return {'trial':t,'attempts':meta['structural_attempts'],'rejected':len(meta['rejected']),'nat_coordinates':sum(map(len,nat)),'endpoint_coincidences':coincident}
