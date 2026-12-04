"""Generate W317's paired synthetic inputs and separate committed answers."""

from random import Random

from common import BULK, DIRECTIONS, FIT, HELD, P, SEED, TRADE, pin, read_json, relabel, shifted, write_json
from protocol import positions
from screen import LEGAL, make_table


def trade_table(axes, changes, shift):
    (a, b), (c, d), (e, f) = axes
    dx, dy = shift
    table = []
    for x in range(P):
        u = (a*x + b) % P
        row = []
        for y in range(P):
            v = (c*y + d) % P
            repaired = changes.get(((u - dx) % P, (v - dy) % P))
            internal = u + v if repaired is None else repaired + dx + dy
            row.append((e*internal + f) % P)
        table.append(row)
    return table


def assert_latin(table):
    assert all(len(set(line)) == P for axis in (table, zip(*table)) for line in axis)


def make_group(rng, index, changes):
    axes = tuple((rng.randrange(1, P), rng.randrange(P)) for _ in range(3))
    swap = tuple(sorted(rng.sample(range(P), 2)))
    site = rng.randrange(len(FIT))
    direction = index % len(DIRECTIONS)
    reported = FIT[:site] + (shifted(FIT[site], DIRECTIONS[direction], P),) + FIT[site + 1:]
    inverse_repair = 1 + 4*site + (direction ^ 1)
    (a, b), (c, d), _ = axes
    uv = tuple(((a*x + b) % P, (c*y + d) % P) for x, y in FIT)
    choices = sorted({((u - x) % P, (v - y) % P)
                      for u, v in uv for x, y in changes})
    shift = rng.choice(choices)
    law = LEGAL[index // 8]
    table = make_table(law, axes, None, P)
    parent = make_table('linear_sum', axes, None, P)
    trade = trade_table(axes, changes, shift)
    assert_latin(table)
    assert_latin(trade)
    assert sum(a != b for xs, ys in zip(parent, trade) for a, b in zip(xs, ys)) == 40
    contact = tuple(i for i, (x, y) in enumerate(FIT) if trade[x][y] != parent[x][y])
    assert contact
    for arm, source, cells, repair in (('faulted', table, reported, inverse_repair),
                                      ('clean', table, FIT, 0),
                                      ('trade', trade, reported, inverse_repair)):
        public = {'cells': cells, 'labels': relabel(positions(source, FIT), swap)}
        truth = {'group': index + 1, 'arm': arm, 'law': law if arm != 'trade' else 'trade',
                 'axes': axes, 'swap': swap, 'true_repair': repair, 'reporting_shift': direction,
                 'site': site, 'table': source, 'raw_held': relabel(positions(source, HELD), swap)}
        if arm == 'trade':
            truth.update({'shift': shift, 'contact': contact, 'eligible_shifts': len(choices)})
        yield public, truth


def main():
    rng = Random(SEED)
    changes = {(x, y): z for x, y, z in read_json(TRADE)['trade']}
    assert len(changes) == 40
    entries = [pair for index in range(24) for pair in make_group(rng, index, changes)]
    rng.shuffle(entries)
    public = []
    truth = {}
    for i, (disclosed, answer) in enumerate(entries, 1):
        name = f'packet-{i:02}'
        public.append({'id': name, **disclosed})
        truth[name] = answer
    answer_hash = write_json(BULK / 'answers.json', truth)
    public_hash = write_json(BULK / 'input.json', {'field': P, 'held': HELD,
                                                  'packets': public, 'answers_sha256': answer_hash})
    write_json(BULK / 'input_commitment.json', {'input_sha256': public_hash,
                                               'answers_sha256': answer_hash, 'trade': pin(TRADE)})
    print(f'{len(public)} packets, input {public_hash}, sealed truth {answer_hash}')


if __name__ == '__main__':
    main()
