#!/usr/bin/env python3
"""The single frozen A27 B2 Eye job; --stand-in never accesses an Eye file."""
import argparse
import collections
import concurrent.futures
import ctypes as C
import multiprocessing
import os
from pathlib import Path
import signal
import sys
import time
import types
from b2_support928 import *

STOP = False
WORKER_ENGINE = None
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'


def stop(signum, frame):
    global STOP
    STOP = True


def initialize_worker():
    global WORKER_ENGINE
    # The coordinator authenticates/provisions all bytes before workers start.
    # Workers must not hash the wider package's historical truth artifacts.
    WORKER_ENGINE = engine()
    WORKER_ENGINE.initialize()


def search_chunk(task):
    # No parent/truth/source/certificate or case-grade path reaches this worker.
    return WORKER_ENGINE.chunk(task)


def kernel(e):
    runtime = types.ModuleType('runtime904')
    runtime.__dict__.update(e.__dict__)
    runtime.G = MIRROR / D917 / 'generated'
    runtime.LIB = C.CDLL(str(runtime.G / 'source759.dylib'))
    sys.modules['runtime904'] = runtime
    path = runtime.G / 'pins/904/nulls904.py'
    module = types.ModuleType('nulls928')
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module


def discover(e, k, cipher):
    flat = e.arr(sum(cipher, []))
    cap = 128
    while True:
        hits = (k.Hit * cap)()
        count = k.D.discover881(e.ptr(flat), hits, cap)
        if count >= 0:
            return hits[:count]
        cap = max(cap * 2, -count)


def certify(parent, packet, hits):
    """Step922 literal-parent certification, all blocks including overlaps."""
    after = packet['ciphertext']
    perm = packet['receipt']['permutation']
    assert sorted(perm) == list(range(83))
    assert packet['receipt']['hits'] == len(hits)
    assert [len(b) for b in after] == L
    assert len(packet['fixed']) == len(packet['mask']) == 1027
    for b in range(9):
        assert collections.Counter(after[b]) == collections.Counter(parent[b])
        assert all(x != y for x, y in zip(after[b], after[b][1:]))
        for t in range(L[b]):
            pos = OFF[b] + t
            if packet['fixed'][pos]:
                assert after[b][t] == parent[b][t]
            elif packet['mask'][pos]:
                assert after[b][t] == perm[parent[b][t]]
    openings = [24, 24, 24, 5, 9, 5, 20, 20, 20]
    for b, n in enumerate(openings):
        assert after[b][:n + 1] == parent[b][:n + 1]
    for i, j, fork in TREE:
        assert after[i][:fork] == after[j][:fork] and after[i][fork] != after[j][fork]
    for h in hits:
        mapping, inverse = {}, {}
        for b, t in ((h.i, h.s - 1), (h.i, h.t), (h.j, h.u - 1), (h.j, h.v)):
            if 0 <= t < L[b]:
                assert after[b][t] == parent[b][t]
        for offset in range(h.n):
            x, y = after[h.i][h.s + offset], after[h.j][h.u + offset]
            assert x == perm[parent[h.i][h.s + offset]]
            assert y == perm[parent[h.j][h.u + offset]]
            assert mapping.get(x, y) == y and inverse.get(y, x) == x
            mapping[x], inverse[y] = y, x
        assert len(mapping) == h.n - h.rich
    return dict(histograms_equal=True, fixed_openings_equal=True, opening_tree_relations=36,
                isomorph_blocks_preserved=len(hits), fixed_boundaries=True,
                mask_positions=sum(packet['mask']), fixed_positions=sum(packet['fixed']),
                no_adjacent_doubles=True, permutation=perm, kernel_receipt=packet['receipt']['info'])


def authorize(args):
    if args.stand_in:
        return dict(mode='stand_in', gate_authorization=False)
    from b2_gate_collect928 import collect
    certificate = read(args.gate_certificate)
    assert certificate['label'] == 'A27_GATE_PASS' and certificate['agreement'] is True
    current = collect(args.gate_root)
    assert current['label'] == 'A27_GATE_PASS' and current['result_sha256']
    for key in ('gate_sha256', 'manifest_sha256', 'result_sha256', 'collector_sha256', 'grades'):
        assert certificate[key] == current[key], ('STALE_GATE_CERTIFICATE', key)
    return dict(mode='eye', gate_authorization=True, gate_certificate_sha256=sha(args.gate_certificate),
                gate_result_sha256=current['result_sha256'], collector_sha256=current['collector_sha256'])


