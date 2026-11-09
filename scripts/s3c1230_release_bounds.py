"""Constructive lower bounds for target releases in the exact host image closure.

An image-closure upper witness is explicitly not a complete state-path encoder
witness. Its lower bound applies to the full host. No plaintext is decoded.
"""
from s3c1230_release import *
from s3c1230_root import letter_masks,matching,keyroot,FULL
@lru_cache(maxsize=20000)
def relation(i,r,k,cell1,cell2,flip):
 a=letter_masks(i,r,k,*cell1);b=letter_masks(i,r,k,*cell2)
 if flip:a,b=b,a
 rows=[0]*83
 for xx,yy in zip(a,b):
  while xx:
   bit=xx&-xx;xx-=bit;x=bit.bit_length()-1;rows[x]=yy&~bit
 return tuple(rows)
def keybounds(d,k,ct):
 rr,dom=keyroot(d,k,ct)
 if rr['status']=='REJECTS':return dict(key=k,base_infeasible=True,proof=rr,pools={p:dict(infeasible=True,lower=None,upper=None)for p in POOLS})
 pairs=collections.defaultdict(list);selfs=collections.defaultdict(list)
 for j,e in enumerate(PROV):
  c,v=e['source'],e['target'];g,h=ct[c[0]][c[1]],ct[v[0]][v[1]]
  if g==h:
   a=letter_masks(d['index'],d['transport_round'],k,*c);b=letter_masks(d['index'],d['transport_round'],k,*v);mask=0
   for x,y in zip(a,b):mask|=x&y
   selfs[g].append((j,mask));continue
  flip=g>h;p=tuple(sorted((g,h)));row=relation(d['index'],d['transport_round'],k,tuple(c),tuple(v),flip);pairs[p].append((j,row))
 cores=[]
 def record(ids,glyphs):
  targets=sorted({tuple(PROV[j]['target'])for j in ids if PROV[j]['kind']=='copy'});cores.append(dict(edges=list(ids),glyphs=list(glyphs),targets=targets))
 for g,items in selfs.items():
  for ids in [(a,)for a in items]+list(itertools.combinations(items,2)):
   mask=dom[g]
   for j,m in ids:mask&=m
   if not mask:record([j for j,m in ids],[g])
  mask=dom[g]
  for j,m in items:mask&=m
  if not mask:record([j for j,m in items],[g])
 for (g,h),items in pairs.items():
  groups=[(a,)for a in items]+list(itertools.combinations(items,2))
  if len(items)>2:groups.append(tuple(items))
  for group in groups:
   rows=list(group[0][1])
   for j,r in group[1:]:rows=[x&y for x,y in zip(rows,r)]
   bits=dom[g];possible=False
   while bits:
    bit=bits&-bits;bits-=bit;x=bit.bit_length()-1
    if rows[x]&dom[h]:possible=True;break
   if not possible:record([j for j,r in group],[g,h])
 # Every selected core is a literal finite contradiction. Disjoint target
 # supports require distinct released cells, independent of any optimizer.
 mm,bad=matching(dom);assert mm is not None;used=set(mm.values());free=iter(sorted(set(range(83))-used));inv=[mm[g]if g in mm else next(free)for g in range(83)];sigma=[inv.index(x)for x in range(83)]
 al=[]
 for b,row in enumerate(ct):
  aa=[]
  for t,g in enumerate(row):
   z=atlas_for(d,k,b,t).index(inv[g]);a=z//3 if d['index']%2==0 else z%27;assert a<27;aa.append(a)
  al.append(aa)
 noncopy_ok=all(al[e['source'][0]][e['source'][1]]==al[e['target'][0]][e['target'][1]]for e in PROV if e['kind']!='copy');V={tuple(e['target'])for e in PROV if e['kind']=='copy'and al[e['source'][0]][e['source'][1]]!=al[e['target'][0]][e['target'][1]]}
 pools={}
 for name,pool in POOLS.items():
  allowed=set(pool);choices=[];impossible=None
  for c in cores:
   support=set(map(tuple,c['targets']))&allowed
   if not support:impossible=c;break
   choices.append((support,c))
  if impossible:pools[name]=dict(infeasible=True,lower=None,upper=None,permanent_core=impossible);continue
  chosen=[];occupied=set()
  for support,c in sorted(choices,key=lambda x:(len(x[0]),sorted(x[0]))):
   if not(support&occupied):chosen.append(c|dict(allowed_support=sorted(support)));occupied|=support
  assert all(set(map(tuple,a['allowed_support'])).isdisjoint(set(map(tuple,b['allowed_support'])))for a,b in itertools.combinations(chosen,2))
  upper=len(V)if noncopy_ok and V<=allowed else None
  pools[name]=dict(infeasible=False,lower=len(chosen),upper=upper,disjoint_cores=chosen,closure_witness=dict(key=k,sigma=sigma,V=sorted(V),all_original_retained_equalities_replayed=True,complete_encoder_witness=False)if upper is not None else None)
 return dict(key=k,pools=pools,core_count=len(cores))
def bound(d,ct):
 tick=time.monotonic();keys=[keybounds(d,k,ct)for k in d['orientation_keys']];summary={}
 for pool in POOLS:
  rows=[k['pools'][pool]for k in keys if not k['pools'][pool]['infeasible']]
  if not rows:summary[pool]=dict(status='INFEASIBLE_IMAGE_CLOSURE',lower=None,upper=None)
  else:
   lb=min(x['lower']for x in rows);uppers=[x['upper']for x in rows if x['upper']is not None];ub=min(uppers)if uppers else None;summary[pool]=dict(status='CERTIFIED_NO_0_TO_4_RELEASES'if lb>=5 else'BOUNDED',lower=lb,upper=ub,exact=lb==ub if ub is not None else False,scope='Exact necessary image/equality closure; lower applies tofullencoder, upper isonly a legalclosurewitness.')
 return dict(summary=summary,keys=keys,seconds=time.monotonic()-tick)
def batch(spec,out,cap):
 tick=time.monotonic();rows=[]
 for d in spec['hosts']:
  for label,ct in spec['packets']:
   if time.monotonic()-tick>=cap:write(out,dict(status='CAPPED',rows=rows,seconds=time.monotonic()-tick));return
   clock('release_bound:'+d['name']+':'+label,True);b=bound(d,ct);p=G/'outputs'/('bound_'+d['name']+'_'+label+'.json');write(p,b);rows.append(dict(name=d['name'],index=d['index'],round=d['transport_round'],packet=label,summary=b['summary'],seconds=b['seconds'],proof=pin(p)));write(out,dict(status='RUNNING',rows=rows,seconds=time.monotonic()-tick));print('BOUND',d['name'],label,b['summary'],flush=True)
  relation.cache_clear();letter_masks.cache_clear();body_atlases.cache_clear();atlas.cache_clear()
 write(out,dict(status='COMPLETE',rows=rows,seconds=time.monotonic()-tick))
if __name__=='__main__':batch(read(sys.argv[1]),sys.argv[2],float(sys.argv[3]))
