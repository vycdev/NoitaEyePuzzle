"""Certified witness stratum for local-coordinate subkeys, never an exclusion."""
from sd1151_sourcesat import *
from sd1151_reference import verify
def subkey(name):
 if name.startswith('CK_'):
  v=name[3:]
  if v in ('ROTATE_LENGTH','PT_REPLAY','CT_REPLAY_ONE'):return [13]*49
  if v in ('CT_FIRST','CT_LAST'):
   rng=random.Random(1151079910);key=[rng.randrange(83) for _ in range(49)];B=PD['bank'](0)
   if v=='CT_FIRST':key[0]=(-B[26])%83
   else:
    for b in range(8):
     phase=(L[b]-1-[54,57,60,50,52,54,56,58,60][b])%49;raw=PD['chart'](b).index(0);key[phase]=(raw-B[26])%83
   return key
  return None
 if name.startswith('CA_'):return dict(state=[79]*82) if name=='CA_REV' else dict(state=[0]*83)
 if name=='F2':return dict(tables=[[0]*83,[41]*83])
 if name=='F_WIDE':return dict(tables=[[41]*6889 for _ in range(2)])
 if name=='F3':return dict(tables=[list(range(83)),[(-x)%83 for x in range(83)],list(range(83))])
 if name.startswith('N_'):return dict(sigma=list(range(83)))
 return None
