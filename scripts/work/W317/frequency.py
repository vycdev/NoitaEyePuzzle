"""Full-family bound for table uniqueness with two disputed coordinates."""

import argparse
from collections import Counter
from time import process_time

from common import P, RESULTS, CpuCap, cpu_cap, stencil, write_json
from exhaustive import PERM_COUNT, normalized_shapes
from prefix_replay import words

LOW = 12
HIGH = 33
CAP = 480
CELLS = stencil(P, (1,), range(1, HIGH + 1))


def empty_summary():
    return [{'length': n, 'eligible': 0, 'max_top_four': 0, 'first_maximizer': None}
            for n in range(LOW, HIGH + 1)]


def update(record, law, top_four):
    record['eligible'] += top_four >= record['length'] - 8
    best, key = record['max_top_four'], record['first_maximizer']
    if top_four > best or (top_four == best and (key is None or law < key)):
        record['max_top_four'], record['first_maximizer'] = top_four, law


def primary():
    summary = empty_summary()
    for law, word in normalized_shapes(CELLS):
        counts = [0] * P
        occupancy = [0] * (HIGH + 1)
        top_four = 0
        # The top-four sum is the sum, over frequency levels, of four items
        # or every item reaching that level when fewer than four do.
        for i, z in enumerate(word, 1):
            counts[z] += 1
            r = counts[z]
            occupancy[r] += 1
            top_four += occupancy[r] <= 4
            if i >= LOW:
                update(summary[i - LOW], law, top_four)
        yield summary


def independent():
    summary = empty_summary()
    for law, word in words(CELLS):
        frequency = Counter(word[:LOW-1])
        for i in range(LOW, HIGH + 1):
            frequency[word[i-1]] += 1
            top_four = sum(sorted(frequency.values(), reverse=True)[:4])
            update(summary[i - LOW], law, top_four)
        yield summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', choices=('primary', 'independent'))
    route = parser.parse_args().route
    start = process_time()
    count = 0
    summary = None
    try:
        with cpu_cap(CAP):
            for count, summary in enumerate(primary() if route == 'primary' else independent(), 1):
                if count % 200_000 == 0:
                    print(f'{route}: {count} shapes in {process_time() - start:.2f} CPU s', flush=True)
    except CpuCap:
        pass
    if count == PERM_COUNT:
        eligibility = [x['length'] for x in summary if x['eligible'] == 0]
        assert eligibility
        shortest = eligibility[0]
    else:
        shortest = None
    result = {'route': route, 'count': count, 'cap': CAP, 'shortest_frequency_certificate': shortest,
              'prefixes': summary, 'cpu_seconds': round(process_time() - start, 6)}
    digest = write_json(RESULTS / f'frequency_{route}.json', result)
    print(f'{route} {digest} after {count} shapes: shortest certificate {shortest}')


if __name__ == '__main__':
    main()
