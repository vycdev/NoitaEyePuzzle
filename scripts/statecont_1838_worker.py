"""Synthetic-only worker for the sites-withheld continuation check."""
import os
from pathlib import Path
import pickle
import signal
import sys

from ft1578_runtime import GIB, ROOT, free_disk, pin, read, verify, write

WORK = ROOT / 'generated/statecont_1838'
ASSETS = WORK / 'assets'


def snapshot(reader, arena, store, source_pin, previous):
    free_disk()
    store.mkdir(exist_ok=True, parents=True)
    generation = previous + 1
    native = store / f'{generation}.bin'
    python = store / f'{generation}.pkl'
    arena.save(native, reader._prefix, reader._full)
    builder = reader.full_builder
    if builder is not None:
        builder.formula.solver = None
    try:
        with python.open('xb') as f:
            pickle.dump(reader, f, protocol=5)
            f.flush()
            os.fsync(f.fileno())
    finally:
        if builder is not None:
            builder.formula.solver = reader._full
    specs = [pin(native), pin(python)]
    write(store / 'CURRENT.json', dict(generation=generation, input=source_pin, files=specs))
    if previous:
        for suffix in ('bin', 'pkl'):
            (store / f'{previous}.{suffix}').unlink()
    return dict(generation=generation, bytes=sum(spec['bytes'] for spec in specs),
                files=specs, allocated_disk_bytes=sum(p.stat().st_blocks * 512 for p in (native, python)))


def kept(source, output, end, budget, mode):
    import pysolvers
    from statecont_1838_native import Arena
    from statecont_1838_search import Reader

    source_pin = pin(Path(source))
    initial = read(WORK / 'runs' / 'local-config.json')
    verify(initial['pysolvers'], Path(pysolvers.__file__))
    store = WORK / 'runs' / os.environ['STATECONT_CASE']
    saved = read(store / 'CURRENT.json')
    arena = Arena(ASSETS / 'statecont_1838_arena.dylib')
    if saved:
        assert source_pin == saved['input']
        native, python = [ROOT / verify(spec)['path'] for spec in saved['files']]
        pointers, moved = arena.load(native)
        with python.open('rb') as f:
            reader = pickle.load(f)
        reader.attach(arena, pointers, store)
        generation = saved['generation']
    else:
        moved, generation = 0, 0
        reader = Reader(read(source))
        reader.attach(arena, store=store)
    before = dict(phase=reader.stage, search_cpu_seconds=reader.search_cpu,
                  native_calls=reader.native_calls, native_stats=reader.solver_stats.copy())
    reader.run(budget, end, ASSETS / 'deadline.dylib',
               deterministic=os.environ.get('STATECONT_DETERMINISTIC') == '1')
    result = reader.progress()
    result.update(before=before, resumed_generation=generation, rebased_words=moved,
                  arena_bytes=arena.bytes())
    if result['status'] == 'CHECKPOINTED' and mode == 'kept':
        write(Path(output).with_suffix('.before-snapshot.json'), result)
        result['checkpoint'] = snapshot(reader, arena, store, source_pin, generation)
        write(output, result)
        signal.pause()
    else:
        write(output, result)


def main(mode, source, output, end, budget):
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = ASSETS
    guard.check_limit(5 * GIB)
    if mode == 'baseline':
        from fs1817_reader import search

        search(read(source), output, float(end), float(budget), ASSETS / 'deadline.dylib')
    elif mode in ('kept', 'continuous'):
        kept(source, output, float(end), float(budget), mode)
    else:
        raise ValueError(mode)


if __name__ == '__main__':
    main(*sys.argv[1:])
