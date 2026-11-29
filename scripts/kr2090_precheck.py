"""Replay the archived deck menu and benchmark a full synthetic relabelling."""
import csv
from hashlib import sha256
from random import Random
import subprocess
import sys

from kr2090_pool import INPUT, OUT, ROOT, WORK, describe, prepare, recipe, word_lists
from kr2090_scan import (ADVANCES, IDENTITY, N, TOTAL, Pool, build, design, renames, scan, seed)
import kf2088_run as old

LEDGER = ('notes/IDEAS.md', 'data/research-map.json', 'notes/EYE_FACTS.md')
EXPECTED = dict(declarations=68_453_494, exact=34_584_717, archived=3_000,
                screened=19_723, rest=TOTAL)


def verify_rebuilt(selected):
    origins = old.read(INPUT/'origins.json')
    words, frequent = word_lists()
    digest, packed = sha256(), sha256()
    for i, (order, rank) in enumerate(recipe.RECORD.iter_unpack(selected.read_bytes())):
        row = dict(index=i, rank=rank.hex(), source=describe(order, origins, words, frequent))
        digest.update((old.json.dumps(row, ensure_ascii=False, separators=(',', ':'))+'\n').encode())
        packed.update(rank)
    frozen = old.read(old.OUT/'PROTOCOL.json')
    assert i+1 == frozen['menu_cap']
    assert digest.hexdigest() == frozen['menu']['sha256']
    assert packed.hexdigest() == frozen['packed']['sha256']
    return dict(menu_sha256=digest.hexdigest(), packed_sha256=packed.hexdigest())


def tally(path):
    rows = list(csv.DictReader(path.read_text().splitlines()))
    assert len(rows) == 7
    archive = old.read(old.OUT/'MENU_BUILD.json')
    for label, row in zip(recipe.GROUPS, rows, strict=True):
        assert int(row['group']) == recipe.GROUPS.index(label)+1
        previous = archive['by_source'][label]
        for key, name in (('declarations', 'before'), ('exact', 'unique'), ('archived', 'overlap')):
            if int(row[key]) != previous[name]:
                print('Historical source count mismatch', label, key, row[key], previous[name],
                      flush=True)
        assert int(row['exact']) == (int(row['archived'])+int(row['screened'])+int(row['rest']))
        row['source'] = label
    for row in rows:
        for key in ('group', *EXPECTED):
            row[key] = int(row[key])
    actual = {key: sum(row[key] for row in rows) for key in EXPECTED}
    delta = {key: actual[key]-EXPECTED[key] for key in EXPECTED}
    if any(abs(delta[key])/EXPECTED[key] > .001 for key in EXPECTED):
        raise ValueError(f'Pool count mismatch above 0.1%: {delta}')
    assert not any(delta.values()), delta
    return dict(totals=actual, differences=delta, shards=rows,
                shard_hash_bytes='83 raw rank bytes per deck in first declaration order')


def compare(limit):
    from unittest.mock import patch

    prior = old.PACKED.read_bytes()
    ranks = prior[:100*N]+b''.join(
        bytes(Random(seed('parity-ranks', i)).sample(IDENTITY, N)) for i in range(100))
    comparisons = 0
    tested_floors = 0
    old.old.compile_library(old.SCORE, WORK/'score.dylib')
    with patch.object(old, 'WORK', WORK):
        for i in range(10):
            size, lang = old.CELLS[i%6]
            cipher, _ = old.make_pair(size, lang, i, ranks, limit, 'kr2090-parity')
            glyphs = old.old.observations(cipher[i%2])
            perms = [IDENTITY, *renames(1, 'parity', i)]
            rows = design(glyphs, perms)
            actual, tables = scan(rows, ranks, table=True)
            for j, perm in enumerate(perms):
                expected, orig = old.scan(glyphs, ranks, perm, limit, table=True)
                segment = len(orig)
                assert expected[0][0] == actual[j]
                assert bytes(orig) == tables[segment*j:segment*(j+1)]
                comparisons += segment
            for cutoff in (127, 132, 138, 145):
                vals, _ = scan(rows, ranks, cutoffs=[cutoff]*2)
                assert [v >= cutoff for v in vals] == [v >= cutoff for v in actual]
                tested_floors += len(actual)
    return dict(compared_settings=comparisons, cutoff_decisions=tested_floors,
                synthetic_roundtrips=10)


