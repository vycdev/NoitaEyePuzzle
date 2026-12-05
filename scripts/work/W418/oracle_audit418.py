"""Re-encrypt all sealed primary fixtures from an independent modular table builder."""

from collections import Counter
from pathlib import Path
from time import process_time

from settings418 import CHARTS, CPU, FIT, P, PHASES, RESERVE, RESULTS, pin, read_json, write_json
from catalogue384 import images
from geometry import degree_via_differences
from run418 import sealed
from screen import make_table
from w352_replay import repair_sequences


def main():
    start = process_time()
    counts = Counter()
    budget_max = 0.0
    seals = {}
    maps = images()
    for phase in PHASES:
        path, commitment, groups, digest, dialogue, _ = sealed(phase)
        grade = read_json(RESULTS / f'{phase}.json')
        assert grade['dialogue'] == digest
        answers = read_json(path / 'answer.json', commitment['answer'])
        grids = read_json(path / 'oracle.json', commitment['oracle'])
        seals[phase] = digest
        for packets, group, receipt in zip(groups, dialogue['groups'], grade['groups']):
            begin = process_time()
            assert not receipt.get('capped')
            for packet in packets:
                name = packet['id']
                truth = answers[name]
                cells = tuple(map(tuple, packet['cells']))
                repaired = tuple(repair_sequences(cells))[truth['repair']]
                grid = make_table(truth['law'], packet['axes'], None, P)
                if truth['pair']:
                    a, b = truth['pair']
                    affine = [row[:] for row in grid]
                    grid[a], grid[b] = grid[b], grid[a]
                    assert sum(a != b for top, bottom in zip(grid, affine) for a, b in zip(top, bottom)) == 2*P
                    assert all(degree_via_differences(col) == P-2 for col in zip(*grid))
                    counts['traded_columns'] += P
                assert all(len(set(row)) == P for row in (*grid, *zip(*grid)))
                chart = CHARTS.index(tuple(truth['chart']))
                raw = bytes(z for row in grid for z in row).translate(maps[chart])
                assert [raw[x*P+y] for x, y in repaired] == packet['labels']
                assert [raw[x*P+y] for x, y in RESERVE] == truth['reserves']
                forbidden = set(cells) | set(FIT) | set(RESERVE)
                assert bytes(z if divmod(i, P) not in forbidden else 255 for i, z in enumerate(raw)).hex() == grids[name]
                for arm in dialogue['arms']:
                    trail = group['tickets'][name]['arms'][arm]['dialogue']
                    assert [raw[step['point']] for step in trail] == [step['reply'] for step in trail]
                    counts['probe_replies'] += len(trail)
                counts.update({'tickets': 1, 'grid_cells': P*P, 'fit_labels': len(cells), 'reserve_labels': len(RESERVE)})
            charge = sum(receipt[key] for key in ('solve_cpu', 'replay_cpu', 'oracle_cpu', 'grade_cpu'))
            charge += process_time()-begin
            assert charge < CPU
            budget_max = max(budget_max, charge)
    result = {'source': pin(Path(__file__).resolve()), 'seals': seals, 'counts': counts,
              'maximum_group_cpu_including_original': budget_max, 'audit_cpu_seconds': process_time()-start}
    print('Independent re-encryption receipt', write_json(RESULTS / 'oracle_audit.json', result), result['counts'], flush=True)


if __name__ == '__main__':
    main()
