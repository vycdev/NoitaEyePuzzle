"""Exact finite window CSP front end; caps never reject a puzzle design.

It backtracks over whole verbatim windows, propagates shared-source classes and
all affected window tables, and checks physical prefixes. It can supply a
certified witness/hint to the joint CP model; it never claims all-key UNSAT.
"""
from sd1151_sourcesat import *
def partial_encode(name,key,pp,lengths=L):
 if name.startswith('CK_'):
  causal=[]
  for b,row in enumerate(pp):
   if not row:break
   causal.append(row)
   if len(row)<lengths[b]:break
  return encode(name,key,causal)+[[] for _ in range(len(pp)-len(causal))]
 if not(name[:2] in ('C_','E_','P_') or name in ('QROW','TRIROW')):return M97['encode'](name,key,pp,partial=True)
 return encode(name,key,pp)

def construct(name,key,ids,seconds=20,seed=1151030000,require_full=True,leaf_limit=None):
 tick=time.monotonic();classes,neq=union_geometry();values={};domains=[];chunks=[];byroot=collections.defaultdict(set);rng=random.Random(seed);nodes=0;leaves=0;dead=collections.Counter()
 for b,row in enumerate(classes):
  t=0
  while t<len(row):
   length=W if len(row)-t>=2*W else len(row)-t;roots=row[t:t+length];words,_=windows(name,tuple(ids),length)
   words=list(words);rng.shuffle(words);index=len(chunks);chunks.append((b,t,roots));domains.append(words)
   for r in roots:byroot[r].add(index)
   t+=length
 indexes={}
 def candidates(i):
  roots=chunks[i][2];known=tuple((j,values[r]) for j,r in enumerate(roots) if r in values)
  key0=(i,tuple(j for j,v in known))
  if key0 not in indexes:
   dd=collections.defaultdict(list)
   for w in domains[i]:dd[tuple(w[j] for j,v in known)].append(w)
   indexes[key0]=dd
  return indexes[key0].get(tuple(v for j,v in known),[])
 def partial():
  pp=[]
  for row in classes:
   pr=[]
   for r in row:
    if r not in values:break
    pr.append(values[r])
   pp.append(pr)
  ct=partial_encode(name,key,pp)
  if name.startswith('CK_'):
   variant=name[3:]
   for bb,rr in enumerate(ct[:-1]):
    if not rr:continue
    # Common first source letters and a common unrotated opening dial force every primer cut to zero.
    if variant=='CT_FIRST' and rr[0]!=0:dead['forced_zero_primer']+=1;return False
    if len(rr)==L[bb]:
     required=rr[-1] if variant=='CT_LAST' else sum(rr[-4:])%83 if variant=='CT_TAIL4' else sum(rr)%83 if variant=='CT_SUM' else pp[bb][-1] if variant=='PT_LAST' else sum(pp[bb][-4:])%83 if variant=='PT_TAIL4' else sum(pp[bb])%83 if variant=='PT_SUM' else 0
     if required!=0:dead['forced_zero_primer']+=1;return False
  for row in ct:
   if any(a==b for a,b in zip(row,row[1:])):dead['no_doubles']+=1;return False
  for i,j,f in TREE:
   h=min(len(ct[i]),len(ct[j]),f)
   if ct[i][:h]!=ct[j][:h]:dead['opening_equal']+=1;return False
   if len(ct[i])>f and len(ct[j])>f and ct[i][f]==ct[j][f]:dead['fork']+=1;return False
  for t,e in enumerate(MASK):
   if len(ct[0])>t and len(ct[1])>t and (ct[0][t]==ct[1][t])!=e:dead['mask']+=1;return False
  c=collections.Counter(sum(ct,[]))
  if max(c.values(),default=0)>35:dead['max_count']+=1;return False
  return True
 order=list(range(len(chunks)));cache_fail=set()
 def visit(depth):
  nonlocal nodes,leaves
  if time.monotonic()-tick>=seconds:raise TimeoutError
  if depth==len(order):
   leaves+=1
   if leaf_limit is not None and leaves>leaf_limit:raise TimeoutError
   pt=[[values[r] for r in row] for row in classes];ct=encode(name,key,pt)
   if not validate_source(name,pt,'G_NAT',ids):dead['canonicality']+=1;return None
   ms=contract_measures(ct)
   if leaves==1:
    write(G/f'candidates/{name}_{seed}.json',dict(name=name,key=key,plaintext=pt,ciphertext=ct,metrics=ms,grammar='G_NAT',book_ids=ids))
   if not all(checks(ms).values()):
    dead.update(k for k,v in checks(ms).items() if not v);return None
   prov=[]
   for b,t,roots in chunks:
    w=tuple(values[r] for r in roots);bid,pos=windows(name,tuple(ids),len(roots))[1][w];prov.append(dict(body=b,start=t,length=len(roots),book=bid,offset=pos))
   return dict(name=name,key=key,plaintext=pt,ciphertext=ct,grammar='G_NAT',windows=prov,metrics=ms,checks=checks(ms),expanded_characters=sum(len(M97['lexicon'](name)[a]) for row in pt for a in row) if name.startswith('N_') else sum(map(len,pt)))
  i=order[depth];roots=chunks[i][2];cs=candidates(i)
  # Complete window order is seeded once; backtracking is exhaustive within its cap.
  for w in cs:
   if time.monotonic()-tick>=seconds:raise TimeoutError
   local={};good=True
   for r,a in zip(roots,w):
    if r in values:
     if values[r]!=a:good=False;break
    elif r in local and local[r]!=a:good=False;break
    else:local[r]=a
   if not good:continue
   values.update(local);nodes+=1
   if any(a in values and b in values and values[a]==values[b] for a,b in neq):good=False;dead['source_neq']+=1
   if good:
    affected=set().union(*(byroot[r] for r in local)) if local else set()
    if any(not candidates(j) for j in affected):good=False;dead['window_forward']+=1
   if good:good=partial()
   result=visit(depth+1) if good else None
   for r in local:del values[r]
   if result is not None:return result
  return None
 status='EXHAUSTED_FIXED_KEY_GRAMMAR'
 try:result=visit(0)
 except TimeoutError:result=None;status='CAP'
 return result,dict(status='WITNESS' if result else status,seconds=time.monotonic()-tick,nodes=nodes,leaves=leaves,prunes=dict(dead),fixed_key=True,seed=seed,grammar='G_NAT',book_ids=ids,qualification='Exhaustion here concerns one supplied key only; never a whole-design rejection.')
def main():
 training();clock('backtrack_development_before');rows=[]
 ids=[book_pool()[0]]
 for name in ('QROW','TRIROW','P_ECHO','T_LINEAR','H_CYCLE'):
  key=[1,0,0,0] if name in ('QROW','TRIROW') else draw(name,1151030000)
  z,r=construct(name,key,ids,seconds=30);print(name,r,flush=True)
  if z:
   path=G/f'witnesses/{name}_G_NAT.json';write(path,z);r['artifact']=pin(path)
  rows.append(dict(id=name,**r));write(R/'CONSTRUCTOR_DEVELOPMENT1151.json',dict(rows=rows))
 clock('backtrack_development_complete')
if __name__=='__main__':main()
