"""Rebuild the literal-deck inputs and replay the sealed synthetic sheets."""
from functools import cache
import json
from pathlib import Path
import sys

import kf2088_run as history
import kr2090_pool as recipes
import kr2090_power as sheets
import kr2090_precheck as previous
import kr2090_scan as scorer

ROOT = history.ROOT
OUT = ROOT/'results/keydeckjob_2091_20261129'
WORK = OUT/'generated'
PRIOR = ROOT/'results/keydeckrest_2090_20261129'


def use_workspace(work=WORK):
    """Retarget generated outputs of the unchanged 2090 helpers in this process."""
    history.environment(work/'tmp')
    recipes.WORK = scorer.WORK = previous.WORK = work
    recipes.INPUT = scorer.INPUT = previous.INPUT = work/'recipes'
    scorer.LIBRARY = work/'kr2090.dylib'
    # These loaders verify and parse the same held-out books for every sheet.
    history.pilot_books = cache(history.pilot_books)


def verify_recipes(limit):
    saved = history.read(PRIOR/'POOL.json')['recipe_inputs']
    try:
        return [history.verify(pin, recipes.INPUT/Path(pin['path']).name) for pin in saved]
    except (OSError, ValueError):
        recipes.prepare(limit)
        return [history.verify(pin, recipes.INPUT/Path(pin['path']).name) for pin in saved]


def verify_archive(path):
    saved = history.read(PRIOR/'POOL.json')
    rebuilt = previous.verify_rebuilt(path)
    assert rebuilt == saved['rebuilt_menu']
    replay = history.read(PRIOR/'REPLAY_2088.json')
    old = history.read(history.OUT/'STAGE2.json')
    assert replay['status'] == 'PASS' and replay['maximum'] == old['result']['coverage'] == 132
    assert replay['top10'] == old['top10']
    assert replay['checked_settings'] == 19_723 * 82
    assert replay['menu']['sha256'] == rebuilt['menu_sha256']
    assert replay['packed']['sha256'] == rebuilt['packed_sha256']
    packed = path.read_bytes()
    for row in replay['top10']:
        _, ranks = recipes.recipe.RECORD.unpack_from(
            packed, row['deck_index'] * recipes.recipe.RECORD.size)
        assert list(ranks) == row['rank']
        assert history.old.reset(ranks, row['advance']) == row['reset']
    return dict(rebuilt, maximum=132, denominator=179, archived_settings=19_723 * 82,
                checked_reset_orders=10, archived_receipt=history.pin(PRIOR/'REPLAY_2088.json'),
                basis='Sealed score receipt and regenerated menu; glyphs were not opened.')


def checked_case(pool, ordinal, limit, manifests):
    case = sheets.Case(pool, ordinal, limit)
    # Reader site tuples are serialized as arrays in the original manifest.
    actual, expected = json.loads(json.dumps(case.manifest)), manifests[ordinal]
    differences = [key for key in actual.keys() | expected.keys()
                   if actual.get(key) != expected.get(key)]
    if differences:
        raise ValueError(f'Sheet replay mismatch at ordinal {ordinal}: {sorted(differences)}')
    return case


def plant_scores(case, pool):
    # A second fixed presentation changes glyph names in BOTH the sheet and deck.
    # The two coordinate systems must give exactly the same scores at all advances.
    rank, _ = pool.ranks(case.manifest['deck_indices'][:1])
    glyphs = case.glyphs[0]
    rename = scorer.renames(1, 'kj2091-v1', 'plant-label-parity', case.ordinal)[0]
    renamed_rank = bytearray(scorer.N)
    for glyph, renamed in enumerate(rename):
        renamed_rank[renamed] = rank[glyph]
    original = [scorer.independent(glyphs, rank, d) for d in range(1, scorer.N)]
    renamed_glyphs = scorer.design(glyphs, [rename])
    alternate = [scorer.independent(renamed_glyphs, renamed_rank, d)
                 for d in range(1, scorer.N)]
    assert original == alternate
    advance = case.manifest['advances'][0]
    assert original[advance-1] == case.witness[0]
    return dict(label=case.label, own_setting=original[advance-1], own_deck_maximum=max(original),
                best_advance=original.index(max(original))+1,
                relabel_sha256=history.digest(rename))


def main():
    use_workspace()
    start = history.read(OUT/'START.json')
    limit = start['awake']+1800
    history.tick(limit)
    verify_recipes(limit)
    scorer.build()
    began, cpu = history.awake(), history.cpu()
    with scorer.Pool() as pool:
        indexed = history.awake()-began, history.cpu()-cpu
        assert pool.count == scorer.TOTAL
        log = (WORK/'intake.log').read_text().splitlines()
        rows = [line for line in log if line.startswith('group,declarations,') or
                (len(line) > 1 and line[0] in '1234567' and line[1] == ',')]
        tally_path = WORK/'pool.csv'
        tally_path.write_text('\n'.join(rows)+'\n')
        actual, expected = previous.tally(tally_path), history.read(PRIOR/'POOL.json')
        for key in ('totals', 'shards', 'differences'):
            assert actual[key] == expected[key], f'Pool {key} changed'
        history.write(OUT/'POOL_REPLAY.json', dict(actual, status='PASS', utc=history.utc()))
        archive = verify_archive(WORK/'native-replay.bin')
        history.write(OUT/'ARCHIVE_REPLAY.json', archive)
        if not previous.old.PACKED.exists():
            packed = b''.join(rank for _, rank in recipes.recipe.RECORD.iter_unpack(
                (WORK/'native-replay.bin').read_bytes()))
            previous.old.PACKED = WORK/'historical-menu.ranks'
            previous.old.PACKED.write_bytes(packed)
        parity = previous.compare(limit)
        manifests = [row['manifest'] for row in history.read(PRIOR/'SHEETS.json')['pairs']]
        assert len(manifests) == 60
        plants, validation = [], None
        for ordinal in range(len(manifests)):
            case = checked_case(pool, ordinal, limit, manifests)
            plants.append(plant_scores(case, pool))
            if ordinal == 0:
                validation = case
        misses = [row for row in plants if row['own_setting'] <= 140]
        assert len(misses) == 1 and misses[0]['label'].startswith('16-en-')
        history.write(OUT/'SHEET_REPLAY.json', dict(status='PASS', pairs=len(plants),
                      manifest=history.pin(PRIOR/'SHEETS.json'), plants=plants,
                      historic_140_miss=misses[0], native_parity=parity))
        draws = [scorer.renames(1, 'validation', validation.label, i)[0] for i in (0, 1)]
        began, cpu = history.awake(), history.cpu()
        result = pool.full(scorer.design(validation.glyphs[-1], draws), limit)
        scan = history.awake()-began, history.cpu()-cpu
        assert result['index'] == scorer.TOTAL
        assert result['scores'] == [138, 137]
    print('STAGE 0 SCANS COMPLETE', flush=True)
    history.write(WORK/'TIMING.json', dict(index_awake_seconds=indexed[0],
                  index_cpu_seconds=indexed[1], batch_awake_seconds=scan[0],
                  batch_cpu_seconds=scan[1], batch_maxima=result['scores'],
                  batch_per_null_awake_seconds=scan[0]/2, cpu_seconds=history.cpu(),
                  finished_utc=history.utc(), elapsed_awake=history.awake()-start['awake']))


if __name__ == '__main__':
    sys.exit(main())