def prepare(base, args, e, authorization):
    path = base / 'MANIFEST.json'
    mode = 'stand_in' if args.stand_in else 'eye'
    if path.exists():
        manifest = read(path)
        assert manifest['mode'] == mode and manifest['pilot_supplied'] == args.pilot_supplied
        assert manifest['protocol_sha256'] == sha(R / 'EYE_RUN.md')
        assert manifest['build_freeze_sha256'] == sha(R / 'BUILD_FREEZE.json')
        assert manifest['authorization'] == authorization
        assert sha(base / 'PARENT.json') == manifest['parent_sha256']
        assert sha(base / 'NULL_CERTIFICATION.json') == manifest['certification_sha256']
        assert read(base / 'NULL_CERTIFICATION.json')['passed'] is True
        if args.stand_in:
            assert sha(args.stand_in) == manifest['source_sha256']
        for row in manifest['rows']:
            assert sha(base / row['input']) == row['input_sha256']
        # Re-certify authenticated cached packets, using the actual original parent.
        parent = read(base / 'PARENT.json')['ciphertext']
        k = kernel(e)
        hits = discover(e, k, parent)
        assert mode == 'stand_in' or len(hits) == 18
        for row in manifest['rows'][1:]:
            assert sha(base / row['null_packet']) == row['null_packet_sha256']
            certify(parent, read(base / row['null_packet']), hits)
        return manifest
    cache = base / 'PARENT.json'
    supplied = None
    if cache.exists():
        parent_record = read(cache)
        assert parent_record['mode'] == mode
        cipher = parent_record['ciphertext']
        source_sha = parent_record['source_sha256']
        if args.stand_in:
            assert source_sha == sha(args.stand_in)
            supplied = read(args.stand_in).get('supplied')
    elif args.stand_in:
        stand_in = read(args.stand_in)
        cipher = stand_in['ciphertext']
        supplied = stand_in.get('supplied')
        source_sha = sha(args.stand_in)
    else:
        # The sole raw Eye read, only after complete gate authentication.
        intent = base / 'PARENT_READ_STARTED.json'
        assert not intent.exists(), 'NULL_BUILD_BLOCKED: prior raw read lacks a durable parent cache'
        write(intent, dict(utc=now(), protocol_sha256=sha(R / 'EYE_RUN.md'), authorization=authorization))
        raw_path = ROOT / 'data/derived/messages.json'
        raw = raw_path.read_bytes()
        import hashlib
        source_sha = hashlib.sha256(raw).hexdigest()
        assert source_sha == EYE_SHA, 'EYE_INPUT_HASH_MISMATCH'
        data = json.loads(raw)['messages']
        cipher = [data[name]['values'][1:] for name in NAMES]
    assert [len(b) for b in cipher] == L
    assert all(type(x) is int and 0 <= x < 83 for b in cipher for x in b)
    assert all(all(x != y for x, y in zip(b, b[1:])) for b in cipher)
    for i, j, fork in TREE:
        assert cipher[i][:fork] == cipher[j][:fork] and cipher[i][fork] != cipher[j][fork]
    if args.pilot_supplied:
        assert args.stand_in and supplied is not None and len(supplied) == 2
    else:
        supplied = None
    if not cache.exists():
        write(cache, dict(mode=mode, ciphertext=cipher, source_sha256=source_sha, names=NAMES,
                          indexing='drop original c0; retain c1 onward'))
    k = kernel(e)
    hits = discover(e, k, cipher)
    assert args.stand_in or len(hits) == 18, 'NULL_BUILD_BLOCKED: expected actual-parent18 blocks'
    rows = []
    nulls = []
    for index in range(4):
        seed = 928000000 + index
        packet = k.output759(dict(A=27, key=None, ciphertext=cipher), seed)
        certificate = certify(cipher, packet, hits)
        name = f'null_packets/NULL{index}.json'
        write(base / name, packet)
        nulls.append(dict(case=f'NULL{index}', seed=seed, null_packet=name,
                          null_packet_sha256=sha(base / name), **certificate))
    write(base / 'NULL_CERTIFICATION.json', dict(passed=True, rows=nulls,
          parent_sha256=sha(cache), source_sha256=source_sha, protocol_sha256=sha(R / 'EYE_RUN.md'),
          discovered_blocks=len(hits), mode=mode, actual_parent_certified=not bool(args.stand_in),
          blocks=[{name: getattr(h, name) for name in ('i', 'j', 's', 't', 'u', 'v', 'd', 'n', 'rich', 'literal')}
                  for h in hits], utc=now()))
    # Only after ALL nulls certify may even the parent's label search begin.
    native = e.Native()
    for case, packet, metadata in [('EYE', cipher, {})] + [
            (row['case'], read(base / row['null_packet'])['ciphertext'], row) for row in nulls]:
        labels, stats = native.labels(packet, 27)
        inp = dict(case=case, A=27, ciphertext=packet, labels=labels.tolist(), supplied=supplied)
        name = f'inputs/{case}.json'
        write(base / name, inp)
        rows.append(dict(case=case, input=name, input_sha256=sha(base / name),
                         total_words=e.countwords(27, labels, supplied + [-1] * 4 if supplied else [-1] * 6),
                         label_filter=stats, **{k: v for k, v in metadata.items() if k != 'case'}))
    manifest = dict(mode=mode, pilot_supplied=args.pilot_supplied, rows=rows, authorization=authorization,
                    protocol_sha256=sha(R / 'EYE_RUN.md'), build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'),
                    parent_sha256=sha(cache), source_sha256=source_sha,
                    certification_sha256=sha(base / 'NULL_CERTIFICATION.json'), utc=now())
    write(path, manifest)
    return manifest


