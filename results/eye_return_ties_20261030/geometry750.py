from common750 import *
I=load(OLD/'INPUT.json');ES=[tuple(e) for e in I['edges']];MAPN={p for e in ES for p in e};PAIRS=list(itertools.combinations(range(9),2));BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)];DIALS=[0,1,2,4,8,16]
def siteedge(h):
 i,j,t=h;return OFF[i]+t,OFF[j]+t
def conflicts(u):return [[i,j,fork(i,j)] for i,j in PAIRS if u.root(OFF[i]+fork(i,j))==u.root(OFF[j]+fork(i,j))]
def union(sites):return graph(ES+[siteedge(h) for h in sites],True)
def equalwindows(u,minimum=24,sameclock=False):
 out=[]
 for i,j in PAIRS:
  for d in ([0] if sameclock else range(1-L[i],L[j])):
   a=(fork(i,j)+1 if sameclock else max(OPEN[i],OPEN[j]-d,0,-d));b=min(L[i],L[j]-d);start=None
   for t in range(a,b+1):
    hit=t<b and u.root(OFF[i]+t)==u.root(OFF[j]+t+d)
    if hit and start is None:start=t
    elif not hit and start is not None:
     if t-start>=minimum:out.append(dict(i=i,j=j,start=start,other_start=start+d,offset=d,length=t-start,end=t,other_end=t+d))
     start=None
 return out
