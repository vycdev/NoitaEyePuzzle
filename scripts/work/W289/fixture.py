"""Write public fitted words and separately committed answers."""

from random import Random

from protocol import BULK, FIT, HELD, P, ROOT, pin, positions, read_json, relabel, write_json
from screen import LEGAL, make_table

SEED = 20261204289
TRADE = ROOT / 'results/work/W130/trade_cover.json'


def shifts(changes):
    found = {}
    fit, held = set(FIT), set(HELD)
    for dx in range(P):
        for dy in range(P):
            moved = {((x + dx) % P, (y + dy) % P) for x, y, _ in changes}
            kind = 'fit_contact' if moved & fit else 'held_only' if moved & held else 'disjoint'
            found.setdefault(kind, (dx, dy))
    return found


def translated(table, changes, shift):
    dx, dy = shift
    moved = [row.copy() for row in table]
    for x, y, z in changes:
        moved[(x + dx) % P][(y + dy) % P] = (z + dx + dy) % P
    return moved


def add(ticket, answers, group, law, table, swap, parameters):
    assert all(len(set(line)) == P for axis in (table, zip(*table)) for line in axis)
    name = f'{group}-{law}'
    ticket.append({'id': name, 'labels': relabel(positions(table, FIT), swap)})
    answers[name] = {'law': law, 'swap': swap, 'parameters': parameters, 'table': table,
                     'normalized_forecast': positions(table, HELD),
                     'physical_forecast': relabel(positions(table, HELD), swap)}


def main():
    rng = Random(SEED)
    tickets = []
    answers = {}
    for i in range(24):
        group = f'{i + 1:02}'
        axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
        permutations = tuple(rng.sample(range(P), P) for _ in range(3))
        swap = tuple(sorted(rng.sample(range(P), 2)))
        ticket = []
        for law in (LEGAL[i // 8], 'higher', 'cyclic'):
            table = make_table(law, axes, permutations, P)
            parameters = {'axes': axes, 'permutations': permutations if law == 'cyclic' else None}
            add(ticket, answers, group, law, table, swap, parameters)
        tickets.append(ticket)
    changes = read_json(TRADE)['trade']
    assert len(changes) == len({(x, y) for x, y, _ in changes}) == 40
    parent = [[(x + y) % P for y in range(P)] for x in range(P)]
    chosen = shifts(changes)
    for kind in ('disjoint', 'held_only', 'fit_contact'):
        swap = tuple(sorted(rng.sample(range(P), 2)))
        move = chosen[kind]
        trade = translated(parent, changes, move)
        assert sum(a != b for left, right in zip(parent, trade) for a, b in zip(left, right)) == 40
        ticket = []
        add(ticket, answers, kind, 'parent', parent, swap, {'shift': move})
        add(ticket, answers, kind, 'trade', trade, swap, {'shift': move})
        tickets.append(ticket)
    # Opaque packet identifiers keep arm labels out of the solver input.
    identifiers = {case['id']: f'packet-{i + 1:02}'
                   for i, case in enumerate(case for ticket in tickets for case in ticket)}
    by_id = {identifiers[name]: {'case': name, **answer} for name, answer in answers.items()}
    for ticket in tickets:
        for case in ticket:
            case['id'] = identifiers[case['id']]
    answer_hash = write_json(BULK / 'answers.json', by_id)
    public = {'field': P, 'fit': FIT, 'held': HELD, 'answer_hash': answer_hash, 'tickets': tickets}
    public_hash = write_json(BULK / 'fitted.json', public)
    print(f'public {public_hash}  answers commitment {answer_hash}')
    write_json(BULK / 'sources.json', [pin(TRADE), pin(ROOT / 'notes/work/WORK_W289.md')])


if __name__ == '__main__':
    main()
