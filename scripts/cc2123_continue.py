"""Use any remaining Stage 1 time on unresolved rows of the same opening formula."""
from collections import deque
from hashlib import sha256
from itertools import chain
from pathlib import Path
import sys
from time import process_time, sleep, time

from cc2123_common import (
    ORDER, OUT, SIZES, WORK, awake, launch, pin, prepare, python_worker, read, reap, stamp, stop, write,
)
from cc2123_census import intake
from cc2123_opening import COUNT_CAP, Census, Cutoff, alternative_moves, verify_opening
from cm1959_model import move_domains, trie_crib
from dr2012_model import N
from jc1962_model import crib_geometry, crib_sites
from mf1956_model import opening_tree


def worker(path, size, end, budget, target):
    case = read(path) | {'width': size}
    census = Census(case, end, budget)
    try:
        result = census.measure()
        result.update(cpu_s=round(process_time() - census.start, 6), solve_slices=census.total_calls)
        write(target, result)
    finally:
        census.close()


def counterexamples(row, field):
    return set(range(N)) - set(map(int, row[f'forced_{field}'])) - set(row[f'unresolved_{field}'])


def consolidate(old, new, usage, truth):
    assert {old['status'], new['status']} != {'SAT', 'UNSAT'}
    if old['status'] == 'SAT' and new['status'] == 'SAT':
        select = max((old, new), key=lambda row: (row['count_status'] == 'EXACT', row['count']))
        result = select.copy()
        for field, example_field in (('cards', 'deck'), ('wires', 'move')):
            forced1, forced2 = ({int(i): v for i,v in row[f'forced_{field}'].items()} for row in (old,new))
            assert all(forced2.get(i, v) == v for i, v in forced1.items())
            forced = forced1 | forced2
            free = counterexamples(old, field) | counterexamples(new, field)
            free.update(i for i, (a,b) in enumerate(zip(old['example'][example_field], new['example'][example_field], strict=True)) if a != b)
            assert not set(forced).intersection(free)
            result[f'forced_{field}'] = forced
            result[f'free_{field}'] = sorted(free)
            result[f'unresolved_{field}'] = sorted(set(range(N))-set(forced)-free)
    else:
        result = (old if new['status'] == 'UNKNOWN' else new).copy()
    result['accounted_cpu_s'] = old.get('accounted_cpu_s', 0) + usage
    for field, key in (('cards', 'q'), ('wires', 'separator_row')):
        forced = result.get(f'forced_{field}', {})
        right = sum(truth[key][int(i)] == value for i,value in forced.items())
        result[f'forced_{field}_right'] = right
        result[f'forced_{field}_wrong'] = len(forced)-right
        if result['status'] == 'SAT' and f'free_{field}' not in result:
            result[f'free_{field}'] = sorted(counterexamples(result, field))
    return result


def lift_witness(case, example, end):
    """Try another width with the same replay-traced wires and no planted key."""
    start = process_time()
    limit = min(end, awake() + 4)
    deck, sites, pull = [example[field] for field in ('deck', 'sites', 'move')]
    seen = 0
    first = None
    varies = set()
    h = sha256()

    def tick():
        if awake() >= limit:
            raise Cutoff

    try:
        for row in alternative_moves(case, sites, pull, tick):
            verify_opening(case, deck, sites, row)
            if first is None:
                first = row
            else:
                varies.update(i for i, (a, b) in enumerate(zip(first, row, strict=True)) if a != b)
            h.update(bytes(row))
            seen += 1
            if seen >= COUNT_CAP:
                break
    except (Cutoff, ValueError):
        pass
    cpu = round(process_time()-start, 6)
    if first is None:
        return dict(status='UNKNOWN', count_status='UNKNOWN', count=0), cpu
    missing = set(deck) - set(chain.from_iterable(case['ciphertext']))
    unresolved = [i for i,g in enumerate(deck) if len(missing)<2 or g not in missing]
    return dict(status='SAT', count_status='COUNT_CAP' if seen == COUNT_CAP else 'UNKNOWN', count=seen,
                witness_moves_sha256=h.hexdigest(), forced_cards={}, forced_wires={},
                unresolved_cards=unresolved, unresolved_wires=sorted(set(range(N))-varies),
                example=dict(deck=deck, sites=sites, move=first), absolute_space_sites=N), cpu


