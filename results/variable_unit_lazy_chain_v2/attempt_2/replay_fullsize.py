import contextlib,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));import lazy_solver
summaries=[]
for name in ['case_0','case_1','case_2']:
 x=json.loads(Path(f'results/variable_unit_bidirectional_calibration_v1/{name}.json').read_text(encoding='utf-8'))
 bodies=x['cipher_bodies'];text=x['source_text'];maxw=max(x.get('unit_length_domain',[1,2,3]));t=time.monotonic()
 with open(Path(__file__).parent/f'{name}.log','w',encoding='utf-8') as log,contextlib.redirect_stdout(log):r=lazy_solver.solve(bodies,[text]*len(bodies),maxw,node_cap=200000)
 if r['status']=='MATCHED_FINITE_SOURCE':lazy_solver.verify(bodies,[text]*len(bodies),r,maxw)
 planted=dict(x['key']);key_match=all(r['key'].get(k)==v for k,v in planted.items()) if r['key'] else False
 plaintexts=[''.join(r['key'][c] for c in b) for b in bodies] if r['key'] else None
 plain_match=plaintexts==x['plaintext_bodies']
 offsets=[r['placements'][i][0] for i in range(len(bodies))] if r['placements'] else None
 planted_offset_match=offsets==x['known_source_offsets']
 summaries.append({'case':name,'status':r['status'],'nodes':r['nodes'],'elapsed_seconds':time.monotonic()-t,'key_labels':len(r['key'] or {}),'domain_candidate_tests':r['domain_candidate_tests'],'lazy_metrics':r.get('chain_metrics'),'planted_key_match':key_match,'plaintexts_match':plain_match,'planted_offsets_match':planted_offset_match})
out=Path(__file__).parent/'fullsize_replay_summary.json';out.write_text(json.dumps(summaries,indent=2)+'\n',encoding='utf-8');print(json.dumps(summaries,indent=2))
