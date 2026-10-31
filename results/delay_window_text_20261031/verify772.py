print('772_INDEPENDENT_VERIFY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Additional independent observers only; no producer, gate or selected value changes."""
from base772 import *
def exact_cycles(windows):
 # Explicit stack and full oriented-cycle canonicalization, independent of the
 # production recursive first-edge/last-edge reducer and native69 early stop.
 edges=[];adj=collections.defaultdict(list)
 for i,j,d,s,e in windows:
  for a,b,dd,lo,hi in[(i,j,d,s,e),(j,i,-d,s+d,e+d)]:adj[a].append(len(edges));edges.append((a,b,dd,lo,hi))
 count=0
 for root in range(9):
  stack=[((root,),(),0,-1000000,1000000)]
  while stack:
   path,codes,shift,lo,hi=stack.pop();at=path[-1]
   for ei in adj[at]:
    if codes and ei==(codes[-1]^1):continue
    a,b,d,s,e=edges[ei];left,right=max(lo,s-shift),min(hi,e-shift)
    if left>=right:continue
    nc=codes+(ei,);ns=shift+d
    if b==root:
     if 2<=len(nc)<=8 and ns==0 and nc<tuple(x^1 for x in reversed(nc)):count+=1
    elif b>root and b not in path and len(nc)<8:stack.append((path+(b,),nc,ns,left,right))
 return count
def merged_geometry(windows):
 by=collections.defaultdict(list)
 for i,j,d,s,e in windows:by[i,j,d].append((s,e))
 result=[]
 for(i,j,d),intervals in by.items():
  unseen=set(range(len(intervals)))
  while unseen:
   group={unseen.pop()};old=None
   while old!=group:
    old=set(group)
    for k in list(unseen):
     if any(max(intervals[k][0],intervals[t][0])<=min(intervals[k][1],intervals[t][1])for t in group):group.add(k);unseen.remove(k)
   result.append((i,j,d,min(intervals[k][0]for k in group),max(intervals[k][1]for k in group)))
 return result
def run():
 clock('validation_independent_observers_before');native();sources=collections.Counter();pins=read(D/'PINS.json');immutable={p:sha(ROOT/p)==h for p,h in pins['code'].items()};immutable.update({'library/'+n:sha(G/n)==h for n,h in pins['libraries'].items()});immutable.update({'receipt/'+n:sha(ROOT/n)==h for n,h in pins['allowed_Eye_receipts'].items()});assert all(immutable.values()),immutable
 constructors=read(D/'CONSTRUCTOR_PINS.json');assert all(sha(v['path'])==v['sha256']for v in constructors);save('INHERITED_PIN_AUDIT.json',dict(all_pass=True,checks=immutable,constructor_files=len(constructors),fork_pairs_hash=digest(read(ROOT/'results/eye_map_source_20261030/INPUT.json')['fork_pairs']),public_book_bundle_sha256=sha(ROOT/'results/eye_map_source_20261030/generated/books.json')))
 for stage,path in[('source_audit',G/'source_audit.jsonl'),('pilot',G/'pilot/sources.jsonl'),('main',G/'main/sources.jsonl')]:
  for s in rows(path):
   if not s['back']:continue
   # The committed raw18 windows, not additions(), source_windows(), plan(),
   # source union-find, or sampler clauses, define this separate literal check.
   for p in PASSAGES:
    if s['back_short']and p['length']!=25:continue
    for k in range(1,s['back']+1):
     a,b=p['start']-k,p['other_start']-k;assert a>=0 and b>=0
     assert s['pt'][p['i']][a]==s['pt'][p['j']][b],(s['trial'],p,k)
   sources[stage]+=1
 rs={(r['trial'],r['id']):r for r in rows(G/'main/rows.jsonl')};counts=collections.Counter();checked=[]
 for q in rows(G/'main/packets.jsonl'):
  if q['id']not in PRIMARY or counts[q['id'],q['language']]>=8:continue
  counts[q['id'],q['language']]+=1;r=rs[q['trial'],q['id']];_,hs,n=R.detect(q['S']);ww=[(h.i,h.j,h.d,h.s,h.t)for h in hs[:n]];mm=merged_geometry(ww);original=exact_cycles(ww);merged=exact_cycles(mm)
  assert len(mm)==r['merged_windows']and n-len(mm)==r['X']and merged==r['closures_m']
  if r['closure_status']=='EXACT':assert original==r['closures']
  elif r['closure_status']=='AT_LEAST':assert original>=r['closures']>=69
  else:assert r['closure_status']=='UNKNOWN'
  checked.append(dict(trial=q['trial'],id=q['id'],language=q['language'],original_cycles_exact=original,original_recorded=r['closures'],recorded_status=r['closure_status'],merged_cycles_exact=merged,merged_windows=len(mm)))
 assert len(checked)==16*len(PRIMARY)
 save('INDEPENDENT_ADDED_TIES_AND_CYCLES.json',dict(all_pass=True,separate_added_ties='direct per raw committed window start-k / other_start-k; production additions/plan not called',source_counts=dict(sources),balanced16_per_primary=checked,exact_cycle_observer='explicit-stack full-cycle orientation canonicalization; no69 early stop; graphgeometry only',primary_values_changed=False));checkpoint('validation_supplement')
def control():
 import reduce772 as V
 native();out=[]
 for q in rows(ROOT/'results/clean_class_corner_20261031/generated/main/packets.jsonl'):
  if q['control']:continue
  _,hs,n=R.detect(q['S']);ww=[(h.i,h.j,h.d,h.s,h.t)for h in hs[:n]];mm=merged_geometry(ww);cc=exact_cycles(ww);cm=exact_cycles(mm);r=R.score(q['S']);assert cm==V.cycles(mm)
  assert r['closure_status']!='EXACT'or r['closures']==cc
  assert r['closure_status']!='AT_LEAST'or cc>=r['closures']>=69
  out.append(dict(trial=q['trial'],id=q['id'],original=cc,merged=cm))
  if len(out)==16:break
 save('INDEPENDENT_OBSERVER_CONTROL.json',dict(status='LATE_DESCRIPTIVE_CONTROL',all_pass=True,blocks=out,no_new_draws=True,primary_code_or_values_changed=False,own_cpu_seconds=time.process_time()))
if __name__=='__main__':globals()[sys.argv[1]]()
