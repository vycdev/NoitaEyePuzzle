from common801 import *
checkpoint('stage5_metadata_before')
manifest=[]
for path in sorted(G.rglob('*')):
    if not path.is_file() or path.parts[-2] in ('tmp','cache'):continue
    relative=path.relative_to(G)
    if any(p in ('tmp','cache') for p in relative.parts):continue
    if path.name=='watch801' or path.name.startswith('metadata_'):continue
    manifest.append(digest(path))
save(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),
    regeneration='REPRODUCE.md; use empty task storage under a fresh authorized namespace',
    exclusions=['tmp/cache','native watcher binary','current metadata log/watch receipt'],
    no_historical_bulk_read=True))
workers=[]
for path in sorted(G.glob('*.watch.json')):
    receipt=read(path);assert receipt['collected'] and not receipt['startup_stall']
    assert not receipt['cpu_error'] and not receipt['capped']
    workers.append(dict(tag=path.name,**receipt))
save(D/'WATCH_SUMMARY.json',dict(workers=workers,completed_before_current_metadata=len(workers),
    all_collected=True,startup_stalls=0,relaunches=0,
    nonzero_exits=[p['tag'] for p in workers if p['status']!=0],
    current_metadata_collection='outer watch801 wait4 receipt written after this child exits',
    interruption_selftest=read(D/'WATCH_CONTROL.json')))
for pin in read(D/'INPUT_ALLOWLIST.json')['files']:assert digest(pin['path'])==pin
checkpoint('stage5_metadata_after')
