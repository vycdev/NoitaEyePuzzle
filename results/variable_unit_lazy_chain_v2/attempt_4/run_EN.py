import contextlib,hashlib,importlib.util,json,sys,time
from pathlib import Path
run=Path('scratch/variable_unit_lazy_chain_v2/attempt_4')
started=json.loads((run/'STARTED.json').read_text(encoding='utf8'))
source=Path(started['solver_source']['path']); helper=Path(started['normalizer_source']['path'])
for p,sha in [(source,started['solver_source']['sha256']),(helper,started['normalizer_source']['sha256'])]:
 if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:raise SystemExit('frozen source hash mismatch '+str(p))
spec=importlib.util.spec_from_file_location('normalizer',helper);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
sys.path.insert(0,str(source.parent));import lazy_solver
lang='EN';entry=next(e for e in started['corpora'] if e['language']==lang)
corpus=Path(entry['path']);blob=corpus.read_bytes();observed=hashlib.sha256(blob).hexdigest();print(json.dumps({'phase':'corpus_read_hashed','language':lang,'bytes':len(blob),'sha256':observed}),flush=True)
if len(blob)!=entry['bytes'] or observed!=entry['sha256']:raise SystemExit('corpus identity mismatch')
text=blob.decode('utf-8',errors='strict'); normalized=mod.normalize(mod.pg_body(text),'nfkd_letters');start=entry['window_offset'];window=normalized[start:start+entry['window_chars']]
if len(normalized)!=int(json.loads(Path(f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json').read_text(encoding='utf8'))['normalized_length']):raise SystemExit('normalized length mismatch')\nif len(window)!=entry['window_chars']:raise SystemExit('window length mismatch')
fx=json.loads(Path(f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json').read_text(encoding='utf8'));plant=fx['plant'];bodies=plant['bodies']
log=run/'EN_solver.log';t=time.monotonic()
print(json.dumps({'phase':'solve_start','language':lang,'window_len':len(window),'bodies':len(bodies),'node_cap':200000}),flush=True)
with log.open('w',encoding='utf8') as stream,contextlib.redirect_stdout(stream):result=lazy_solver.solve(bodies,[window]*len(bodies),3,node_cap=200000)
if result['status']=='MATCHED_FINITE_SOURCE':lazy_solver.verify(bodies,[window]*len(bodies),result,3)
plain=[''.join(result['key'][c] for c in b) for b in bodies] if result['key'] is not None else None
starts=[result['placements'][i][0] for i in range(len(bodies))] if result['placements'] is not None else None
summary={'language':lang,'status':result['status'],'nodes':result['nodes'],'elapsed_seconds':time.monotonic()-t,'key_labels':len(result['key'] or {}),'domain_candidate_tests':result['domain_candidate_tests'],'timings':{k:v for k,v in result.items() if k.endswith('_seconds')},'chain_metrics':result.get('chain_metrics'),'exact_plaintexts_match':plain==plant['plaintexts'],'normalized_starts_match':starts==plant['starts'],'starts':starts,'window_offset':start,'window_len':len(window),'window_sha256':hashlib.sha256(window.encode('utf8')).hexdigest(),'source_sha256':observed}
(run/f'{lang}_replay_summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8');print(json.dumps({'phase':'solve_done',**summary},sort_keys=True),flush=True)


