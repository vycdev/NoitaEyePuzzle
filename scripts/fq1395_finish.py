"""Verify task-owned evidence and seal the ignored FREQ83 bulk manifest."""
from fq1395_run import BULK, HIST, RECEIPTS, ROOT, checkpoint, jsonlines, pin, read, save, verify_pin


def main():
    build = read(RECEIPTS/'BUILD.json')
    for name in ('original', 'resized', 'original_source', 'resized_source', 'capacity_diff'):
        expected = build[name]
        verify_pin(ROOT/expected['path'], expected)
    if 'evaluation_dependency' in build:
        expected = build['evaluation_dependency']
        verify_pin(ROOT/expected['path'], expected)

    freeze = read(RECEIPTS/'FREEZE.json')
    for expected in [freeze['r2_rule'], *freeze['corpus_tables'].values()]:
        verify_pin(ROOT/expected['path'], expected)
    for pair in freeze['crib_cases'].values():
        for expected in pair.values():
            verify_pin(ROOT/expected['path'], expected)
    for seal in RECEIPTS.glob('SEAL_*.json'):
        for expected in read(seal)['files']:
            verify_pin(ROOT/expected['path'], expected)
    if (RECEIPTS/'REPLAY29.json').exists():
        expected = read(RECEIPTS/'REPLAY29.json')['historical_log']
        verify_pin(ROOT/expected['path'], expected)

    comparisons = {}
    for tag in ('en0', 'en1', 'fi0', 'null_en0'):
        source = HIST/('SEAL_DECODE_'+tag+'.json')
        historical = read(source)
        comparisons[tag] = dict(receipt=pin(source), cap_seconds=historical['cap'],
                                known_characters=449, nodes=historical['nodes'],
                                nodes_per_second=historical['nodes']/historical['elapsed_seconds'],
                                distinct_certificates=historical['distinct_texts'])
    save('HISTORICAL29',comparisons)
    files = [BULK/'decode', BULK/'fq1395_decode.cpp']
    for pattern in ('inputs/*', 'outputs/*', 'tmp/*.log'):
        files.extend(path for path in BULK.glob(pattern) if path.is_file())
    save('BULK_MANIFEST',dict(files=[pin(path) for path in sorted(files)],
                              reproduction='results/freq83_1395_20261118/REPRODUCE.md'))
    active = set()
    count = 0
    for entry in jsonlines(RECEIPTS/'CHILDREN.jsonl'):
        pid = entry['pid']
        if entry['event']=='launch':
            assert not active and pid not in active
            active.add(pid)
            count += 1
        else:
            active.remove(pid)
    assert not active
    checkpoint('CLOSE',status='PASS',stage_checkpoints=sorted(
        path.name for path in RECEIPTS.glob('STAGE[0-3].json')),
        byte_pins_verified=True, serialized_solver_children_reaped=count,
        historical_replay_separately_reaped=True,
        synthetic_only=True, eye_access=False, recovery_gate_credit=False,
        long_job_requested=False)


if __name__ == '__main__':
    main()
