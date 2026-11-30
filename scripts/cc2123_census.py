"""Run the preregistered opening-only census on the six archived twins."""
from collections import deque
from random import Random
import sys
from time import process_time, sleep

from cc2123_common import (
    ORDER, OUT, ROOT, SHEETS, SIZES, TWINS, WORK, awake, begin, launch, pin, prepare,
    python_worker, read, reap, seed, stamp, stop, write,
)
from cc2123_opening import COUNT_CAP, Census, brute, make_case, projection_backbone, verify_opening
from jl1966_cases import pattern, rotate
from cz1759_model import prefix_lengths
from dr2012_model import N, SPACE

SIZE_CPU = 118


def prereg():
    target = OUT / 'PREREG.json'
    if target.exists():
        return read(target)
    return stamp('PREREG', status='FROZEN_BEFORE_CENSUS',
                 input='Only the first 30 glyph and crib cells of each body. Shared nodes within the published fork tree. Unit advance. One legal Separator move. No supplied deck, reader or width.',
                 rotation='Represent every key with space at zero. Counts refer to distinct complete pull rows in that gauge; the physical space site can be any of 83 slots.',
                 projection='Deduplicate complete pull rows across all existential deck and reader completions. Stop at 10000 distinct certified rows. Use proof or counterexamples for the backbone.',
                 sizes=SIZES, cpu_s_per_size=SIZE_CPU, count_cap=COUNT_CAP, workers=2,
                 baseline='At least five supplied-move br2061 reads with 24 scrambled cards, followed by at least five 1027/1027 co2012 names.',
                 branch_A='At least four of the six true-size projections are unique, or at least four have an exact count at most 2000. Run Stage 2 only under branch A.',
                 branch_B='Otherwise stop. Report free wires and uncertainty, without another proposer.',
                 stage2=dict(sizes=SIZES, move_cap_per_size=2000, cpu_s_per_sheet=2400,
                             exact_replay_bodies=9, named_minimum=1007, judging='Step 2099 seven-CPU-second repair restart ranked by em2064-v1 exact S. Reserve time for K24 repair of the top three and co2012 naming. Use stable round robin across sizes if work exceeds the cap.',
                             deck_seed='Fix proved reset cards, fill the remaining slots with a ticket-seeded permutation of the unused glyphs.',
                             development='Six archived twins',
                             fresh='Two English and two Finnish nine-body plants from four previously unused public books with sizes 8–16 withheld and zero doubles.',
                             controls='Tree-preserving shuffle and archived 2100 W4. Any validated legal full key disqualifies. A cap is unresolved.',
                             bar='At least 3/4 fresh reads including English, and no exact replay key on either control.',
                             P39='Only after a passing pilot, preregister and seal four fresh plants (2 EN/2 FI), W4, tree shuffle and glyph shuffle. Do not run.'),
                 stage1_sources=[pin(ROOT / 'scripts' / name) for name in (
                     'cc2123_opening.py', 'cc2123_census.py', 'sb2005_model.py', 'jl1966_model.py',
                     'jc1962_model.py', 'mf1956_model.py', 'cm1959_model.py')],
                 inputs=[pin(TWINS/'PREREG.json'), pin(ROOT/'results/sizefreecrib_2097_20261129/PORTFOLIO_PLAN.json'),
                         pin(ROOT/'results/symbreak_2005_20261128/FREEZE.json')])


