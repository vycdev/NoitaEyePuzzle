"""Compact closeout manifest for the stopped synthetic TCSYNC pilot."""
from sy1303_common import *

def run():
    clock('closeout_before');stage=read(R/'STAGE0.json');audit=read(R/'AUDIT.json')
    assert stage['power_stop'] and audit['status']=='PASS'
    files=[]
    for folder in ('inputs','answers','outputs','books'):
        files.extend(pin(p) for p in sorted((G/folder).glob('*')) if p.is_file())
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,
        scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('sy1303_*.py'))],
        regeneration=[PY+' -B scripts/sy1303_materials.py restore',PY+' -B scripts/sy1303_replay.py'],
        dependencies='Python3.12 standard library. Public body URLs, seeds and exact source/geometry pins are in MATERIALS.json.',
        restoration_scope='Six synthetic input/answer/trace packets restore exactly; UTC/checkpoint/runtime metadata is historical and not byte-restorable.',
        solver_calls=0,readable_new_text=False,owner_gate_credit=0,tracked_number_changed=False))
    elapsed=clock('closeout_after');clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
    dump('FINAL',dict(utc=utc(),start_utc=START.isoformat(),charged_awake_seconds=elapsed,
        cap_seconds=LIMIT,power_stop=True,
        oracle_names59=[r['oracle'][-1]['names_pinned'] for r in stage['rows'] if r['p']==59],
        oracle_names83=[r['oracle'][-1]['names_pinned'] for r in stage['rows'] if r['p']==83],
        blind='NOT_RUN_STOP_POWER',controls='NOT_RUN_STOP_POWER',baseline='NOT_RUN_STOP_POWER',
        dev_completion_calls=0,fresh_calls=0,null_calls=0,solver_children=0,
        minimum_observed_free_bytes=min(c['free_bytes'] for c in clocks),
        exact_source_restoration=read(R/'RESTORATION_CHECK.json')['status'],
        input_scope='Authorized synthetic dev plants only; no Eye input or reserved1298 source use.',
        shared_ledger_files_edited=False))
    checkpoint('FINAL')
    print(json.dumps(read(R/'FINAL.json')))

if __name__=='__main__': run()
