import hashlib,importlib.util,json,sys,time,unicodedata
from pathlib import Path
run=Path('scratch/variable_unit_lazy_chain_v2/attempt_6');m=json.loads((run/'STARTED.json').read_text(encoding='utf8'))
for p,h in m['sources'].items():
 if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h:raise SystemExit('frozen source mismatch '+p)
helper=Path('scripts/homophonic_source_screen.py');sp=importlib.util.spec_from_file_location('pg',helper);pg=importlib.util.module_from_spec(sp);sp.loader.exec_module(pg)
solverpath=Path('scratch/variable_unit_lazy_chain_v2/attempt_2/lazy_solver.py');sys.path.insert(0,str(solverpath.parent));import lazy_solver
class Tee:
 def __init__(self,f):self.f=f
 def write(self,s):sys.__stdout__.write(s);self.f.write(s);self.flush()
 def flush(self):sys.__stdout__.flush();self.f.flush()
lang=sys.argv[1];entry=next(x for x in m['corpora'] if x['language']==lang);blob=Path(entry['path']).read_bytes();sha=hashlib.sha256(blob).hexdigest()
print(json.dumps({'phase':'corpus_read_hashed','language':lang,'bytes':len(blob),'sha256':sha}),flush=True)
if len(blob)!=entry['bytes'] or sha!=entry['sha256']:raise SystemExit('corpus identity mismatch')
text=pg.pg_body(blob.decode('utf8',errors='strict'));alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('\u00c5\u00c4\u00d6' if lang=='FI' else '')
normalized=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper());normalized=''.join(c for c in normalized if c in alphabet)
if len(normalized)!=entry['normalized_length']:raise SystemExit(f'normalized length mismatch {len(normalized)}')
print(json.dumps({'phase':'normalization_done','language':lang,'normalized_length':len(normalized),'source_sha256':sha}),flush=True)
fixture=json.loads(Path(f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json').read_text(encoding='utf8'));plant=fixture['plant'];bodies=plant['bodies'];t=time.monotonic();log=(run/f'{lang}_solver.log').open('w',encoding='utf8');old=sys.stdout;sys.stdout=Tee(log)
try:
 print(json.dumps({'stage':'whole_source_solver_start','language':lang,'characters':len(normalized),'node_cap':200000}),flush=True)
 result=lazy_solver.solve(bodies,[normalized]*len(bodies),3,node_cap=200000)
finally:sys.stdout=old;log.close()
if result['status']=='MATCHED_FINITE_SOURCE':lazy_solver.verify(bodies,[normalized]*len(bodies),result,3)
plain=[''.join(result['key'][c] for c in b) for b in bodies] if result['key'] else None
starts=[result['placements'][i][0] for i in range(len(bodies))] if result['placements'] else None
used=sorted({c for b in bodies for c in b});keymatch=bool(result['key'] is not None and all(result['key'].get(c)==fixture['dictionary'][c] for c in used))
s={'language':lang,'status':result['status'],'nodes':result['nodes'],'elapsed_seconds':time.monotonic()-t,'normalized_length':len(normalized),'domain_candidate_tests':result.get('domain_candidate_tests'),'domain_sizes_count':len(result.get('domain_sizes',{})),'phase_timings':{k:v for k,v in result.items() if k.endswith('_seconds')},'chain_metrics':result.get('chain_metrics'),'planted_key_match_on_used_labels':keymatch,'exact_plaintexts_match':plain==plant['plaintexts'],'offsets_inapplicable_to_full_search':True,'source_sha256':sha}
(run/f'{lang}_whole_source_summary.json').write_text(json.dumps(s,indent=2)+'\n',encoding='utf8');print(json.dumps({'phase':'whole_source_solver_done',**s},sort_keys=True),flush=True)
