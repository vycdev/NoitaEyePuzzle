"""Compact ignored-output manifest and final post-collection metadata."""
from common807 import *
def close():
    runtime=read(D/'RUNTIME.json')
    receipts=[dict(tag=p.name,**read(p)) for p in sorted(G.glob('*.watch.json'))]
    assert all(w['collected'] and w['status']==0 and not w['startup_stall'] and not w['capped'] for w in receipts)
    runtime['completed_preclose_workers']=receipts
    runtime['completed_preclose_cpu']=sum(w['cpu_seconds'] for w in receipts)
    runtime['close_receipt']='generated/close_0.watch.json; emitted on exit; externally checked before Git delivery'
    assert runtime['completed_preclose_cpu']<600
    save(D/'RUNTIME.json',runtime)
    files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(G)
        if rel.parts[0] in ('tmp','cache') or rel.as_posix()=='watch807':continue
        if p.name.startswith(('close_','budget_')):continue
        files.append(digest(p))
    save(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),
        regeneration='REPRODUCE.md; deterministic cases and semantic outputs; variable timing and process logs',
        excluded=['tmp/cache','watcher executable','current close log/receipt','post-manifest budget log/receipt'],
        historical_bulk_discovery=False))
    print(canonical(dict(generated_files=len(files),generated_bytes=sum(p['bytes'] for p in files),completed_cpu=runtime['completed_preclose_cpu'])),flush=True)
if __name__=='__main__':
    setup();arm_budget();checkpoint('close_before');close();checkpoint('close_after')