def finish_case(base, row, chunks, manifest):
    from b2_gate_collect928 import physical, Readability, check_best
    bests = sorted([c['best'] for c in chunks if c['best']],
                   key=lambda b: (-b['score'], b['key']['w'], b['key']['mul'], b['key']['off']))
    output = dict(case=row['case'], complete=True, chunks=len(chunks),
                  tested_words=sum(c['tested_words'] for c in chunks), seconds=sum(c['seconds'] for c in chunks),
                  accepted_count=sum(c['accepted_count'] for c in chunks),
                  base_survivors=sum(c['base_survivors'] for c in chunks),
                  best=bests[0] if bests else None, chunk_hash=digest(chunks))
    assert output['tested_words'] == row['total_words']
    path = base / 'outputs' / f"{row['case']}.json"
    write(path, output)
    seal = dict(output_sha256=sha(path), input_sha256=row['input_sha256'],
                manifest_sha256=sha(base / 'MANIFEST.json'), sealed_utc=now())
    write(path.with_suffix('.seal.json'), seal)
    if output['best']:
        cipher = read(base / row['input'])['ciphertext']
        check_best(output['best'], cipher, Readability(MIRROR), row['case'])
        if row['case'] == 'EYE':
            alert(base, row, output['best'], manifest, output_sha256=sha(path))
    return output


def alert(base, row, best, manifest, **hashes):
    from b2_gate_collect928 import Readability, check_best
    path = base / 'ALERT_CANDIDATE.json'
    if path.exists():
        previous = read(path)
        old = previous['key']
        if (-previous['features']['score'], old['w'], old['mul'], old['off']) < (
                -best['score'], best['key']['w'], best['key']['mul'], best['key']['off']):
            return
    check_best(best, read(base / row['input'])['ciphertext'], Readability(MIRROR), 'ALERT_CANDIDATE')
    abc = 'abcdefghijklmnopqrstuvwxyz '
    write(path, dict(label='EYE_CANDIDATE', verified_decode=False,
          synthetic=manifest['mode'] == 'stand_in', key=best['key'], plaintext=best['plaintext'],
          exact_text=[''.join(abc[x] for x in b) for b in best['plaintext']], features=best['features'],
          input_sha256=row['input_sha256'], parent_sha256=manifest['parent_sha256'],
          protocol_sha256=manifest['protocol_sha256'], build_freeze_sha256=manifest['build_freeze_sha256'],
          runner_sha256=sha(Path(__file__)), utc=now(), **hashes))


