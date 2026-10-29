#!/usr/bin/env python3
"""Post-seal extra historical table and scalar checks, no classifier changes."""
import json,csv,statistics,math,subprocess
from collections import defaultdict,Counter
from rebuild import GEN,OUT,ROOT,pin,packet_rows,clock
from audit import read,OLD
clock('extra historical comparison start');z=read(GEN/'full.jsonl');src=list(packet_rows());k=lambda q:(q['id'],q['trial'],q['control']);d={k(x):x for x in z};assert len(d)==384
manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files'];pins=[]
for name in ('DECOMPOSITION.csv','STAGE1_VALIDATION.json','SUPPLEMENT_VALIDATION.json'):
 p=OLD/name;value=pin(p);local=ROOT/'results/s2_provenance_attribution_20261029'/name
 assert local.read_bytes()==p.read_bytes();value['tracked_blob']=subprocess.check_output(['git','hash-object',str(local)],text=True).strip()
 m=next((x for x in manifest if x['path']=='results/s2_provenance_attribution_20261029/generated/reproduction/'+name),None)
 if m:value['reproduction_manifest_verified']=value['sha256']==m['sha256'] and value['size']==m['bytes']
 else:value['reproduction_manifest_verified']=False
 value['tracked_head_verified']=subprocess.check_output(['git','show','HEAD:results/s2_provenance_attribution_20261029/'+name])==p.read_bytes()
 assert value['tracked_head_verified']
 pins.append(value)
cells=defaultdict(list); bvals=defaultdict(list); failures=[]
opens=[24,24,24,5,9,5,20,20,20]; receipts=json.loads((OLD/'STAGE1_VALIDATION.json').read_text()); history={k(x):x for x in receipts['receipts']}
assert len(history)==384 and set(history)==set(d)
for q in src:
 x=d[k(q)]; cell=x['id']+('-null' if x['control'] else '');cells[cell].append(x)
 hist=history[k(q)]; c=Counter(c for s,start in zip(q['S'],opens) for c in s[start:]);N=sum(c.values());n=len(q['key']['deck']);b=n-N+2*n*sum(v*(v-1)//2 for v in c.values())/N
 bvals[cell].append(b); e=sum(x['early'].values())/x['S2'] if x['S2'] else None
 for field,v in [('S2',x['S2']),('b',b),('E8',e)]:
  hv=hist[field]
  if not (v==hv or v is not None and hv is not None and abs(v-hv)<1e-10):failures.append([k(q),field,v,hv])
assert receipts['physical_characters']==sum(sum(map(len,q['pt'])) for q in src)
for cell,h in json.loads((OLD/'SUPPLEMENT_VALIDATION.json').read_text())['cells'].items():
 vals=sorted(bvals[cell]); x=cells[cell]
 for field,v in [('b_lower_median',vals[(len(vals)-1)//2]),('b_two_middle_median',statistics.median(vals)),('all_returns',sum(t['S2'] for t in x)),('R2',sum(v for t in x for tag,v in t['counts'].items() if tag.startswith('R2|')))]:
  if abs(v-h[field])>1e-9:failures.append([cell,field,v,h[field]])
classes={'copied_aligned':'A','copied_misaligned':'M','one_copied':'O','background':'B'};rels={'R2':'R2','R3':'R3','chance':'different_reader'}; nrows=0
for row in csv.DictReader((OLD/'DECOMPOSITION.csv').open()):
 if row['measure'] not in ('counts','early','last_eighth','E8_fraction'):continue
 tag=rels[row['relation']]+'|'+classes[row['copy_class']];xs=cells[row['cell']];typ={'last_eighth':'last','E8_fraction':'early'}.get(row['measure'],row['measure'])
 vals=[x[typ].get(tag,0) for x in xs]
 if row['measure']=='E8_fraction':vals=[v/x['S2'] for v,x in zip(vals,xs) if x['S2']]
 vals.sort();n=len(vals);check={'median':statistics.median(vals),'low':vals[math.ceil(.025*n)-1],'high':vals[math.ceil(.975*n)-1]}
 if row['measure']!='E8_fraction':check.update(mean=sum(vals)/n,total=sum(vals))
 for f,value in check.items():
  if not row[f] or abs(float(row[f])-value)>1e-9:failures.append([row['cell'],tag,row['measure'],f,value,row[f]])
 nrows+=1
assert nrows==576
out={'target_pins':pins,'packet_scalar_checks':384,'csv_rows_checked':nrows,'supplement_cells':len(cells),'differences':failures,'unimplemented':['b collision pair relation/provenance decomposition','copied-span trajectories and span correlations','uniform-reader law, predictions, and exchange-rate experiment','historical predictive validation and occupancy-law diagnostics']}
(OUT/'HISTORICAL_EXTRA.json').write_text(json.dumps(out,indent=2)+'\n');clock('extra historical comparison checkpoint');print(json.dumps(out))
