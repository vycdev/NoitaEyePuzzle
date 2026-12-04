"""Independent census by dropping each potential misattribution first."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from time import process_time

from common import BULK, CPU_CAP, DIRECTIONS, HELD, P, CpuCap, cpu_cap, read_json, write_json

MENU = ((), *combinations(range(P), 2))


def rename(swap, z):
    if z in swap:
        return swap[1 - swap.index(z)]
    return z


def literal(form, x, y):
    return sum(a * x**i * y**j for i in range(4) for j in range(4)
               if (a := form[4*i + j])) % P


@lru_cache(maxsize=None)
def newton_basis(nodes):
    reciprocal_differences = tuple(tuple(pow((nodes[i] - nodes[i-d]) % P, -1, P)
                                         for i in range(d, 7)) for d in range(1, 7))
    terms = [1]
    result = []
    for t in nodes:
        result.append(tuple(terms))
        terms = [a - t*b for a, b in zip([0, *terms], [*terms, 0])]
    return reciprocal_differences, tuple(result)


def newton_points(nodes, data):
    differences, terms = newton_basis(nodes)
    work = list(data)
    for d, reciprocals in enumerate(differences, 1):
        for i in range(6, d - 1, -1):
            work[i] = (work[i] - work[i-1]) * reciprocals[i-d] % P
    return tuple(work), terms


def nested(coefficients, nodes, t):
    value = coefficients[-1]
    for node, a in zip(reversed(nodes[:-1]), reversed(coefficients[:-1])):
        value = (value * (t - node) + a) % P
    return value


def power_form(coefficients, terms):
    output = [0] * 7
    for a, term in zip(coefficients, terms):
        for i, b in enumerate(term):
            output[i] = (output[i] + a*b) % P
    return tuple(output)


def independent_extension(series):
    a = [series[3], *series[2::-1]]
    b = [0, *series[4:]]
    if all(len({sum(z*t**i for i, z in enumerate(axis)) % P for t in range(P)}) == P
           for axis in (a, b)):
        return (*a, b[1], 0, 0, 0, b[2], 0, 0, 0, b[3], 0, 0, 0)
    gain = series[6]
    if not gain:
        return None
    center = series[5] * pow(3*gain % P, -1, P) % P
    for slope in range(1, P):
        if gain*slope**3 % P != series[0]:
            continue
        coefficients = {(0, 0): gain}
        for _ in range(3):
            expanded = defaultdict(int)
            for (i, j), value in coefficients.items():
                expanded[i+1, j] += value
                expanded[i, j+1] += value * slope
                expanded[i, j] += value * center
            coefficients = expanded
        coefficients[0, 0] += series[3] - sum(value for (i, j), value in coefficients.items() if i == j)
        restriction = tuple(sum(value for (i, j), value in coefficients.items() if i-j == k) % P
                            for k in range(-3, 4))
        if restriction == series:
            return tuple(coefficients[i, j] % P for i in range(4) for j in range(4))
    return None


def independent_census(cells, labels, held, directions=DIRECTIONS):
    renamed = defaultdict(list)
    for k, swap in enumerate(MENU):
        renamed[tuple(rename(swap, z) for z in labels)].append(k)
    full_tables = {}
    worlds = defaultdict(lambda: defaultdict(set))
    tested = compatible = 0
    for drop in (None, *range(len(cells))):
        clean = [(i, t) for i, (t, y) in enumerate(cells) if i != drop and t*y % P == 1]
        assert len({t for _, t in clean}) == len(clean) >= len(cells) - 2
        first, rest = clean[:7], clean[7:]
        nodes = tuple(t for _, t in first)
        basis = [(i, t**3 % P) for i, t in first]
        checks = [(i, t, t**3 % P) for i, t in rest]
        for word, corrections in renamed.items():
            tested += len(corrections)
            coefficients, terms = newton_points(nodes, [z*word[i] % P for i, z in basis])
            if any(nested(coefficients, nodes, t) != power*word[i] % P for i, t, power in checks):
                continue
            compatible += len(corrections)
            form = independent_extension(power_form(coefficients, terms))
            if form is None:
                continue
            if form not in full_tables:
                grid = tuple(tuple(literal(form, x, y) for y in range(P)) for x in range(P))
                assert all(len(set(line)) == P for axis in (grid, zip(*grid)) for line in axis)
                full_tables[form] = grid
            grid = full_tables[form]
            if any(grid[x][y] != word[i] for i, (x, y) in enumerate(cells) if i != drop):
                continue
            if drop is None:
                worlds[form][0].update(corrections)
                continue
            x, y = cells[drop]
            for j, (dx, dy) in enumerate(directions):
                if grid[(x+dx) % P][(y+dy) % P] == word[drop]:
                    worlds[form][1 + len(directions)*drop + j].update(corrections)
    assert tested == (1 + len(cells)) * len(MENU)
    forecast_domains = [set() for _ in held]
    evaluated = 0
    for form, repair_groups in worlds.items():
        grid = full_tables[form]
        for repair, chart_ids in repair_groups.items():
            adjusted = list(cells)
            if repair:
                k, direction = divmod(repair - 1, len(directions))
                (x, y), (dx, dy) = cells[k], directions[direction]
                adjusted[k] = (x+dx) % P, (y+dy) % P
            decoded = tuple(grid[x][y] for x, y in adjusted)
            for index in chart_ids:
                swap = MENU[index]
                assert tuple(rename(swap, z) for z in decoded) == labels
                for domain, (x, y) in zip(forecast_domains, held):
                    domain.add(rename(swap, grid[x][y]))
                evaluated += 1
    tables = [(form, [(repair, sorted(indices)) for repair, indices in sorted(groups.items())])
              for form, groups in sorted(worlds.items())]
    return {'tables': tables, 'forecasts': [sorted(domain) for domain in forecast_domains],
            'drop_hypotheses': tested, 'curve_compatible': compatible, 'replayed_worlds': evaluated,
            'full_latin_scans': len(full_tables)}


def main():
    commitment = read_json(BULK / 'input_commitment.json')
    public = read_json(BULK / 'input.json', commitment['input_sha256'])
    assert public['field'] == P and tuple(map(tuple, public['held'])) == HELD
    packets = {}
    for packet in public['packets']:
        start = process_time()
        try:
            with cpu_cap(CPU_CAP):
                details = independent_census(tuple(map(tuple, packet['cells'])), tuple(packet['labels']), HELD)
        except CpuCap:
            details = {'capped': True}
        packets[packet['id']] = {**details, 'cpu_seconds': round(process_time() - start, 6)}
    report = {'input_sha256': commitment['input_sha256'], 'answers_sha256': public['answers_sha256'],
              'packets': packets}
    digest = write_json(BULK / 'replay_sealed.json', report)
    print(f'independent census sealed {digest}, {len(packets)} packets')


if __name__ == '__main__':
    main()
