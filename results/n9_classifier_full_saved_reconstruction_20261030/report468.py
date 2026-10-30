"""Post-seal deterministic table of disclosed bound results and stopping census."""
import os,json,pathlib
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve();G=R/'generated'
b=json.loads((G/'bound_results.json').read_text());st=json.loads((G/'stopping_supplement.json').read_text())['rows'];out=[]
for tag,x in sorted(b.items()):
 exp=json.loads((G/'exports'/f'{tag}.json').read_text());agg=exp['aggregate']; rows=st[tag]; original={} if agg is None else {z['seeds']:z['bootstrap_win_probability'] for z in agg['stopping_history']}
 stop=[{**v,'producer_probability':original.get(v['n']),'matches_producer':None if v['n'] not in original else abs(v['win']-original[v['n']])<1e-12} for v in rows]
 grad=x.get('grading',{});compatible=x.get('compatible_hashes');out.append({'tag':tag,'group':x['group'],'coarse':x['coarse'],'labels':grad.get('labels',[]),'producer_label':x.get('producer_label'),'seeds':x['seeds'],'draws':x['draws'],'classes':x['classes'],'positive_classes':x['positive_classes'],'agreement':x['agreement'],'compatible':len(compatible) if compatible is not None else grad.get('compatible'),'stopping':stop,'physical_seed_witnesses':sum(z is not None and z['valid'] for z in x['physical_seeds']),'physical_aggregate':x['physical_aggregate'],'aggregate_selection_matches':x['aggregate_selection_matches'],'shared':x['shared'],'comparison423':x.get('comparison423')})
(G/'final_table.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
lines=['| Tag | Seeds | Classes (+) | Agreement | Stop | Result |','|---:|---:|---:|---:|---:|---|']
for x in out:
 result=', '.join(x['labels']) if x['labels'] else x['coarse'];lines.append(f"| {x['tag']} | {x['seeds']} | {x['classes']} ({x['positive_classes']}) | {x['agreement'] if x['agreement'] is not None else 'undefined'} | {x['stopping'][-1]['n']} | {result} |")
(G/'final_table.md').write_text('\n'.join(lines)+'\n');print('table',len(out))
