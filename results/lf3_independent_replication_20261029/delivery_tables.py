"""Post-seal compact tables derived from the validated scientific report."""
import csv,json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';main=json.loads((O/'MAIN.json').read_text());cells=main['cells'];floor_names=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
def putdist(row,name,d):
 row[name+'_median']=d['median'];q=d['central95'];row[name+'_low']=q[0] if q else None;row[name+'_high']=q[1] if q else None
with (O/'SUMMARY.csv').open('w',newline='') as f:
 fields=['arm','control','stratum','n']+[f'{m}_{k}' for m in ('E8','S2','b','C6') for k in ('median','low','high')]+['coverage_count']+floor_names+['joint_six','unknown_closure','doubles','packets_run13','run13_events','full_suffix_packets_run13','packets_template','templates','d24_pairs','pair_denominator','null_free_positions','null_changed_positions','null_accepted','null_duplicate_originals','null_duplicate_packets']
 w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader()
 for key,c in sorted(cells.items()):
  arm,control,stratum=key.split('/');row={'arm':arm,'control':control,'stratum':stratum,'n':c['n'],'coverage_count':c['coverage_count']}
  for m in ('E8','S2','b','C6'):putdist(row,m,c[m])
  row.update(c['floors']);row.update({k:c.get(k) for k in fields if k in c});w.writerow(row)
with (O/'INTERVALS.csv').open('w',newline='') as f:
 fields=['arm','control','stratum','n','item','reference','lower','upper','inside','missing'];w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader()
 refs={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'F_early':.06060606060606061,'F_late':.5151515151515151,'log_rate_slope':.010473108393564188,'R_early_over_R_flat':.4958886780518659}
 for key,c in sorted(cells.items()):
  arm,control,stratum=key.split('/')
  for item,v in c['coverage'].items():
   bounds=v['central95'] or [None,None];w.writerow(dict(arm=arm,control=control,stratum=stratum,n=c['n'],item=item,reference=refs[item],lower=bounds[0],upper=bounds[1],inside=v['inside'],missing=v['missing']))
with (O/'CASES.csv').open('w',newline='') as f:
 fields=['trial','language','book','arm','control','E8_numerator','E8_denominator','S2','b','C6','doubles']+floor_names+['joint_six','run13_events','full_suffix_run13_events','template_events','d24_pairs','free_positions','changed_positions','accepted_proposals'];w=csv.DictWriter(f,fields,lineterminator="\n");w.writeheader()
 for line in (G/'main_closed.jsonl').read_text().splitlines():
  x=json.loads(line)['row'];m=x['measurement'];r=m['return'];g=m['graph'];e=r['E8'] or [None,None];q=x.get('null_info',{})
  row={'trial':x['trial'],'language':x['language'],'book':x['book']['id'],'arm':x['arm'],'control':x['control'],'E8_numerator':e[0],'E8_denominator':e[1],'S2':r['S2'],'b':m['scalars']['b'],'C6':m['scalars']['C6'],'doubles':m['scalars']['doubles'],'joint_six':g['joint'],'run13_events':sum(v for k,v in r['run_histogram'].items() if int(k)>=13),'full_suffix_run13_events':sum(v for k,v in r['full_suffix_histogram'].items() if int(k)>=13),'template_events':r['templates'],'d24_pairs':r['d24_pairs'],'free_positions':q.get('free_positions'),'changed_positions':q.get('changed_positions'),'accepted_proposals':q.get('accepted')};row.update(g['hits']);w.writerow(row)
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():
  b=p.read_bytes();manifest.append({'path':str(p.relative_to(O)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(O/'GENERATED_MANIFEST.json').write_text(json.dumps({'scope':'All owned generated fixture, aborted pilot, scientific, replay and log files; metadata only','files':manifest},indent=2)+'\n')
