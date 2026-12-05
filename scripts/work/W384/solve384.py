"""Run the two fixed probe schedules against a budgeted raw-reply oracle."""

import argparse
import json
from subprocess import PIPE, Popen
import sys
from time import process_time

from settings384 import (ARMS, BULK, CHARTS, DEPTH, PAIRS, P, RESERVE, TICKET_CPU,
                         committed_inputs)
from balanced import assign_rows, slots_for
from geometry import possible_report_points
from model import CpuCap, RowCatalogue, cpu_cap, pin, read_json, write_json
from probe335 import ChartHistogram, fit_cubic
from queries import optimum
from schedule import choose_frontier, common_name, shape
from w335 import iter_bits, proof
from w352_replay import permitted


def distinct_points(available, grid, names=()):
    result, rows = [], set()
    for z in names:
        point = next(point for point in available if point//P not in rows and grid[point] == z)
        result.append(point)
        rows.add(point//P)
    for point in available:
        if len(result) == DEPTH:
            break
        if point//P not in rows:
            result.append(point)
            rows.add(point//P)
    return result


def best_entry(frontier):
    return min(frontier.items(), key=lambda item: (-item[1]['covered'], -item[0], item[1]['rows']))[1]


def plans(packet, cubic, masks, fitting, histogram):
    cells = tuple(map(tuple, packet['cells']))
    available = permitted(cells)
    status, grid, cube = shape(packet, fitting)
    if status != 'affine_cubic':
        names = ()
        if status == 'nonaffine_cubic':
            menu = [CHARTS[i] for i in iter_bits(masks[0])]
            names = optimum(menu, cubic.reserve_values[0], 8, P)
        points = distinct_points(available, cubic.grids[0] if names else None, names[:DEPTH])
        return {'status': status, 'names': names, 'points': {arm: points for arm in ARMS}}

    form, mask = cube
    rows = RowCatalogue(bytes(grid), histogram)
    packed, digest = rows.fit(cells, tuple(packet['labels']))
    inside = {x for x, _ in possible_report_points(cells)}
    edges = [pair for pair, row_mask in zip(PAIRS, packed) if row_mask and inside.intersection(pair)]
    assert all(row_mask == mask for pair, row_mask in zip(PAIRS, packed) if not inside.intersection(pair))
    allowed = set(available)
    reference = choose_frontier(P, inside, edges, DEPTH)
    reference_choice = best_entry(reference)
    ambiguity, name, reference_points = common_name(grid, reference_choice['rows'], allowed, form, mask)
    answer = {'status': status, 'row_repairs': digest, 'visible_edges': len(edges),
              'reference': {'frontier': reference, 'choice': reference_choice, 'name': name,
                            'worst_ambiguity': ambiguity},
              'points': {'distinct_rows': reference_points}}
    menu = tuple(CHARTS[i] for i in iter_bits(mask))
    names = optimum(menu, cubic.reserve_values[0], 8, P)
    answer['names'] = names
    if len(names) <= DEPTH:
        repeated, singletons = slots_for(names)
        frontier = reference if len(repeated) == DEPTH else choose_frontier(P, inside, edges, len(repeated))
        choice = best_entry(frontier)
        points = assign_rows(choice['rows'], repeated, grid, allowed)
        answer['mixed'] = {'frontier': frontier, 'choice': choice, 'repeated': repeated, 'singletons': singletons}
        if points is not None:
            points.extend(next(point for point in available if grid[point] == z) for z in singletons)
            answer['points']['mixed'] = points
            return answer
        answer['mixed_failure'] = 'coordinate_match_failed'
    else:
        answer['mixed_failure'] = 'names_exceed_budget'
    answer['points']['mixed'] = reference_points
    return answer


def solve_ticket(packet, request, histogram):
    start = process_time()
    record = {}
    try:
        with cpu_cap(TICKET_CPU-0.1):
            cells = tuple(map(tuple, packet['cells']))
            cubic, initial, fitting = fit_cubic(cells, tuple(packet['labels']), RESERVE, histogram)
            record.update(fit_cubics=fitting, initial_domains=cubic.domains(initial), initial=proof(initial))
            plan = plans(packet, cubic, initial, record, histogram)
            record['plan'] = plan
            for arm in ARMS:
                trace = []
                live = initial
                points = plan['points'][arm]
                assert len(set(points)) == len(points) == DEPTH
                if arm == 'distinct_rows':
                    assert len({point//P for point in points}) == DEPTH
                for point in points:
                    reply = request(packet['id'], arm, point)
                    live = cubic.update(live, point, reply)
                    trace.append({'point': point, 'reply': reply, 'state': proof(live), 'domains': cubic.domains(live)})
                record[arm] = {'trace': trace, 'accepted': any(live),
                               'charts': [list(iter_bits(mask)) for mask in live]}
    except CpuCap:
        record['capped'] = True
    record['cpu_seconds'] = process_time()-start
    return record


def serve():
    commitment, public = committed_inputs()
    oracle = {name: bytes.fromhex(image) for name, image in
              read_json(BULK / 'oracle.json', commitment['oracle_sha256']).items()}
    issued = {(packet['id'], arm): set() for packet in public for arm in ARMS}
    seconds = {packet['id']: 0.0 for packet in public}
    for line in sys.stdin:
        start = process_time()
        name, arm, point = json.loads(line)
        occupied = issued[name, arm]
        assert 0 <= point < P*P and oracle[name][point] < P
        assert point not in occupied and len(occupied) < DEPTH
        occupied.add(point)
        print(oracle[name][point], flush=True)
        seconds[name] += process_time()-start
    write_json(BULK / 'oracle_cpu.json', seconds)


def solve():
    assert not (BULK / 'sealed_commitment.json').exists()
    commitment, public = committed_inputs()
    start = process_time()
    histogram = ChartHistogram(P)
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(name, arm, point):
            server.stdin.write(json.dumps([name, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        records = {packet['id']: solve_ticket(packet, request, histogram) for packet in public}
        server.stdin.close()
        assert server.wait() == 0
    seal = {'input_sha256': commitment['input_sha256'], 'answers_sha256': commitment['answers_sha256'],
            'oracle_cpu': pin(BULK / 'oracle_cpu.json'), 'records': records, 'cpu_seconds': process_time()-start}
    digest = write_json(BULK / 'sealed.json', seal)
    write_json(BULK / 'sealed_commitment.json', {'sha256': digest})
    print(f'Sealed {len(records)} ticket decisions, SHA-256 {digest}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('solve', 'serve'))
    {'solve': solve, 'serve': serve}[parser.parse_args().stage]()
