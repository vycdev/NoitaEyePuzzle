"""Seal nulls before a single frozen puzzle sweep; stop on a key or task cap.

The numerical consumer differs from frozen989 only in output containment.
Line checkpoints supervise its existing phase boundary and stop after a
durably written chunk when a key appears. No covered seeds are repeated.
"""
from m69r1064_audit import *
import m69r1064_longrun as L
environment()

def main():
    name = sys.argv[1]
    assert name in IDS
    pins = read(R/'PINS1064.json')
    assert pins['status'] == 'PASS'
    assert sha(ROOT/'scripts/m69r1064_longrun.py') == pins['owned_runner_sha256']
    assert next(x for x in read(R/'REPLAY1064.json')['rows'] if x['id']==name)['status']=='PASS'
    assert not any(read(p).get('legal_keys') for p in R.glob('EYE1064_*.json'))
    q = next(x['row'] for x in pins['rows'] if x['row']['id'] == name)
    out = G/name
    assert not out.exists(), 'NO_RETRY'
    if name == 'M69-05':
        assert read(R/'EYE1064_M69-02.json')['status'] in ['EYE_EMPTY','EYE_PARTIAL']
        assert 14400-elapsed() >= 2700, 'LESS_THAN_45_MINUTES_REMAIN'
    cutoff = 9900 if name == 'M69-02' else 12900
    seconds = min(float(q['eye_command'].split('--seconds ')[1].split()[0]),
                  cutoff-elapsed()-5)
    assert seconds > 60
    source = Path(L.__file__).read_text().splitlines()
    barrier_line = next(i for i,s in enumerate(source,1) if "assert all(o[" in s)
    while_line = next(i for i,s in enumerate(source,1) if 'while lo<hi' in s)
    final_line = next(i for i,s in enumerate(source,1) if "complete=sum(r['seed_count']" in s)
    sealed = False
    seal_commit = None

    def seal_nulls():
        nonlocal sealed, seal_commit
        clock('null_seal_before', id=name)
        rows = []
        for i, seed in enumerate(q['eye_null_seeds']):
            op, ip = out/f'null{i}.json', out/f'null{i}_input.json'
            if not op.exists():
                continue
            z, inp = read(op), read(ip)
            assert inp['production']['seed'] == seed
            assert inp['independent']['label'] == 'NULL_CERTIFIED'
            rows.append(dict(seed=seed, input_path=str(ip.relative_to(ROOT)),
                input_sha256=sha(ip), output_path=str(op.relative_to(ROOT)),
                output_sha256=sha(op), ranges=z['ranges'], hits=z['hits'],
                entries=sum(v['seed_count'] for v in z['rows']), complete=z['complete'],
                native_seconds=sum(v['seconds'] for v in z['rows']),
                certificate=inp['independent']['label']))
        status = ('NULL_KEY' if any(r['hits'] for r in rows) else 'NULL_EMPTY'
                  if len(rows)==4 and all(r['complete'] for r in rows) else 'NULL_PARTIAL')
        write(R/f'NULLS1064_{name}.json',dict(status=status,id=name,rows=rows,
            nulls=len(rows),covered_seeds=sum(r['entries'] for r in rows),
            legal_keys=sum(len(r['hits']) for r in rows),before_eye=True,utc=utc().isoformat()))
        clock('null_seal_checkpoint', id=name, status=status,
              entries=sum(r['entries'] for r in rows))
        with (ROOT/'notes/M69RUN2_20261105.md').open('a') as f:
            f.write(f'\n{name}: {status}; {len(rows)} frozen null windows, '
                    f'{sum(r["entries"] for r in rows):,} seeds, '
                    f'{sum(len(r["hits"]) for r in rows)} legal keys. '
                    'Input and output hashes are sealed and pushed before its Eye loop.\n')
        seal_commit = delivery(f'step1064: seal {name} frozen parent nulls before Eye',
            ['scripts/m69r1064_launch.py', f'results/m69run_1064_20261105/NULLS1064_{name}.json',
             'results/m69run_1064_20261105/CLOCK1064.jsonl',
             f'results/m69run_1064_20261105/COMMAND1064_{name}.json',
             'notes/M69RUN2_20261105.md'])
        sealed = True
        assert status == 'NULL_EMPTY', status
        clock('eye_before', id=name, null_seal_commit=seal_commit,
              cutoff_awake_seconds=cutoff)

    def trace(frame,event,arg):
        if frame.f_code is L.main.__code__:
            if event=='line' and frame.f_lineno==barrier_line and not sealed:
                seal_nulls()
            return trace
        if frame.f_code.co_filename == L.__file__ and frame.f_code.co_name=='run':
            if event=='line' and frame.f_lineno==while_line and frame.f_locals.get('hits'):
                # Existing finalization writes the exact partial boundary before decode.
                frame.f_lineno=final_line
            if event=='return' and isinstance(arg,dict) and arg.get('hits') and frame.f_locals.get('name')!='eye':
                seal_nulls()
                raise RuntimeError('NULL_KEY')
            return trace
        return None

    clock('nulls_before', id=name, cutoff_awake_seconds=cutoff)
    lo,hi=q['remaining_range']
    sys.argv=[L.__file__,'--id',name,'--begin',str(lo),'--end',str(hi),
              '--seconds',str(seconds),'--out',str(out.relative_to(ROOT))]
    write(R/f'COMMAND1064_{name}.json',dict(command=[sys.executable,*sys.argv],
        frozen_command=q['eye_command'],cutoff_awake_seconds=cutoff,
        changes=['Owned output path and its containment guard only.',
                 'Outer task time cap shortens duration if necessary; same 40s native chunks and contiguous seeds.',
                 'Supervisor pushes null seals before Eye and finalizes the first key-containing chunk.'],
        no_retry=True,numerical_workers=1))
    sys.settrace(trace)
    try:
        L.main()
    finally:
        sys.settrace(None)
    clock('sweep_checkpoint', id=name, null_seal_commit=seal_commit,
          **read(out/'FINISH.json'))

if __name__ == '__main__':
    main()
