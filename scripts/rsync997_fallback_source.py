"""Fallback source: two letter edits24/32 with spaces27/35; copied phrases
begin after a space and include6 preceding letters. Same933 prefix tree and
relocated18-pair topology. This is a frozen synthetic source prior, not an Eye
plaintext claim. A32-attempt feasibility bound inspects only public prose.
"""
from rsync997_common import *
GROUPS997=[([0,1,2],[53,56,59]),([0,1,2],[74,77,80]),([3,4,5,6,7],[52,55,58,61,64]),([3,8],[77,85]),([5,8],[99,50])]
CACHE={}
def packet(alpha,bid,seed):
 if(alpha,bid)not in CACHE:CACHE[alpha,bid]=(G/'books'/f'{alpha}_{bid}.txt').read_text()
 text=CACHE[alpha,bid];rng=random.Random(seed);pt=[[None]*n for n in L];windows=[];edits=[]
 def window(n,required=None,exclude=()):
  required=required or{}
  if required:
   groups=[];start=None;part=''
   for j in sorted(required):
    if start is None or j!=start+len(part):
     if start is not None:groups.append((start,part))
     start=j;part=required[j]
    else:part+=required[j]
   groups.append((start,part));at,anchor=max(groups,key=lambda x:len(x[1]));sites=[]
   for match in re.finditer('(?='+re.escape(anchor)+')',text):
    off=match.start()-at
    if 0<=off<len(text)-n and all(text[off+j]==c for j,c in required.items())and text[off]not in exclude:sites.append(off)
   assert sites,('CONDITIONED_SOURCE_EMPTY',bid,alpha,n,required)
   off=rng.choice(sites)
  else:
   sites=[]
   for _ in range(10000):
    off=rng.randrange(len(text)-n)
    if text[off]not in exclude:break
   else:raise RuntimeError('FORK_WINDOW_EXHAUSTED')
  return text[off:off+n],dict(book=bid,alphabet=alpha,offset=off,length=n)
 def put(b,s,part,w):
  for j,c in enumerate(part):assert pt[b][s+j]in(None,c),('OVERLAP',b,s,j);pt[b][s+j]=c
  windows.append(dict(body=b,start=s,**w))
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids,end,children=[node],min(L[node],OPEN[node]+1),[]
  else:ids,end,children=node
  part,w=window(end-start,exclude=(*exclude,' ')if ids in[[0],[1],[2]]else exclude)
  for b in ids:put(b,start,part,w)
  used=[]
  for child in children:used.append(grow(child,end,used))
  return part[0]
 grow(TOPO,0)
 # Leave the three distinct source fork letters at24. Share a prose continuation
 # through48, changing just W1[32]. Edits are explicit synthetic substitutions.
 part,w=window(24,{2:' ',10:' '});assert part[7]!=' ','VARIABLE_IS_SPACE'
 for b in [0,1,2]:put(b,25,part,w)
 old=pt[1][32];new=rng.choice([c for c in ALPH[alpha]if c!=old and c!=' ']);pt[1][32]=new
 edits.append(dict(body=1,position=32,old=old,new=new,reason='Frozen synthetic single-letter variable form'))
 pairs=[];contexts=[]
 for gi in[0,1,2,4,3]:
  bodies,starts=GROUPS997[gi];required={}
  for b,s in zip(bodies,starts):
   for j,c in enumerate(pt[b][s-6:s+24]):
    if c is not None:assert j not in required or required[j]==c;required[j]=c
  required[5]=' '
  if gi==0:required[26]=' '
  part,w=window(30,required)
  for b,s in zip(bodies,starts):put(b,s-6,part,w)
  for i,b in enumerate(bodies):
   for j in range(i+1,len(bodies)):
    pairs.append([b,starts[i],bodies[j],starts[j],24]);contexts.append([b,starts[i]-6,bodies[j],starts[j]-6,30])
 for b,row in enumerate(pt):
  j=0
  while j<L[b]:
   if row[j]is not None:j+=1;continue
   start=j
   while j<L[b]and row[j]is None:j+=1
   part,w=window(j-start);put(b,start,part,w)
 out=[''.join(row)for row in pt];code=[[ALPH[alpha].index(c)for c in row]for row in out];validate_framing(code)
 assert[a!=b for a,b in zip(code[0][:49],code[1][:49])]==[t in[24,32]for t in range(49)]
 for b,s,c,t,n in contexts:assert code[b][s:s+n]==code[c][t:t+n]
 assert len(pairs)==18
 return dict(plaintext=code,text=out,pairs=pairs,contexts=contexts,windows=windows,edits=edits,seed=seed,book=bid,alphabet=alpha,conditioned_preceding=6,copy_coordinates_changed_from996=True)
def prepare(alpha,bid,seed):
 errors=[]
 for attempt in range(32):
  try:
   z=packet(alpha,bid,seed+1000*attempt);z.update(requested_seed=seed,construction_attempt=attempt,source_only_failures=errors);return z
  except AssertionError as e:errors.append(str(e))
 raise RuntimeError(('SOURCE_CONDITIONING_EMPTY',alpha,bid,seed,errors))
