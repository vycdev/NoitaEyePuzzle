import contextlib,hashlib,importlib.util,json,sys,time,unicodedata
from pathlib import Path
run=Path('scratch/variable_unit_lazy_chain_v2/attempt_5');m=json.loads((run/'STARTED.json').read_text(encoding='utf8'))
for path,expected in m['sources'].items():
 p=Path(path);got=hashlib.sha256(p.read_bytes()).hexdigest()
 if got!=expected:raise SystemExit('source changed: '+path)
helper=Path('scripts/homophonic_source_screen.py');spec=importlib.util.spec_from_file_location('h',helper);h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
source=Path('scratch/variable_unit_lazy_chain_v2/attempt_2/lazy_solver.py');sys.path.insert(0,str(source.parent));import lazy_solver
lang=sys.argv[1];entry=next(e for e in m['corpora'] if e['language']==lang);path=Path(entry['path'])
blob=path.read_bytes();got=hashlib.sha256(blob).hexdigest();print(json.dumps({'phase':'corpus_read_hashed','language':lang,'bytes':len(blob),'sha256':got}),flush=True)
if len(blob)!=entry['bytes'] or got!=entry['sha256']:raise SystemExit('corpus identity mismatch')
text=h.pg_body(blob.decode('utf-8',errors='strict'))
alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('\u00c5\u00c4\u00d6' if lang=='FI' else '')
norm=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper())
norm=''.join(c for c in norm if c in alphabet)
fixture_path=Path(f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json');fx=json.loads(fixture_path.read_text(encoding='utf8'));plant=fx['plant']
if len(norm)!=entry['normalized_length'] or len(norm)!=fx['normalized_length']:raise SystemExit(f'normalized length mismatch observed={len(norm)} expected={entry["normalized_length"]}')
start=entry['window_start'];window=norm[start:start+entry['window_chars']]
if len(window)!=entry['window_chars']:raise SystemExit('fixed window length mismatch')
print(json.dumps({'phase':'normalization_done','language':lang,'normalized_length':len(norm),'window_start':start,'window_chars':len(window),'window_sha256':hashlib.sha256(window.encode()).hexdigest()}),flush=True)
bodies=plant['bodies'];t=time.monotonic();print(json.dumps({'phase':'solver_start','language':lang,'node_cap':200000}),flush=True)
with (run/f'{lang}_solver.log').open('w',encoding='utf8') as log,contextlib.redirect_stdout(log):result=lazy_solver.solve(bodies,[window]*len(bodies),3,node_cap=200000)
if result['status']=='MATCHED_FINITE_SOURCE':lazy_solver.verify(bodies,[window]*len(bodies),result,3)
plain=[''.join(result['key'][c] for c in b) for b in bodies] if result['key'] is not None else None
starts=[result['placements'][i][0] for i in range(len(bodies))] if result['placements'] is not None else None
used=sorted({c for b in bodies for c in b});keymatch=bool(result['key'] is not None and all(result['key'].get(c)==fx['dictionary'][c] for c in used))
summary={'language':lang,'status':result['status'],'nodes':result['nodes'],'elapsed_seconds':time.monotonic()-t,'key_labels':len(result['key'] or {}),'domain_candidate_tests':result['domain_candidate_tests'],'phase_timings':{k:v for k,v in result.items() if k.endswith('_seconds')},'chain_metrics':result.get('chain_metrics'),'planted_key_match_on_used_labels':keymatch,'exact_plaintexts_match':plain==plant['plaintexts'],'normalized_starts_match':starts==plant['starts'],'starts':starts,'window_start':start,'window_len':len(window),'window_sha256':hashlib.sha256(window.encode()).hexdigest(),'source_sha256':got}
(run/f'{lang}_replay_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8');print(json.dumps({'phase':'solver_done',**summary},sort_keys=True),flush=True)
