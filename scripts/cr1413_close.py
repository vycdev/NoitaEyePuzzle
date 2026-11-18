"""Collect compact independent counts and the task-local bulk manifest."""
from cr1413_common import DEV_CASES, FRESH, GUARD, OUT, ROOT, WORK, begin, checkpoint, load, pin, setup, verify
from cr1413_run import DECISIONS, count_ladder


def main():
    setup()
    begin('STAGE4_BEGIN')
    protocol = load(OUT / 'PROTOCOL.json')
    stage = load(OUT / 'STAGE3.json')
    sources = {book['id'] for book in protocol['books']}
    source_paths = [FRESH / 'FRESH_CHOICE.json', GUARD / 'FRESH_SOURCES.json']
    for path in source_paths:
        assert not sources & {book['id'] for book in load(path)['books']}
    rows = [load(path) for path in sorted(OUT.glob('RUN_*.json'))]
    for row in rows:
        sealed = load(ROOT / verify(row['output_seal'])['path'])
        for spec in sealed['artifacts']:
            path = ROOT / spec['path']
            assert path.resolve().is_relative_to(WORK.resolve())
            verify(spec)
    pilot = [row for row in rows if row['fraction'] == '7_16' and row['case'] != 'null']
    ladder = [row for row in rows if row['case'] in DEV_CASES and row['fraction'] != '7_16']
    nulls = [row for row in rows if row['case'] == 'null']
    assert len(pilot) == 2 and len(ladder) == stage['run_count'] and len(nulls) <= 1
    null = nulls[0] if nulls else None
    if stage.get('null_rung'):
        assert null and null['fraction'] == stage['null_rung']
    counts = count_ladder(ladder)
    assert stage.get('counts', counts) == counts
    winners = []
    for fraction in ('1_4', '3_8'):
        tied, untied = (counts[fraction][arm] for arm in ('ties', 'base'))
        for rule in DECISIONS:
            upper = 4-untied['tested']+untied['rules'][rule]['returns']
            if tied['rules'][rule]['pass98'] >= 2 and upper <= 1 and null and null['null_clean']:
                winners.append(dict(fraction=fraction, rule=rule))
    result = 'WIN' if winners else stage['status']
    if result == 'WIN' and not winners:
        result = 'INCOMPLETE' if stage['dropped'] else 'NEGATIVE'
    bulk = []
    for path in sorted(WORK.rglob('*')):
        if path.is_file() and not set(path.relative_to(WORK).parts) & {
            '.gitignore', 'tmp', 'cache',
        }:
            bulk.append(pin(path))
    checkpoint('BULK_MANIFEST', files=bulk,
               regeneration=pin(OUT / 'REPRODUCE.md'))
    outcome = checkpoint('STAGE4', status=result, winners=winners,
                         readable_synthetic=sum(row['readable'] for row in rows),
                         total_native_seconds=sum(row['native']['elapsed_seconds'] for row in rows),
                         counts=counts, null=null, source_exclusions=[pin(path) for path in source_paths],
                         bulk_manifest=pin(OUT / 'BULK_MANIFEST.json'))
    print('OUTCOME', outcome['status'], 'READABLE', outcome['readable_synthetic'], flush=True)


if __name__ == '__main__':
    main()