def benchmark(limit):
    initial = old.awake(), old.cpu()
    with Pool() as pool:
        indexed = old.awake()-initial[0], old.cpu()-initial[1]
        assert pool.count == TOTAL
        replay = verify_rebuilt(WORK/'native-replay.bin')
        # Sample actual ranks across all seven source streams before scoring.
        indices = Random(seed('constructor-audit')).sample(range(TOTAL), 200)
        ranks, orders = pool.ranks(indices, include_ids=True)
        words, frequent = word_lists()
        origins = old.read(INPUT/'origins.json')
        constructor_checks = 0
        for i, order in enumerate(orders):
            group = order//recipe.STRIDE
            if group < 4:
                continue
            r = describe(order, origins, words, frequent)
            spelling, mode = (r[4], r[3]) if group == 6 else (r[3], r[2])
            assert old.old.rank_map(recipe.old_menu.recast(spelling, mode)) == ranks[i*N:(i+1)*N]
            constructor_checks += 1
        pair, manifest = old.make_pair(16, 'en', 0, ranks, limit, 'kr2090-benchmark')
        rows = design(old.old.observations(pair[1]), renames(1, 'benchmark'))
        began = old.awake(), old.cpu()
        result = pool.full(rows, limit)
        wall, used = old.awake()-began[0], old.cpu()-began[1]
        assert result['index'] == TOTAL
    return dict(workers=2, benchmark_sheet=manifest, maximum=result['scores'][0],
                indexed_awake_seconds=indexed[0], indexed_cpu_seconds=indexed[1],
                rank_and_score_awake_seconds=wall, rank_and_score_cpu_seconds=used,
                end_to_end_awake_seconds=indexed[0]+wall,
                end_to_end_cpu_seconds=indexed[1]+used,
                settings_per_cpu_second=TOTAL*ADVANCES/used,
                decks_per_awake_second=TOTAL/wall, rebuilt_menu=replay,
                independent_constructor_checks=constructor_checks)


def main():
    old.environment(WORK/'tmp')
    start = old.read(OUT/'START.json')
    limit = start['awake']+start['stage0_seconds']
    old.tick(limit)
    assert old.read(OUT/'REPLAY_2088.json')['status'] == 'PASS'
    inputs = old.read(WORK/'INPUT_PINS.json')['pins']
    for spec in inputs:
        old.verify(spec)
    pool = tally(WORK/'pool.csv')
    pool['rebuilt_menu'] = verify_rebuilt(WORK/'rebuilt-menu.bin')
    old.write(OUT/'POOL.json', dict(pool, recipe_inputs=inputs, utc=old.utc(),
                                    historical_build=old.pin(old.OUT/'MENU_BUILD.json')))
    old.write(OUT/'STAGE0_START.json', dict(utc=start['utc'], limit_awake=limit, ledger=LEDGER,
                                           prior_full_pool_screen_found=False))
    build()
    parity = compare(limit)
    old.write(OUT/'PARITY.json', dict(parity, utc=old.utc(), awake_seconds=old.awake()-start['awake']))
    print('Batched parity passed. Starting full-pool synthetic timing.', flush=True)
    timing = benchmark(limit)
    old.write(OUT/'STAGE0.json', dict(status='PASS', utc=old.utc(),
                                      awake_seconds=old.awake()-start['awake'], parity=parity,
                                      compiled_and_scored_cpu_seconds=old.cpu(), timing=timing,
                                      pool_build_cpu_seconds=old.read(WORK/'POOL_RUN.json')['cpu_seconds'],
                                      input_prep_cpu_seconds=old.read(WORK/'INPUT_PINS.json')['cpu_seconds']))
    print(timing, flush=True)


if __name__ == '__main__':
    main()
