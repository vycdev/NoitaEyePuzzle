"""Deterministic compact comparison and prose from sealed receipts."""
import json,os,pathlib
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve()
G=R/'generated'
def main():
 comparison=json.loads((G/'comparison.json').read_text()); rows=[]
 for tag,c in sorted(comparison.items()):
  p=G/'pools'/f'{tag}.json'; e=G/'exports'/f'{tag}.json'
  if not p.exists() or not e.exists():rows.append({'tag':tag,'status':'missing'});continue
  x=json.loads(p.read_text()); y=json.loads(e.read_text()); agg=y.get('aggregate'); hist=(agg or {}).get('stopping_history') or []
  expected={v['seeds']:v.get('bootstrap_win_probability') for v in hist if 'seeds' in v}
  stops=[]
  for a in x['prefixes']:
   b=expected.get(a['n']);stops.append({'n':a['n'],'computed':a['win_probability'],'recorded':b,'agree':None if b is None or a['win_probability'] is None else abs(b-a['win_probability'])<1e-12})
  grading=c.get('grading',{}); labels=grading.get('labels',[])
  prior=[r['value'] for r in c.get('prior423_fields',[]) if r['value'] in ('DISCOVERY','NOISE','INFORMATION','STABLE-INFORMATION','UNRESOLVED')]
  producer=c.get('shared_metadata',{}).get('label')
  rows.append({'tag':tag,'group':x['group'],'status':x['status'],'seeds':x['num_seeds'],'draws':x['draws'],'classes':x['discovered_classes'],'positive':x['positive_classes'],'selection':x['selected'],'agreement':x['agreement'],'stopping':stops,'aggregate_selection_match':x.get('selected_matches_aggregate'),'physical_aggregate':x['physical_aggregate'],'physical_seeds':x['physical_seeds'],'coarse':grading.get('coarse'),'labels':labels,'compatible':grading.get('compatible'),'metadata':c.get('shared_metadata'),'producer_label':producer,'producer_label_match':None if producer is None or not labels else producer in labels,'prior423_labels':sorted(set(prior)),'prior423_label_match':None if not prior or not labels else bool(set(prior)&set(labels))})
 (G/'summary.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
 lines=['# Sealed candidate reconstruction','', '| Tag | Seeds | Classes (+) | Agreement | Stop at | Coarse | Historical labels | Physical |','|---:|---:|---:|---:|---:|---|---|---|']
 for x in rows:
  if x['status']=='missing':lines.append('| '+x['tag']+' | missing | | | | | | |');continue
  stop=x['stopping'];final=stop[-1]['n'] if stop else None;phys=x['physical_aggregate'];text='none' if phys is None else ('pass' if phys['valid'] else 'FAIL')
  lines.append(f"| {x['tag']} | {x['seeds']} | {x['classes']} ({x['positive']}) | {x['agreement']} | {final} | {x['coarse']} | {', '.join(x['labels']) or 'unknown'} | {text} |")
 (G/'summary.md').write_text('\n'.join(lines)+'\n')
 print('rows',len(rows))
if __name__=='__main__':main()