def board_proofs(case):
    """Reuse the frozen crib closure to obtain unit consequences even on a cap."""
    cells, paths, _ = opening_tree(case['ciphertext'])
    labels = trie_crib(case | {'sites': range(case['reader_count'])}, paths)
    boards, edges = crib_geometry(cells, labels, case['reader_count']-1)
    _, _, _, fixed = crib_sites(case, boards)
    wires = move_domains(case | {'move':[]}, fixed, edges)
    return dict(cards=fixed[-1], wires={d:next(iter(options)) for d,options in enumerate(wires) if len(options)==1})


def include_board_units(result, proof, truth):
    for field, key in (('cards','q'),('wires','separator_row')):
        previous = {int(p):v for p,v in result.get(f'forced_{field}',{}).items()}
        assert all(previous.get(p,v) == v for p,v in proof[field].items())
        forced = previous | proof[field]
        free = set(result.get(f'free_{field}', ()))
        assert not set(forced).intersection(free)
        right = sum(truth[key][p]==value for p,value in forced.items())
        result[f'forced_{field}'] = forced
        result[f'forced_{field}_right'] = right
        result[f'forced_{field}_wrong'] = len(forced)-right
        result[f'unresolved_{field}'] = sorted(set(range(N))-set(forced)-free)
        result[f'free_{field}'] = sorted(free)


