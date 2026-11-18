"""Adjudicate pilot advancement and preserve its required matched null."""
from cr1413_common import OUT, ROOT, begin, checkpoint, load, setup, verify
from cr1413_run import DECISIONS, any_return, main_ladder, one, passes


def main():
    setup()
    checks = load(OUT / 'STAGE1.json')
    verify(checks['inputs'])
    seal = load(OUT / 'INPUTS.json')
    verify(seal['protocol'])
    protocol = load(OUT / 'PROTOCOL.json')
    for spec in [protocol['writer'], *protocol['code']]:
        verify(spec)
    original = load(OUT / 'STAGE2.json')
    rows = [load(OUT / f'RUN_en0_7_16_{arm}.json') for arm in ('base', 'ties')]
    for row in rows:
        verify(row['output_seal'])
    certified = [rule for rule in DECISIONS if passes(rows[1], rule)]
    advance = original['status'] == 'ADVANCE' or bool(certified)
    checkpoint('PILOT_DECISION', advance=advance, original=original['status'],
               tied_certified_rules=certified, base_depth=original['base_depth'],
               tie_depth=original['tie_depth'])
    if advance:
        main_ladder(seal, protocol, rows)
    else:
        begin('STAGE3_BEGIN')
        returned = any_return(rows)
        null = one(seal, protocol, 'null', returned, True) if returned else None
        checkpoint('STAGE3', status='PILOT_STOP', run_count=0, null_rung=returned,
                   null=None if null is None else null['output_seal'])


if __name__ == '__main__':
    main()
