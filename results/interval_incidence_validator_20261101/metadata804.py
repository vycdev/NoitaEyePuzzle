"""Final owned artifacts and archival validation; no new control or experiment."""
from common804 import *
from reference804 import oracle,components
checkpoint('stage5_metadata_before')
current_tag=sys.argv[1] if len(sys.argv)>1 else 'metadata'
for pin in read(D/'INPUT_ALLOWLIST.json')['files']:assert digest(pin['path'])==pin
freeze=read(D/'DOMAIN_FREEZE.json')
for pin in freeze['code_pins']+freeze['native_pins']:assert digest(pin['path'])==pin
for item in freeze['scaling']:assert digest(item['input_pin']['path'])==item['input_pin']
bad=read(G/'delivery_0.watch.json');good=read(G/'delivery_fixed_0.watch.json')
assert bad['collected'] and bad['status']==256 and good['collected'] and good['status']==0
save(D/'DELIVERY_REPAIR.json',dict(kind='POST_SCIENCE_OUTPUT_DIRECTORY_SETUP',
    original_source=digest(G/'delivery_pre_mkdir804.py'),original_log=digest(G/'delivery_0.log'),
    original_receipt=digest(G/'delivery_0.watch.json'),fixed_receipt=digest(G/'delivery_fixed_0.watch.json'),
    reason='notes/pending did not exist; created authorized directory and reran delivery',
    scientific_code_or_outputs_changed=False,required_control_added=False,control_order_missed=False))
# Independent archival recount of the already pre-pilot omission witness.
witness=read(D/'OMITTED_RUN_WITNESS.json');truth=oracle(witness['input'],3,0)
assert truth['runs']==witness['complete_runs'] and truth['metrics']==witness['full_metrics']
assert len(witness['omitted_runs'])==1 and witness['omitted_runs'][0]==[0,1,1,5,9]
assert all(r in truth['runs'] for r in witness['listed_true_maximal_runs'])
a,b=witness['listed_true_maximal_runs'][0][3:];assert b-a==3
P=sum(map(len,witness['input']['bodies']));off=len(witness['input']['bodies'][0])
subset_edges=[(p,off+p+1) for p in range(a,b)]
parts=components(range(P),subset_edges);sizes=[len(x) for x in parts if len(x)>1]
assert dict(R=sum(sizes),J=len(sizes),M=1,largest=max(sizes))==witness['subset_metrics']
save(D/'ARCHIVE_VALIDATION.json',dict(original_omitted_residual_witness_independently_recounted=True,
    full_metrics=truth['metrics'],subset_metrics=witness['subset_metrics'],new_controls_added=0,
    report_table=(G/'main/TABLE.md').read_text()==(G/'empty_rebuild/TABLE.md').read_text(),
    original_frozen_implementation_unchanged=True))
runtime=read(D/'RUNTIME.json');watch=[]
for path in sorted(G.glob('*.watch.json')):
    data=read(path);assert data['collected']
    if path.name=='delivery_0.watch.json':assert data['status']==256
    else:assert data['status']==0
    assert not data['startup_stall'] and not data['capped'] and not data['cpu_error']
    watch.append(dict(tag=path.name,**data))
runtime['completed_workers']=watch
runtime['all_completed_worker_cpu_seconds']=sum(w['cpu_seconds'] for w in watch)
runtime['current_metadata_worker_receipt']=f'generated/{current_tag}_0.watch.json; emitted on exit and checked separately'
runtime['all_workers_including_controls_below_scaling_cap']=runtime['all_completed_worker_cpu_seconds']<600
assert runtime['all_workers_including_controls_below_scaling_cap']
save(D/'RUNTIME.json',runtime)
checkpoint('stage5_metadata_after')
files=[]
for path in sorted(G.rglob('*')):
    if not path.is_file():continue
    rel=path.relative_to(G)
    if rel.parts[0] in ('tmp','cache') or rel.as_posix()=='watch804':continue
    if path.name in (current_tag+'_0.log',current_tag+'_0.watch.json'):continue
    if path.name.startswith('budget') and path.suffix in ('.log','.json'):continue
    files.append(digest(path))
save(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),
    exclusions=['tmp/cache','watcher binary','current metadata log/watch receipt','final budget log/watch receipts'],
    regeneration='REPRODUCE.md; fresh authorized namespace only; deterministic semantic cores, variable timing/logs',
    no_historical_bulk_traversal=True))
print(canonical(dict(generated_files=len(files),bytes=sum(p['bytes'] for p in files),
    all_prior_worker_cpu=runtime['all_completed_worker_cpu_seconds'],historical_pins_preserved=True)),flush=True)
