#!/usr/bin/env python3
import pathlib,json,csv,sys
R=pathlib.Path(__file__).resolve().parent;G=R/'generated';stage=sys.argv[1];tables=json.loads((G/(stage+'_tables.json')).read_text());names=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint'];rows=[];md=['# Fixed-cohort measured curves','', 'Counts are finite packet counts; exact intervals are conditional iid references within each displayed stratum. Quotas share packets.','']
for lang,group in tables.items():
 md.extend(['## '+lang,'','| Quota | '+ ' | '.join(names)+' | Median broken | Median edits |','|---|'+ '|'.join(['---:']*(len(names)+2))+'|'])
 for q,v in group.items():
  vals=[v['items'][n]['hits'] for n in names];md.append('| '+q+' | '+' | '.join(map(str,vals))+' | '+str(v['median_broken_fraction'])+' | '+str(v['median_edits'])+' |')
  for name in names:rows.append({'group':lang,'quota':q,'item':name,**v['items'][name]})
 md.append('')
(G/(stage+'_report.md')).write_text('\n'.join(md)+'\n')
with (G/(stage+'_report.csv')).open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