def run(args):
    global STOP
    base = (ROOT / args.output).resolve()
    assert base.is_relative_to(ROOT) and 'generated' in base.parts
    actual_base = ROOT / 'results/b2_eye_a27/generated'
    assert bool(args.stand_in) == (base != actual_base), 'STAND_IN_REQUIRES_SEPARATE_OUTPUT'
    assert not args.pilot_supplied or args.stand_in
    workers = max(1, min(2, int(os.environ.get('LONGJOB_WORKERS', '2'))))
    verify_package()
    base.mkdir(parents=True, exist_ok=True)
    # An explicit terminal failed null build is not retried with a new parent/seed.
    if (base / 'RESULT.json').exists():
        result = read(base / 'RESULT.json')
        if result['label'] == 'NULL_BUILD_BLOCKED':
            return 2
    statepath = base / 'PROGRESS.json'
    state = read(statepath) if statepath.exists() else dict(completed_cases=[], session_history=[], partial_label='INCOMPLETE')
    session = dict(start_utc=now(), workers=workers, resumed_chunks=0, new_chunks=0)
    state['session_history'].append(session)
    start = time.monotonic()
    last = start

    def save(event):
        nonlocal last
        state.update(event=event, utc=now(), elapsed_session_seconds=time.monotonic() - start,
                     protocol_sha256=sha(R / 'EYE_RUN.md'), build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'))
        write(statepath, state)
        last = time.monotonic()
        print(canon(dict(event=event, case=state.get('current_case'),
                         completed_cases=state['completed_cases'], new_chunks=session['new_chunks'],
                         resumed_chunks=session['resumed_chunks'])), flush=True)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    save('AUTHENTICATING')
    authorization = authorize(args)
    provision()
    e = engine()
    save('NULL_PREPARATION')
    try:
        manifest = prepare(base, args, e, authorization)
    except BaseException as exc:
        write(base / 'RESULT.json', dict(label='NULL_BUILD_BLOCKED', error=repr(exc), utc=now(), search_started_this_session=False))
        state['partial_label'] = 'NULL_BUILD_BLOCKED'
        save('NULL_BUILD_BLOCKED')
        raise
    state['manifest_sha256'] = sha(base / 'MANIFEST.json')
    state['certification_sha256'] = manifest['certification_sha256']
    save('ALL_NULLS_CERTIFIED')
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers,
            mp_context=multiprocessing.get_context('spawn'), initializer=initialize_worker) as pool:
        for row in manifest['rows']:
            case = row['case']
            state['current_case'] = case
            inp = read(base / row['input'])
            partitions = [inp['supplied']] if inp['supplied'] is not None else [[a, b] for a in range(27) for b in range(27)]
            chunks, pending = {}, []
            for index, xy in enumerate(partitions):
                path = base / 'chunks' / case / f'{index:04d}.json'
                task = dict(chunk=index, input=str(base / row['input']), input_sha256=row['input_sha256'], fixed=xy + [-1] * 4)
                if path.exists() and path.with_suffix('.seal.json').exists():
                    seal = read(path.with_suffix('.seal.json'))
                    assert seal == dict(chunk_sha256=sha(path), input_sha256=row['input_sha256'],
                                        build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'))
                    chunk = read(path)
                    assert chunk['fixed'] == task['fixed'] and chunk['chunk'] == index
                    assert chunk['tested_words'] == e.countwords(27, inp['labels'], task['fixed'])
                    chunks[index] = chunk
                    session['resumed_chunks'] += 1
                else:
                    pending.append(task)
            op = base / 'outputs' / f'{case}.json'
            if op.exists() and op.with_suffix('.seal.json').exists() and not pending:
                output = read(op)
                seal = read(op.with_suffix('.seal.json'))
                assert seal['output_sha256'] == sha(op) and seal['input_sha256'] == row['input_sha256']
                assert output['chunk_hash'] == digest([chunks[i] for i in sorted(chunks)])
                if case not in state['completed_cases']:
                    state['completed_cases'].append(case)
                save('CASE_REUSED')
                continue
            state.update(completed_chunks=len(chunks), total_chunks=len(partitions))
            save('CASE_START')
            running = {}
            iterator = iter(pending)

            def submit():
                if STOP or (args.stop_after and time.monotonic() - start >= args.stop_after):
                    return
                task = next(iterator, None)
                if task is not None:
                    running[pool.submit(search_chunk, task)] = task
                    save('CHUNK_STARTED')

            for _ in range(workers):
                submit()
            while running:
                done, _ = concurrent.futures.wait(running, timeout=30, return_when=concurrent.futures.FIRST_COMPLETED)
                for future in done:
                    task = running.pop(future)
                    chunk = future.result()  # A native cap raises, never a rejection.
                    path = base / 'chunks' / case / f"{task['chunk']:04d}.json"
                    write(path, chunk)
                    write(path.with_suffix('.seal.json'), dict(chunk_sha256=sha(path), input_sha256=row['input_sha256'],
                          build_freeze_sha256=sha(R / 'BUILD_FREEZE.json')))
                    chunks[task['chunk']] = chunk
                    session['new_chunks'] += 1
                    state['completed_chunks'] = len(chunks)
                    save('CHUNK_COMPLETE')
                    if case == 'EYE' and chunk['best']:
                        alert(base, row, chunk['best'], manifest, chunk_sha256=sha(path))
                    submit()
                if time.monotonic() - last >= 60:
                    save('HEARTBEAT')
            if len(chunks) != len(partitions):
                state['partial_label'] = 'INCOMPLETE'
                save('STOPPED_CHECKPOINT')
                return 0
            finish_case(base, row, [chunks[i] for i in sorted(chunks)], manifest)
            if case not in state['completed_cases']:
                state['completed_cases'].append(case)
            save('CASE_SEALED')
            if STOP:
                state['partial_label'] = 'INCOMPLETE'
                save('STOPPED_CHECKPOINT')
                return 0
    outputs = [read(base / 'outputs' / f"{r['case']}.json") for r in manifest['rows']]
    if any(o['accepted_count'] for o in outputs[1:]):
        label = 'NULL_ACCEPTS'
    elif outputs[0]['accepted_count']:
        label = 'EYE_CANDIDATE'
    else:
        label = 'EYE_EMPTY'
    result = dict(label=label, mode=manifest['mode'], complete=True, nulls_empty=sum(o['accepted_count'] == 0 for o in outputs[1:]),
                  eye_accepted=outputs[0]['accepted_count'], outputs=outputs,
                  manifest_sha256=sha(base / 'MANIFEST.json'), protocol_sha256=sha(R / 'EYE_RUN.md'),
                  build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'), verified_decode=False, utc=now())
    write(base / 'RESULT.json', result)
    state['partial_label'] = label
    save('COMPLETE')
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--stand-in', type=Path)
    parser.add_argument('--pilot-supplied', action='store_true')
    parser.add_argument('--output', default='results/b2_eye_a27/generated')
    parser.add_argument('--gate-root', type=Path, default=JOB)
    parser.add_argument('--gate-certificate', type=Path, default=R / 'GATE_CERTIFICATE.json')
    parser.add_argument('--stop-after', type=float, default=0)
    args = parser.parse_args()
    try:
        return run(args)
    except BaseException as exc:
        base = (ROOT / args.output).resolve()
        if base.is_relative_to(ROOT) and 'generated' in base.parts:
            write(base / 'ERROR.json', dict(label='INCOMPLETE', error=repr(exc), utc=now()))
            if not (base / 'RESULT.json').exists() or read(base / 'RESULT.json')['label'] != 'NULL_BUILD_BLOCKED':
                write(base / 'RESULT.json', dict(label='INCOMPLETE', error=repr(exc), complete=False, utc=now()))
        raise


if __name__ == '__main__':
    sys.exit(main())