def plan(w,placement='SITES',base=None):
 base=base if base is not None else [tuple(x) for x in load(P/'SITES.json')['surviving']]
 if w=='R0':return dict(w='R0',placement=placement,sites=[],wanted=0,realized=0,inside32=0,lost=[],lost_fraction=0,status='FEASIBLE',conflicts=[])
 wanted=sorted({(i,j,u) for i,j,t in base for u in range(max(fork(i,j)+1,t-w),min(L[i],L[j],t+w+1))})
 if placement=='PERMUTED':
  wanted=[tuple(h) for h in plan(w,'SITES',base)['sites']]
  out=[];unplaced=[]
  for i,j in PAIRS:
   for a,b in [*BINS,(65,1027)]:
    target=[h for h in wanted if h[:2]==(i,j) and a<=h[2]-fork(i,j)<=b];n=len(target)
    clocks=list(range(fork(i,j)+a,min(L[i],L[j],fork(i,j)+b+1)))
    shift=max(1,len(clocks)//2)
    mapping={t:clocks[(z+shift)%len(clocks)] for z,t in enumerate(clocks)}
    out.extend((i,j,mapping[h[2]]) for h in target)
  wanted=sorted(out)
 else:unplaced=[]
 selected=[];lost=[];u=union([])
 order=([h for h in base if h in wanted]+[h for h in wanted if h not in base]) if placement=='SITES' else wanted
 for h in order:
  v=union(selected+[h]);why='CONFLICT' if conflicts(v) else 'RUN24' if equalwindows(v,24,True) else None
  if why:lost.append(dict(site=h,reason=why));continue
  selected.append(h);u=v
 frac=(len(lost)+len(unplaced))/(len(wanted)+len(unplaced)) if wanted or unplaced else 0
 return dict(w=w,placement=placement,sites=selected,wanted=len(wanted)+len(unplaced),realized=len(selected),inside32=sum(t-fork(i,j)<=32 for i,j,t in selected),lost=lost,permuted_unplaced=unplaced,lost_fraction=frac,status='INFEASIBLE_CLOSURE' if frac>.2 else 'FEASIBLE',conflicts=conflicts(u),class_histogram=dict(collections.Counter(len(g) for g in u.groups())),sameclock24=equalwindows(u,24,True))
def main():
 clock('stage1_sites_before')
 receipt=ROOT/'results/eye_occupancy_rise_jackknife_20261030/COUNTS.json';r=load(receipt)['none']['pairs'];sites=sorted((h['i'],h['j'],h['divergence']+k) for h in r for k in h['return_lags'] if k<=64)
 bins=[sum(a<=t-fork(i,j)<=b for i,j,t in sites) for a,b in BINS];assert bins==[4,11,17,34,17],bins
 counts=[sum(t-fork(i,j)<=32 for ii,jj,t in sites if (ii,jj)==(i,j)) for i,j in PAIRS];assert [counts[0],counts[34],sum(counts)-counts[0]-counts[34]]==[18,11,37]
 baseu=union([]);per=[]
 for h in sites:
  i,j,t=h;v=union([h]);per.append(dict(site=h,lag=t-fork(i,j),map_sides=int(OFF[i]+t in MAPN)+int(OFF[j]+t in MAPN),individual_conflicts=conflicts(v)))
 removed=[]
 if conflicts(union(sites)):
  # Exact minimum deletion, cardinality then lexicographic removed tuple.
  for n in range(1,len(sites)+1):
   for ix in itertools.combinations(range(len(sites)),n):
    keep=[h for z,h in enumerate(sites) if z not in ix]
    if not conflicts(union(keep)):removed=list(ix);break
   if removed:break
 surviving=[h for z,h in enumerate(sites) if z not in removed];u=union(surviving);before=equalwindows(baseu);after=equalwindows(u)
 def implied(h):return not any((h['i'],h['j'],h['offset'])==(p['i'],p['j'],p['offset']) and p['start']<=h['start'] and p['end']>=h['end'] for p in before)
 new=[h for h in after if implied(h)];near=[]
 for i,n in enumerate(L):
  for t in range(n):
   for d in (1,2):
    if t+d<n and u.root(OFF[i]+t)==u.root(OFF[i]+t+d):near.append([i,t,t+d])
 mask=[(0,1,t) for t in [*range(28,32),*range(36,49)]]
 save('SITES.json',dict(status='PASS',source=pin(receipt),raw_Eye_reads=0,all_sites=sites,bins=bins,counts32_E1W1_E4E5_rest=[18,11,37],per_site=per,minimum_deletion_rule='increasing cardinality, lexicographic removed site tuple',removed_indices=removed,removed=[sites[i] for i in removed],surviving=surviving,full_E1W1_mask_survives=all(h in surviving for h in mask),E1W1_mask_map_sides=[int(OFF[0]+t in MAPN)+int(OFF[1]+t in MAPN) for _,_,t in mask],class_histogram=dict(collections.Counter(len(g) for g in u.groups())),largest_nonopening_class=max(len(g) for g in u.groups() if not any(p<OPEN[i] for i in range(9) for p in [x-OFF[i] for x in g if OFF[i]<=x<OFF[i]+L[i]])),forced_within_body_gap_le2=near,implied_new_windows=new,baseline_implied_windows=before,all_implied_windows=after,conflicts=conflicts(u)))
 placements=[plan('R0')]+[plan(w) for w in DIALS]+[plan(w,'PERMUTED') for w in (0,4)]
 save('PLACEMENTS.json',dict(order='surviving base sites first, then i,j,clock ascending additions; reject first-fork closure conflict then any same-clock implied run24; this cuts at23 and skips next; map sites permitted',permuted_rule='For each pair/bin cyclically derange every eligible clock by floor(bin-size/2); map every wanted site, then same closure filter. Counts match before closure; source and image sets can overlap, especially saturated bins; no mapped site stays at its original clock.',plans=placements))
 save('REPAIRS.json',dict(preblock_no_value=[dict(reason='Unneeded initial common750.py launcher interrupted without measurements; explicit start receipt written by module import')],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
 print(dict(sites=len(sites),surviving=len(surviving),new_windows=new,forced_near=near,placements=[{k:h[k] for k in ('w','placement','realized','inside32','lost_fraction','status')} for h in placements]));clock('stage1_closure_checkpoint')
if __name__=='__main__':main()
