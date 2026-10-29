import json,hashlib,datetime,time,collections,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'validation_start','utc':now(),'monotonic':time.monotonic()})+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seal=json.loads((P/'SEAL.json').read_text())
for name,h in seal['files'].items():assert sha(P/name)==h
pins=json.loads((P/'INPUT_PATHS.json').read_text())
for pin in pins:
 p=Path(pin['path']);assert p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256']
old=['PROTOCOL.md','SEAL.json','GENERATED_MANIFEST.json','REPRODUCE.md','SUMMARY.json','TABLES.json','VALIDATION.json']
for name in old:
 path='results/tc_support_path_census_20261029/'+name
 assert subprocess.check_output(['git','show','6a8db3df:'+path])==Path('/Users/vycdev/code/NoitaEyePuzzle-lane7',path).read_bytes()
path='results/tc_reader_reachability_census_20261029/INPUTS.json'
assert subprocess.check_output(['git','show','6a8db3df:'+path])==Path('/Users/vycdev/code/NoitaEyePuzzle-lane7',path).read_bytes()
table=json.loads((P/'TABLES.json').read_text()); packets=json.loads((P/'generated/packets.json').read_text());assert len(packets)==512 and table['positions']==1179648 and table['prior_subset_discordance']==16989 and table['physical_cell_comparisons']==294912
# Reconstruct all totals directly from the 16 pattern counts, independently of the streaming finalizer.
def validate(row):
 counts=row['patterns'];assert set(counts)=={format(i,'04b') for i in range(16)} and all(isinstance(v,int) and v>=0 for v in counts.values())
 z=collections.Counter()
 for key,n in counts.items():
  a,b,c,d=map(int,key);r=b-a+d-c;h=c-a+d-b;i=d-c-b+a
  z['n']+=n;z['r2']+=n*r;z['h2']+=n*h;z['interaction']+=n*i;z['abs_r2']+=n*abs(r);z['abs_h2']+=n*abs(h);z['abs_interaction']+=n*abs(i);z['net_change']+=n*(d-a);z['discordance']+=n*(d!=a);z['opposing']+=n*(r*h<0);z['cancel2']+=n*(abs(r)+abs(h)-abs(r+h))
 for k in ('n','r2','h2','interaction','abs_r2','abs_h2','abs_interaction','net_change','discordance','opposing','cancel2'):assert row.get(k,0)==z[k],(k,row.get(k),z[k])
 for part in ('r','h'):
  expected=z[part+'2']/(2*z['net_change']) if z['net_change'] else None
  assert row['signed_share_'+part]==expected
for row in table['tables']:validate(row)
for p in packets:
 for ref in ('left','right'):validate(p[ref]);assert p[ref]['n']==2304
for ref in ('left','right'):
 allrow=next(r for r in table['tables'] if r['reference']==ref and r['cohort']=='all');bins=[r for r in table['tables'] if r['reference']==ref and r['cohort']!='all']
 for key in ['n','r2','h2','interaction','abs_r2','abs_h2','abs_interaction','net_change','discordance','opposing','cancel2']:
  assert allrow.get(key,0)==sum(r.get(key,0) for r in bins)==sum(p[ref].get(key,0) for p in packets)
 for pat in allrow['patterns']:assert allrow['patterns'][pat]==sum(r['patterns'][pat] for r in bins)==sum(p[ref]['patterns'][pat] for p in packets)
# Corrupt three distinct invariants, including both zero-denominator outcomes.
import copy
base=copy.deepcopy(packets[0]['left']);reject=0
for change in ('r2','pattern','share'):
 bad=copy.deepcopy(base)
 if change=='r2':bad['r2']+=1
 if change=='pattern':bad['patterns']['0000']+=1
 if change=='share':bad['signed_share_r']=None if bad['signed_share_r'] is not None else 1
 try:validate(bad)
 except AssertionError:reject+=1
assert reject==3
receipt={'status':'PASS','seal_and_all_input_hashes':'PASS','step183_and_reachability_files_match_commit':'6a8db3df','packets':len(packets),'reference_tables_validated':len(table['tables']),'per_packet_tables_validated':len(packets)*2,'pattern_based_reconstruction_and_bin_packet_reconciliation':'PASS','corrupted_rows_rejected':reject,'physical_cell_comparisons':table['physical_cell_comparisons'],'first16_saved_discrepancy':table['prior_subset_discordance']}
(P/'VALIDATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'validation_checkpoint','utc':now(),'monotonic':time.monotonic()})+'\n')