def free_local(name,seconds=20,seed=1151060000,node_cap=None,outfile=None):
 tick=time.monotonic();key=subkey(name);assert key is not None;classes,neq=union_geometry();off=list(itertools.accumulate([0]+L));flatclasses=sum(classes,[]);roots=sorted(set(flatclasses));loc=collections.defaultdict(list)
 for i,r in enumerate(flatclasses):loc[r].append(i)
 rng=random.Random(seed);alphabet=list(range(27,83)) if name.startswith('N_') else list(range(27));values={r:rng.choice(alphabet) for r in roots};neigh=collections.defaultdict(set)
 for a,b in neq:neigh[a].add(b);neigh[b].add(a)
 for r in roots:
  forbid={values[q] for q in neigh[r]};values[r]=rng.choice([a for a in alphabet if a not in forbid])
 emissions={}
 for b,n in enumerate(L):
  for t in range(n):
   def raw(a):
    if name=='F3':return (-a)%83 if t%2==0 and t+1<n else a
    if name=='F2':return (a+41)%83 if t%2==1 and t<len(range(n//2*2)) else a
    if name=='F_WIDE':return (a+41)%83 if t%2==1 and t<n//4*4 else a
    if name=='CA_REV':return (a+79)%83
    return a
   emissions[off[b]+t]=[M97['chart'](b)[raw(a)] if t>=49 else raw(a) for a in range(83 if name.startswith('N_') else 27)]
 ct=[emissions[i][values[r]] for i,r in enumerate(flatclasses)];counts=collections.Counter(ct);pairs=[(off[b]+t,off[b]+t+1) for b,n in enumerate(L) for t in range(n-1)];adj=collections.defaultdict(set)
 for j,(x,y) in enumerate(pairs):adj[flatclasses[x]].add(j);adj[flatclasses[y]].add(j)
 doubles=sum(ct[x]==ct[y] for x,y in pairs);nodes=0;checked=0;best=None
 def energy():return sum(counts[g]**2 for g in range(83))+500*doubles+1000*sum(counts[g]==0 for g in range(83))+100*sum(max(0,counts[g]-35)**2 for g in range(83))
 score=energy()
 while time.monotonic()-tick<seconds and (node_cap is None or nodes<node_cap):
  nodes+=1;r=rng.choice(roots);old=values[r];a=rng.choice(alphabet)
  if a==old or any(values[q]==a for q in neigh[r]):continue
  before=sum(ct[pairs[j][0]]==ct[pairs[j][1]] for j in adj[r]);oldcells=[ct[i] for i in loc[r]]
  for i in loc[r]:counts[ct[i]]-=1;ct[i]=emissions[i][a];counts[ct[i]]+=1
  after=sum(ct[pairs[j][0]]==ct[pairs[j][1]] for j in adj[r]);doubles+=after-before;new=energy();temp=max(.5,8*(1-min(1,nodes/10000)))
  if new<=score or rng.random()<math.exp(min(0,(score-new)/temp)):values[r]=a;score=new
  else:
   for i,g in zip(loc[r],oldcells):counts[ct[i]]-=1;ct[i]=g;counts[g]+=1
   doubles+=before-after
  if nodes%100==0 and doubles==0 and len([g for g in counts if counts[g]])==83 and max(counts.values())<=35 and 83*sum(v*v for v in counts.values())<=1027*(1027+180):
   pt=[[values[r] for r in row] for row in classes];cy=encode(name,key,pt);assert sum(cy,[])==ct
   if not validate_source(name,pt,'G_FREE',[]):continue
   checked+=1;ms=contract_measures(cy)
   if all(checks(ms).values()):
    z=dict(name=name,key=key,plaintext=pt,ciphertext=cy,grammar='G_FREE',windows=[],metrics=ms,checks=checks(ms));verify(z);p=Path(outfile) if outfile else G/f'witnesses/{name}_G_FREE.json';write(p,z)
    return dict(verdict='WITNESS',grammar='G_FREE',seconds=time.monotonic()-tick,nodes=nodes,checked=checked,artifact=pin(p),subkey='Legal explicit local-coordinate subspace; witness only.')
 return dict(verdict='CAP',grammar='G_FREE',seconds=time.monotonic()-tick,nodes=nodes,checked=checked,scope='Heuristic witness stratum only; no exclusion.',final_doubles=doubles,final_missing=sum(counts[g]==0 for g in range(83)),final_pearson=83/1027*sum(v*v for v in counts.values())-1027)
def free_random(name,seconds=10,seed=1151061000):
 tick=time.monotonic();classes,neq=union_geometry();roots=sorted(set(sum(classes,[])));neigh=collections.defaultdict(set)
 for a,b in neq:neigh[a].add(b);neigh[b].add(a)
 is_token=name.startswith('N_');alphabet=list(range(27,83)) if is_token else list(range(27));rng=random.Random(seed);trials=0
 if is_token:
  for row in classes:
   for a,b in zip(row,row[1:]):
    if a!=b:neigh[a].add(b);neigh[b].add(a)
 while time.monotonic()-tick<seconds:
  trials+=1;values={}
  for r in sorted(roots,key=lambda r:-len(neigh[r])):
   forbid={values[q] for q in neigh[r] if q in values};values[r]=rng.choice([a for a in alphabet if a not in forbid])
  if name in ('H_CYCLE','B_ADDRESS','H_IID'):
   good=True
   for t in (24,32):
    vals=[values[r] for r in classes[0][t:t+4]];perms=[p for p in itertools.permutations(vals) if all(a!=b for a,b in zip(vals,p))]
    if not perms:good=False;break
    for r,a in zip(classes[1][t:t+4],rng.choice(perms)):values[r]=a
   if not good or any(values[a]==values[b] for a,b in neq):continue
  pt=[[values[r] for r in row] for row in classes];key=draw(name,seed+trials)
  if is_token or name=='H_CYCLE':key['sigma']=list(range(83))
  if name=='H_IID':
   key['sigma']=list(range(83));key['tape']=[]
   for row in pt:
    c=[0]*27
    for a in row:key['tape'].append(c[a]);c[a]=(c[a]+1)%(4 if a<2 else 3)
  ct=encode(name,key,pt)
  if any(a==b for row in ct for a,b in zip(row,row[1:])):continue
  if not validate_source(name,pt,'G_FREE',[]):continue
  ms=contract_measures(ct)
  if all(checks(ms).values()):
   z=dict(name=name,key=key,plaintext=pt,ciphertext=ct,grammar='G_FREE',windows=[],metrics=ms,checks=checks(ms));verify(z);p=G/f'witnesses/{name}_G_FREE.json';write(p,z);return dict(verdict='WITNESS',grammar='G_FREE',seconds=time.monotonic()-tick,trials=trials,artifact=pin(p))
 return dict(verdict='CAP',grammar='G_FREE',seconds=time.monotonic()-tick,trials=trials,scope='Witness front end only; no exclusion.')

def main():
 clock('free_local_development_before');rows=[]
 for name in ('F3','F2','N_WORD','N_BIGRAM'):
  r=free_local(name,seconds=15);rows.append(dict(id=name,**r));print('FREE_LOCAL',name,r,flush=True)
 write(R/'FREE_LOCAL_DEVELOPMENT1151.json',dict(rows=rows))
 clock('free_local_development_complete')
if __name__=='__main__':main()
