from core752 import *
from scipy.stats import mannwhitneyu
PAIRS=list(itertools.combinations(range(9),2));MAPN={p for e in ES for p in e};OPENN={OFF[i]+t for i in range(9) for t in range(OPEN[i])}

def seed(*tags):return random.Random(int.from_bytes(hashlib.sha256(json.dumps([752000000,*tags],separators=(',',':')).encode()).digest()[:8],'little'))
def relocate(sites,family,rng):
 out=[]
 for i,j in PAIRS:
  times=[t for a,b,t in sites if (a,b)==(i,j)]
  if not times:continue
  f=fork(i,j);last=min(L[i],L[j]);eligible=list(range(f+1,last))
  if family=='SHIFT':
   shift=rng.randrange(len(eligible));out.extend((i,j,f+1+(t-f-1+shift)%len(eligible)) for t in times)
  else:
   for a,b in BINS+[(65,1027)]:
    n=sum(a<=t-f<=b for t in times);clocks=list(range(f+a,min(last,f+b+1)));out.extend((i,j,t) for t in rng.sample(clocks,n))
 out=sorted(out);assert len(out)==len(set(out))==len(sites)
 if family=='BIN':assert site_counts(out)==site_counts(sites)
 return out

def site_counts(sites):return dict(collections.Counter(f'{i}:{j}:{next(k for k,(a,b) in enumerate(BINS+[(65,1027)]) if a<=t-fork(i,j)<=b)}' for i,j,t in sites))

def closure_stats(sites,es=ES,detail=False):
 base=graph(es,True);classes=[g for g in base.groups() if len(g)>1 and not any(p in OPENN for p in g)];u=graph(es+[Geo.siteedge(h) for h in sites],True)
 by=collections.defaultdict(list)
 for ix,g in enumerate(classes):by[u.root(g[0])].append(ix)
 joins=[v for v in by.values() if len(v)>1];merged=sum(map(len,joins));rankloss=sum(len(v)-1 for v in joins)
 groups=u.groups();nonopening=[g for g in groups if not any(p in OPENN for p in g)];near=[]
 for i,n in enumerate(L):
  for t in range(n):
   for d in (1,2):
    if t+d<n and u.root(OFF[i]+t)==u.root(OFF[i]+t+d):near.append([i,t,t+d])
 conflicts=Geo.conflicts(u);sides=[0]*3
 for i,j,t in sites:sides[int(OFF[i]+t in MAPN)+int(OFF[j]+t in MAPN)]+=1
 z=dict(MERGES=merged,merge_rank_loss=rankloss,map_sides=sides,largest_nonopening=max(map(len,nonopening),default=1),near_count=len(near),fork_conflicts=len(conflicts))
 if detail:z.update(near=near,conflicts=conflicts,class_histogram=dict(collections.Counter(map(len,nonopening))),merged_original_classes=joins)
 return z

def primary(sites,es):
 # Fast power-only specialization, same baseline and MERGES definition.
 base=graph(es,True);classes=[g for g in base.groups() if len(g)>1 and not any(p in OPENN for p in g)];u=graph(es+[Geo.siteedge(h) for h in sites],True);c=collections.Counter(u.root(g[0]) for g in classes);return sum(v for v in c.values() if v>1)
def scope(sites,group):
 return [h for h in sites if group=='all' or (group=='E1W1' and tuple(h[:2])==(0,1)) or (group=='E4E5' and tuple(h[:2])==(6,8)) or (group=='rest' and tuple(h[:2]) not in ((0,1),(6,8)))]
def midp(v,t):
 lo=sum(x<t for x in v);eq=sum(x==t for x in v);hi=len(v)-lo-eq
 return dict(observed=t,less=lo,equal=eq,greater=hi,n=len(v),p=min(1.,2*min((lo+.5*eq)/len(v),(hi+.5*eq)/len(v))),direction='high' if lo>hi else 'low' if hi>lo else 'central',null_median=statistics.median(v),null_central95=qs(v),resolution=1/len(v))