def toy_cases():
    rng = Random(seed('opening', 'toys'))
    for i in range(12):
        n = 5 + (i % 3)
        width = 2 + (i // 3 % 2)
        sites = [2, 0] if n == 5 else [2, 4, 0]
        rotation = rng.sample(range(n), width)
        move = list(range(n))
        for d, s in zip(rotation, rotation[1:] + rotation[:1], strict=True):
            move[d] = s
        if move.index(n - 1) in sites:
            move = list(range(n))
            shift = list(range(1, width + 1))
            for d, s in zip(shift, shift[1:] + shift[:1], strict=True):
                move[d] = s
        deck = rng.sample(range(n), n)
        common = [0, len(sites) - 1]
        prefixes = [common + rng.choices(range(len(sites)), k=(i % 5)) for _ in range(3)]
        glyphs = []
        for crib in prefixes:
            state = deck[:]
            row = []
            for token in crib:
                row.append(state[sites[token]])
                state = state[1:] + state[:1]
                if token == len(sites) - 1:
                    state = [state[j] for j in move]
            glyphs.append(row)
        if i in (3, 9):
            glyphs[0][1] = glyphs[0][0]
        yield make_case(glyphs, prefixes, n, len(sites), width)


def toy_audit(end):
    rows = []
    for item in toy_cases():
        reference = brute(item)
        census = Census(item, end, 60)
        try:
            got = census.measure(keep_moves=True)
        finally:
            census.close()
        assert got['status'] == ('SAT' if reference else 'UNSAT')
        assert got['count_status'] == 'EXACT' and got['count'] == len(reference)
        assert set(got.get('moves', [])) == set(reference)
        if reference:
            expected = projection_backbone(deck for decks in reference.values() for deck in decks)
            assert got['forced_cards'] == expected and got['forced_wires'] == projection_backbone(reference)
            assert not got['unresolved_cards'] and not got['unresolved_wires']
        rows.append(dict(cards=item['n'], moved=item['width'], moves=len(reference),
                         distinct_deck_move_pairs=sum(len(decks) for decks in reference.values()),
                         forced_cards=len(got.get('forced_cards', {})), forced_wires=len(got.get('forced_wires', {}))))
    return rows


def intake():
    packets = WORK / 'openings'
    packets.mkdir(exist_ok=True)
    truths = {}
    for label in ORDER:
        raw = read(SHEETS / f'{label}.json')
        origin = read(TWINS / 'PREREG.json')['opened'][label]['twin']
        packet = read(ROOT / origin['path'])
        prefixes = [line[:30] for line in raw['plain']]
        crib, names = pattern(prefixes, SPACE)
        glyphs = raw['glyphs']
        assert prefix_lengths(glyphs) == prefix_lengths(raw['plain'])
        assert glyphs == packet['ciphertext'] and crib == packet['pattern']
        path = packets / f'{label}.json'
        # No full ciphertext or planted width is exported to the census worker.
        write(path, make_case(glyphs, crib, N, SPACE + 1, 0))
        truth = raw['key']
        absent = sorted(set(range(SPACE)) - set(names.values()))
        missing = sorted(set(range(SPACE)) - set(names), key=truth['sites'].__getitem__)
        names.update(zip(missing, absent, strict=True))
        renamed_sites = [0] * (SPACE+1)
        for letter, alias in names.items():
            renamed_sites[alias] = truth['sites'][letter]
        normal = rotate(dict(q=truth['physical'], sites=renamed_sites,
                             separator_row=truth['row'], plaintext=crib), truth['sites'][SPACE])
        size = sum(p != q for p,q in enumerate(normal['separator_row']))
        verify_opening(read(path) | {'width': size}, normal['q'], normal['sites'], normal['separator_row'])
        truths[label] = (size, normal)
    return packets, truths


def verify_plant_constraints(packets, truths, end):
    """Check the planted assignments in separate solvers with no learned-state transfer."""
    for label, (width, key) in truths.items():
        case = read(packets / f'{label}.json') | {'width': width}
        census = Census(case, end, 25)
        try:
            model = census.model
            q, sites, pull = [tuple(key[field]) for field in ('q', 'sites', 'separator_row')]
            assert all(v in row for row, v in zip(model.moves, pull, strict=True))
            assumptions = [row[v] for row, v in zip(model.reset_map, q, strict=True)]
            assumptions.extend(row[v] for row, v in zip(model.site, sites, strict=True))
            assumptions.extend(census.wire_literals(pull))
            assert census.solve(assumptions=assumptions) == (q, sites, pull)
        finally:
            census.close()


def worker(path, width, end, folder):
    case = read(path) | {'width': width}
    census = Census(case, end, SIZE_CPU)
    try:
        result = census.measure()
        result.update(cpu_s=round(process_time() - census.start, 6), solve_slices=census.total_calls)
        write(folder / f'{path.stem}-{width}.json', result)
    finally:
        census.close()


def launch_grid(packets, end):
    folder = WORK / 'census'
    folder.mkdir(exist_ok=True)
    rows = {label: {} for label in ORDER}
    jobs = {}
    queue = deque((label, size) for size in SIZES for label in ORDER)
    try:
        while queue or jobs:
            while queue and len(jobs) < 2 and awake() < end:
                label, size = queue.popleft()
                path = packets / f'{label}.json'
                tag = f'{label}-{size}'
                argv = python_worker('cc2123_census.py', path, size, end, folder)
                jobs[(label, size)] = launch(argv, folder, tag)
            if not jobs:
                break
            for (label, size), job in list(jobs.items()):
                receipt = reap(job, end)
                if receipt is None:
                    continue
                del jobs[(label,size)]
                info = read(folder / f'{label}-{size}.json')
                if info is None and awake() < end:
                    raise RuntimeError(job[2].read_text()[-2000:])
                rows[label][size] = (info or dict(status='UNKNOWN', count_status='CLOCK_STOP', count=0)) | {
                    'accounted_cpu_s': receipt['cpu_s']}
                write(OUT / 'STAGE1_PROGRESS.json', rows)
                print(label, size, rows[label][size]['status'], rows[label][size]['count'], flush=True)
            if jobs:
                sleep(.15)
    finally:
        for job in jobs.values():
            stop(job)
    return rows, list(queue)


def main():
    prepare()
    if len(sys.argv) > 1:
        from pathlib import Path
        path, width, end, folder = sys.argv[1:]
        worker(Path(path), int(width), float(end), Path(folder))
        return
    if read(OUT / 'STAGE0.json')['status'] != 'PASS':
        raise SystemExit('Stage 0 did not meet the true-input baseline.')
    end = begin('STAGE1', 3600)
    prereg()
    stamp('STAGE1_TOYS', status='PASS', cases=toy_audit(end))
    packets, truths = intake()
    verify_plant_constraints(packets, truths, end)
    stamp('STAGE1_PLANTED_AUDIT', status='PASS', opening_replays=6,
          pinned_formula_accepts=6, solver_inputs={label: pin(packets / f'{label}.json') for label in ORDER})
    rows, unstarted = launch_grid(packets, end)
    summaries = {}
    for label, (size, key) in truths.items():
        normalized = key['q'], key['separator_row']
        for width, row in rows[label].items():
            for field, values in (
                ('cards', normalized[0]), ('wires', normalized[1])
            ):
                forced = {int(i): v for i, v in row.get(f'forced_{field}', {}).items()}
                right = sum(values[i] == v for i,v in forced.items())
                row[f'forced_{field}_right'] = right
                row[f'forced_{field}_wrong'] = len(forced) - right
                if row['status'] == 'SAT':
                    row[f'free_{field}'] = sorted(set(range(N)) - forced.keys() - set(row[f'unresolved_{field}']))
                if width == size:
                    assert row[f'forced_{field}_wrong'] == 0 and row['status'] != 'UNSAT'
        true = rows[label].get(size, {})
        summaries[label] = dict(true_size=size, truth_replays=True,
                                satisfiable_sizes=[w for w,r in rows[label].items() if r['status']=='SAT'],
                                unresolved_sizes=[w for w in SIZES if rows[label].get(w,{}).get('status','UNKNOWN')=='UNKNOWN'],
                                proven_closed_sizes=[w for w,r in rows[label].items() if r['status']=='UNSAT'],
                                true_size_result=true)
    exact = [row['true_size_result'].get('count') for row in summaries.values()
             if row['true_size_result'].get('count_status') == 'EXACT']
    qualify = sum(1 <= n <= 2000 for n in exact)
    branch = 'A' if qualify >= 4 else 'B'
    stamp('STAGE1', status='PASS' if branch == 'A' else 'STOP', branch=branch,
          rows=rows, summaries=summaries, unstarted=unstarted,
          true_size_unique=exact.count(1), true_size_at_most_2000=qualify,
          truth_replays=6, clock_capped=awake() >= end,
          cpu_s=round(sum(x['accounted_cpu_s'] for row in rows.values() for x in row.values()), 6))


if __name__ == '__main__':
    main()
