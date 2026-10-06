import json,hashlib,time
from pathlib import Path
from independent_full import frame_extract,calc
p=Path('results/hold_length_group_physical_v1/plant_0.json');raw=p.read_bytes();d=json.loads(raw.decode('utf-8-sig'))
hold=d['normalized']['hold'];c,times,frames=frame_extract(d['cipher_rows'],hold)
normsets={int(x):set(v) for x,v in d['normalized']['time_sets'].items()}
if times!=normsets:raise AssertionError('frame times differ from plant normalized receipt')
if c!=hold or d['recurrence_checks']!=sum(d['normalized']['suffix_lengths']):raise AssertionError('prefix/recurrence count')
if len(d['normalized_support'])!=27 or hold in d['normalized_support']:raise AssertionError('support fixture invalid')
base=d['normalized_base'];derived=[];seen=set()
for x in range(83):
 if x==hold or x in seen:continue
 cyc=[];v=x
 while v not in seen:
  seen.add(v);cyc.append(v);v=base[v]
  if v==hold:raise AssertionError('nonhold cycle enters fixed hold')
 if v!=x:raise AssertionError('cycle closes elsewhere')
 derived.append(cyc)
if {frozenset(x) for x in derived}!={frozenset(x) for x in d['normalized_cycles']}:raise AssertionError('normalized cycles mismatch')
start=time.monotonic();bound=calc(times,deadline=start+55);elapsed=time.monotonic()-start
if elapsed>60:raise TimeoutError('physical bound calculation >60s')
heavy=bound['heavy'];idx={x:i for i,x in enumerate(heavy)};group_checks=[]
bylen={}
for cyc in derived:bylen.setdefault(len(cyc),[]).append(cyc)
for L,cycles in bylen.items():
 r=len(cycles);mask=0
 for cyc in cycles:
  for x in cyc:
   if x in idx:mask|=1<<idx[x]
 floor=bound['groups'][L][r][mask]
 if floor is None:raise AssertionError(('missing true group floor',L,r,mask))
 support_count=len(set().union(*(set(c) for c in cycles))&set(d['normalized_support']))
 if floor>support_count:raise AssertionError(('floor exceeds true support',L,r,mask,floor,support_count))
 group_checks.append({'length':L,'copies':r,'designated_mask':mask,'group_floor':floor,'observed_support':support_count})
result={'status':'PASS','physical_fixture_sha256':hashlib.sha256(raw).hexdigest(),'seed':d['seed'],'partition':d['partition'],'hold':hold,'prefix_card':c,'body_count':len(frames),'recurrence_checks':sum(len(b['positions']) for b in frames),'frame_time_sets_match_fixture':True,'all_82_labels':len(times)==82,'support_size':len(d['normalized_support']),'old_bound':bound['old'],'grouped_bound':bound['new'],'path':bound['path'],'true_length_group_checks':group_checks,'elapsed_seconds':elapsed,'scope':'Constructed known-key physical plant only; calibration of frame extraction and lower-bound soundness, not actual input.'}
Path('results/hold_length_group_actual_independent_v1/physical_control.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('path','true_length_group_checks')},indent=2));print('true_group_checks',group_checks)