def own_sites(p):return [(i,j,t) for i,j in PAIRS for t in range(fork(i,j)+1,min(L[i],L[j],fork(i,j)+65)) if p['S'][i][t]==p['S'][j][t]]
def power_check():
 clock('stage1_power_before');rows=[]
 for label,path,accept in [('prose',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl',lambda p:p['id']=='K0' and not p['control']),('R0',O/'generated/main/packets.jsonl',lambda p:p['id']=='R0__K0' and not p['control'])]:
  stored_path=path.with_name('rows.jsonl');wanted=[]
  for p in stream(path):
   if accept(p):wanted.append(p)
   if len(wanted)==64:break
  ids={(p['trial'],p['id']) for p in wanted};stored={}
  for r in stream(stored_path):
   if (r['trial'],r['id']) in ids:stored[r['trial'],r['id']]=r
   if len(stored)==64:break
  assert len(wanted)==len(stored)==64
  for p in wanted:
   # Detection windows are saved; independently recount R/J/M before percentile.
   sh=shape(edges(p['H']));r=stored[p['trial'],p['id']]
   assert [sh[k] for k in ('R','J','M')]==[r[k] for k in ('R','J','M')]
   ss=own_sites(p);es=edges(p['H']);value=primary(ss,es);null=[primary(relocate(ss,'BIN',seed('power',label,p['trial'],z)),es) for z in range(200)]
   pct=(sum(x<value for x in null)+.5*sum(x==value for x in null))/len(null)
   rows.append(dict(group=label,trial=p['trial'],sites=len(ss),MERGES=value,percentile=pct))
  print(json.dumps(dict(power_group=label,complete=64)),flush=True)
 p=float(mannwhitneyu([r['percentile'] for r in rows if r['group']=='prose'],[r['percentile'] for r in rows if r['group']=='R0'],alternative='two-sided').pvalue)
 z=dict(label='STAT_POWER_OK' if p<.01 else 'STAT_WEAK',p=p,rows=rows,null_draws_per_block=200,stored_RJM_equal=128,own_detected_maps=True);save('SITE_POWER.json',z);clock('stage1_power_checkpoint');return z

def site_stage():
 clock('stage1_before');t0=time.monotonic();assert load(P/'STAGE0_CHECKPOINT.json')['status']=='PASS';assert load(P/'SITE_NULL_FREEZE.json')['protocol_sha256']==sha(P/'PROTOCOL.json')
 power=power_check() # No Eye value compared before this completes.
 sites=load(O/'SITES.json')['surviving'];nulls={};observed={}
 for group in ('all','E1W1','E4E5','rest'):
  for reduced in (False,True):
   ss=scope(sites,group);ss=[h for h in ss if not reduced or h[2]-fork(h[0],h[1])<=32];key=group+('/no33_64' if reduced else '/full');observed[key]=closure_stats(ss,detail=True)
   for family in ('BIN','SHIFT'):
    vals=[]
    for z in range(10000):vals.append(closure_stats(relocate(ss,family,seed('sites',group,reduced,family,z))))
    d={}
    for f in ('MERGES','merge_rank_loss','largest_nonopening','near_count','fork_conflicts'):d[f]=midp([v[f] for v in vals],observed[key][f])
    d['map_sides']=[midp([v['map_sides'][i] for v in vals],observed[key]['map_sides'][i]) for i in range(3)];nulls[key+'/'+family]=d
    with (G/('sites_'+group+'_'+str(int(reduced))+'_'+family+'.jsonl')).open('w') as f:
     for v in vals:f.write(json.dumps(v,separators=(',',':'))+'\n')
   print(json.dumps(dict(scope=key,observed=observed[key]['MERGES'],BIN=nulls[key+'/BIN']['MERGES']['p'],SHIFT=nulls[key+'/SHIFT']['MERGES']['p'])),flush=True)
 # Explain every near equality using a deterministic minimal path through map/opening/site edges.
 adj=collections.defaultdict(list)
 for a,b in ES:adj[a].append((b,None));adj[b].append((a,None))
 for i,j in PAIRS:
  for t in range(fork(i,j)):
   a,b=OFF[i]+t,OFF[j]+t;adj[a].append((b,None));adj[b].append((a,None))
 for h in sites:
  a,b=Geo.siteedge(h);adj[a].append((b,h));adj[b].append((a,h))
 near=[];without={tuple(h) for h in observed['all/no33_64']['near']}
 for i,a,b in observed['all/full']['near']:
  start,end=OFF[i]+a,OFF[i]+b;q=collections.deque([start]);prev={start:None}
  while end not in prev:
   x=q.popleft()
   for y,h in adj[x]:
    if y not in prev:prev[y]=(x,h);q.append(y)
  x=end;uses=[]
  while prev[x] is not None:
   x,h=prev[x]
   if h is not None:uses.append(dict(site=h,pair=NAMES[h[0]]+'/'+NAMES[h[1]],lag=h[2]-fork(h[0],h[1])))
  near.append(dict(equality=[i,a,b],body=NAMES[i],site_path=uses,disappears_without33_64=(i,a,b) not in without))
 label='STAT_WEAK' if power['label']=='STAT_WEAK' else 'SITES_SPECIAL' if all(nulls['all/full/'+f]['MERGES']['p']<.01 for f in ('BIN','SHIFT')) else 'SITES_ORDINARY'
 save('SITE_STRUCTURE.json',dict(label=label,power=power['label'],power_p=power['p'],observed=observed,nulls=nulls,near_explanations=near,chance83=dict(opportunities=[144,144,288,576,1152],expected=[v/83 for v in [144,144,288,576,1152]],sum=2304/83),plaintext_tie_claim='None: sites are ciphertext receipt equalities; power only establishes sensitivity of this chosen statistic.'))
 save('STAGE1_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit=1800,label=label));clock('stage1_checkpoint')
if __name__=='__main__':site_stage()