def main():
    prepare()
    focus = sys.argv[1:] == ['--focus']
    if len(sys.argv) > 1 and not focus:
        name, width, end, cap, target = sys.argv[1:]
        worker(Path(name), int(width), float(end), float(cap), Path(target))
        return
    first = read(OUT/'STAGE1.json')
    end = read(OUT/'STAGE1_START.json')['deadline_awake']
    if awake() >= end - 20:
        return
    progress = read(OUT/'STAGE1_CONTINUATION_PROGRESS.json') if focus else None
    rows = progress['rows'] if progress else first['rows']
    packets, truths = intake()
    units = {}
    for name in ORDER:
        item = read(packets/f'{name}.json')
        units[name] = {str(size): board_proofs(item | {'width':size}) for size in SIZES
                       if rows[name].get(str(size),{}).get('status') != 'UNSAT'}
    lifted = []
    for name in ORDER:
        item = read(packets/f'{name}.json')
        witnesses = {int(w): row['example'] for w, row in rows[name].items() if row['status']=='SAT'}
        for size in SIZES:
            if not witnesses or awake() >= end - 40:
                break
            before = rows[name].get(str(size), dict(status='UNKNOWN', count_status='UNKNOWN', count=0))
            if before['count_status'] in ('EXACT','COUNT_CAP'):
                continue
            base = min(witnesses, key=lambda width: abs(width-size) + (width==size)*len(SIZES))
            lifted_row, cost = lift_witness(item | {'width':size}, witnesses[base], end-20)
            rows[name][str(size)] = consolidate(before,lifted_row,cost,truths[name][1])
            lifted.append(dict(sheet=name, size=size, seed_witness_size=base, cpu_s=cost,
                               count=lifted_row['count'], count_status=lifted_row['count_status']))
    planted_subfamilies = {}
    for name, (size, truth) in truths.items():
        if awake() >= end - 35:
            break
        independent = rows[name].get(str(size), {})
        if independent.get('count_status') in ('EXACT', 'COUNT_CAP'):
            continue
        baseline = dict(deck=truth['q'], sites=truth['sites'], move=truth['separator_row'])
        family, cost = lift_witness(read(packets/f'{name}.json') | {'width':size}, baseline, end-20)
        assert family['status'] == 'SAT'
        planted_subfamilies[name] = dict(size=size, cpu_s=cost, count=family['count'],
                                        count_cap=family['count_status']=='COUNT_CAP',
                                        free_wires=sorted(set(range(N))-set(family['unresolved_wires'])),
                                        witness_sha256=family['witness_moves_sha256'])
    unneeded = lambda row: row.get('count_status') in {'EXACT','COUNT_CAP'} and not (
        row.get('unresolved_cards') or row.get('unresolved_wires'))
    pending = [(name, size) for size in SIZES for name in ORDER
               if not unneeded(rows[name].get(str(size), {}))]
    if not pending and not lifted:
        return
    priorities = {(name, width) for name, (width, _) in truths.items()}
    pending.sort(key=lambda item: item not in priorities)
    if focus:
        pending = [item for item in pending if item in priorities]
    abandoned = []
    if focus:
        prior = WORK/'census-continuation'
        for out in sorted(prior.glob('*.out')):
            if not out.with_suffix('.json').exists():
                abandoned.append(dict(size_call=out.stem, cpu_upper_bound_s=round(time()-out.stat().st_mtime, 3)))
    folder = WORK/('census-focus' if focus else 'census-continuation')
    folder.mkdir(exist_ok=True)
    # Longer slices go first to the six diagnostic widths. All worker inputs
    # remain opening-only and contain no indication of which width was planted.
    stamp('STAGE1_FOCUS_START' if focus else 'STAGE1_CONTINUATION_START', status='RUNNING', target_sizes=pending,
          awake_deadline=end, interrupted=abandoned,
          rule='Resume the same formula within the original Stage 1 hour. Prioritize unresolved true widths for measurement; each solver sees only one trial width and the opening.')
    if not focus:
        write(OUT/'STAGE1_FIRST_PASS.json',first)
    work = deque(pending)
    active = {}
    attempts = progress['attempts'] if progress else []
    try:
        while work or active:
            while work and len(active) < 2 and awake() < end - 8:
                name, size = work.popleft()
                remaining = end - awake()
                if focus:
                    cap = min(780, remaining * .95)
                elif (name,size) in priorities:
                    cap = min(420, remaining * .85)
                else:
                    cap = min(250, max(125, 1.7 * remaining / (len(work)+1)), remaining*.85)
                tag = f'{name}-{size}'
                target = folder/f'{tag}.json'
                argv = python_worker('cc2123_continue.py', packets/f'{name}.json',size,end,cap,target)
                active[(name,size)] = launch(argv,folder,tag), target
            if not active:
                break
            for (name,size), (job,target) in list(active.items()):
                receipt = reap(job,end)
                if receipt is None:
                    continue
                del active[(name,size)]
                result = read(target) or dict(status='UNKNOWN',count_status='CLOCK_STOP',count=0)
                if receipt['returncode'] and awake() < end:
                    raise RuntimeError(job[2].read_text()[-2000:])
                old = rows[name].get(str(size),dict(status='UNKNOWN',count_status='UNKNOWN',count=0))
                rows[name][str(size)] = consolidate(old,result,receipt['cpu_s'],truths[name][1])
                attempts.append(dict(sheet=name,size=size, cpu_s=receipt['cpu_s'], status=result['status'],
                                     count=result['count'], count_status=result['count_status']))
                write(OUT/'STAGE1_CONTINUATION_PROGRESS.json',dict(rows=rows,attempts=attempts))
                print(name,size,result['status'],result['count_status'],result['count'],flush=True)
            if active:
                sleep(.15)
    finally:
        for job, _ in active.values():
            stop(job)
    summary = first['summaries']
    for name, r in summary.items():
        width = r['true_size']
        for size, row in rows[name].items():
            if row['status']=='SAT' or int(size)==width:
                include_board_units(row,units[name][size],truths[name][1])
                if row['status']=='UNKNOWN':
                    row['sat_source'] = 'Separate audit proves the planted true size satisfiable.'
        r.update(satisfiable_sizes=[s for s in SIZES if rows[name].get(str(s),{}).get('status')=='SAT'],
                 proven_closed_sizes=[s for s in SIZES if rows[name].get(str(s),{}).get('status')=='UNSAT'],
                 unresolved_sizes=[s for s in SIZES if rows[name].get(str(s),{}).get('status','UNKNOWN')=='UNKNOWN'],
                 true_size_result=rows[name].get(str(width),{}))
        assert r['true_size_result'].get('status') != 'UNSAT'
        assert not any(r['true_size_result'].get(f'forced_{field}_wrong') for field in ('cards','wires'))
    counts = [r['true_size_result']['count'] for r in summary.values() if r['true_size_result'].get('count_status')=='EXACT']
    qualified = sum(1 <= count <= 2000 for count in counts)
    branch = 'A' if qualified >= 4 else 'B'
    stamp('STAGE1', status='PASS' if branch=='A' else 'STOP',branch=branch,rows=rows,summaries=summary,
          true_size_unique=counts.count(1), true_size_at_most_2000=qualified, truth_replays=6,
          unstarted=[(n,s) for n in ORDER for s in SIZES if str(s) not in rows[n]],
          first_pass=pin(OUT/'STAGE1_FIRST_PASS.json'), continuation=attempts, lifted=lifted,
          interrupted_continuation_upper_bounds=abandoned,
          planted_witness_subfamilies=planted_subfamilies,
          planted_witness_note='A separate audit seeded by the planted row proves lower bounds from physically replayed alternatives. It supplied no worker inputs and earns no shortlist credit.',
          continuation_unattempted=list(work), clock_capped=awake()>=end,
          cpu_s=sum(row['accounted_cpu_s'] for by_size in rows.values() for row in by_size.values()))


if __name__ == '__main__':
    main()
