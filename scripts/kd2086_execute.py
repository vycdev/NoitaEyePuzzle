"""Run sealed keyword practice and the one powered literal Eye screen."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import islice

from kd2086_menu import FROZEN, open_menu
from kd2086_run import (CELLS, DRAWS, IDENTITY, N, OUT, ROOT, WORK, check,
                        checkpoint, environment, historical, natural, nodes,
                        observations, passed, pin, rates, read, rename_bytes,
                        reset, scan, score_pair, stage_clock, tail, write)


def keyword_worker(shard):
    assert read(OUT/'STAGE1.json')['status'] == 'PASS'
    frozen = read(FROZEN)
    assert frozen['status'] == 'FROZEN' and frozen['eye_reads'] == 0
    ranks, _ = open_menu()
    deadline = stage_clock(2)
    windows = (frozen['cutoff'],)
    folder = WORK / 'keyword'
    folder.mkdir(exist_ok=True)
    files = []
    for size, lang in CELLS:
        for index in range(shard, 10, 2):
            check(deadline)
            path = folder / f'{size}-{lang}-{index}.json'
            if not path.exists():
                row = score_pair('keyword', size, lang, index, ranks, windows, deadline)
                write(path, row)
            files.append(pin(path))
        print('keyword', shard, size, lang, 'complete', flush=True)
    checkpoint(f'STAGE2_WORKER{shard}', status='PASS', shard=shard, cases=files,
               menu=frozen['menu'], nulls_per_case=DRAWS['keyword'], eye_reads=0)


def verify_pilot(rows, phase, window):
    assert len(rows) == 60
    assert {(r['sheet']['size'], r['sheet']['language'], r['sheet']['sheet']) for r in rows} == {
        (size, lang, i) for size, lang in CELLS for i in range(10)}
    expected_nulls = DRAWS[phase]
    for row in rows:
        for key in ('keyed', 'random_reset'):
            score = row[key][str(window)]
            nulls = score['null_histogram']
            assert sum(nulls.values()) == expected_nulls
            recreated = tail([int(v) for v, n in nulls.items() for _ in range(n)], score['coverage'])
            assert recreated['p'] == score['p'] and recreated['null_at_least'] == score['null_at_least']
        assert row['sheet']['doubles'] == [0,0] and row['sheet']['verified_cells'] == 1027
    return rates(rows, window)


def keyword_collect():
    stage_clock(2)
    frozen = read(FROZEN)
    workers = [read(OUT/f'STAGE2_WORKER{i}.json') for i in range(2)]
    assert all(row['status'] == 'PASS' and row['menu'] == frozen['menu'] for row in workers)
    cases = []
    for row in workers:
        for spec in row['cases']:
            assert pin(ROOT/spec['path']) == spec
            cases.append(read(ROOT/spec['path']))
    cases.sort(key=lambda row: tuple(row['sheet'][col] for col in ('size', 'language', 'sheet')))
    window = frozen['cutoff']
    natural_receipt = read(OUT/'STAGE1.json')
    assert verify_pilot(natural_receipt['cases'], 'natural', 32) == natural_receipt['rates']
    keyword_rates = verify_pilot(cases, 'keyword', window)
    checkpoint('STAGE2', status='PASS' if passed(keyword_rates) else 'UNPOWERED',
               cutoff=window, skipped_dev_reason='PASS1 passed at the frozen 32-clock cutoff',
               menu=frozen['menu'], null_draws=200, rates=keyword_rates, cases=cases,
               worker_cpu_seconds=sum(row['cpu_seconds'] for row in workers), eye_reads=0,
               audit='Recalculated 240 pilot p-values and both gate decisions from case histograms.')


def top_settings(glyphs, ranks, table, cutoff, metadata, maxima):
    count = sum(t < cutoff for t, _ in nodes())
    top = sorted(range(len(table)), key=lambda index: (-table[index], index))[:10]
    result = []
    for index in top:
        deck, advance = divmod(index, 82)
        advance += 1
        rank = ranks[deck*N:(deck+1)*N]
        bins = Counter((rank[g]-advance*t) % N
                       for g, (t, _) in islice(zip(glyphs, nodes(), strict=True), count))
        assert table[index] == sum(sorted(bins.values(), reverse=True)[:27])
        result.append(dict(**metadata(deck), deck_index=deck, advance=advance, coverage=table[index],
                           cells=count, fraction=table[index]/count,
                           menu_adjusted_p=(1+sum(v >= table[index] for v in maxima))/(1+len(maxima)),
                           rank_hex=rank.hex(), reset_hex=bytes(reset(rank, advance)).hex()))
    return result


def eye_screen():
    deadline = stage_clock(3, 'one fixed literal screen per powered menu')
    natural_receipt = read(OUT/'STAGE1.json')
    keyword_receipt = read(OUT/'STAGE2.json')
    assert natural_receipt['status'] != 'PASS' or passed(natural_receipt['rates'])
    assert keyword_receipt['status'] != 'PASS' or passed(keyword_receipt['rates'])
    frozen = read(FROZEN)
    assert frozen['cutoff'] == keyword_receipt['cutoff']
    panels = {}
    if natural_receipt['status'] == 'PASS':
        maps = historical.family('F')
        panels['F'] = (natural(), natural_receipt['cutoff'],
                       lambda i: dict(digit_order=maps[i][0], direction_order=maps[i][1]))
    if keyword_receipt['status'] == 'PASS':
        ranks, rows = open_menu()
        assert pin(OUT/'MENU.jsonl') == keyword_receipt['menu']
        panels['keyword'] = ranks, frozen['cutoff'], lambda i: dict(source=rows[i]['source'])
    if not panels:
        checkpoint('STAGE3', status='SKIPPED_UNPOWERED', eye_reads=0)
        return
    sources = read(OUT/'PROTOCOL.json')['source_pins']
    for spec in sources:
        assert pin(ROOT/spec['path']) == spec
    checkpoint('EYE_RELEASE', status='FROZEN', panels={
                   name: dict(cutoff=cutoff, ranks_sha256=sha256(ranks).hexdigest())
                   for name, (ranks, cutoff, _) in panels.items()},
               source=pin(ROOT/'scripts/kd2086_execute.py'),
               stage1=pin(OUT/'STAGE1.json'), stage2=pin(OUT/'STAGE2.json'), menu=pin(FROZEN),
               relabellings=2000, tail_rule='Plus one, ties included, strict p<.01 per menu maximum',
               prediction='High early reset-residue concentration for independently powered literal menus',
               prior_information='All-nine published lengths, tree, equality and zero doubles. Stage 0 historical score replay only.',
               eye_reads=0)
    check(deadline)
    bodies, eye_pin = historical.load_eyes()
    assert eye_pin == read(OUT/'STAGE0.json')['archived']['eye_input']
    assert historical.inventory(bodies) == dict(glyphs=1027, labels=83, doubles=0)
    glyphs = observations(bodies)
    perm = rename_bytes(('eye',), 2000)
    results = {}
    for name, (ranks, cutoff, metadata) in panels.items():
        print('Eye screen', name, len(ranks)//N, 'decks', flush=True)
        values, table = scan(glyphs, ranks, (cutoff,), IDENTITY+perm, deadline=deadline, table=True)
        maxima = [row[0] for row in values[1:]]
        summary = tail(maxima, values[0][0])
        top = top_settings(glyphs, ranks, table, cutoff, metadata, maxima)
        assert top[0]['coverage'] == summary['coverage']
        results[name] = dict(cutoff=cutoff, **summary, top10=top, hit=summary['p'] < .01)
        checkpoint(f'STAGE3_{name}_RESULT', status='HIT' if results[name]['hit'] else 'NO_HIT',
                   result=results[name], eye_input=eye_pin, permutations_sha256=sha256(perm).hexdigest())
    checkpoint('STAGE3', status='HIT' if any(row['hit'] for row in results.values()) else 'NO_HIT',
               results=results, unused_panels=['F2']+([] if 'keyword' in panels else ['keyword']),
               eye_reads=1, eye_input=eye_pin, permutations_sha256=sha256(perm).hexdigest(),
               reader_runs=0, language_scores=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('worker0', 'worker1', 'collect', 'eyes'))
    args = parser.parse_args()
    environment(WORK/'tmp')
    if args.action.startswith('worker'):
        keyword_worker(int(args.action[-1]))
    elif args.action == 'collect':
        keyword_collect()
    else:
        eye_screen()


if __name__ == '__main__':
    main()
