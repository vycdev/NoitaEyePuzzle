"""Independent forward certificates using only glyphs fixed by every low-rank reset."""

from functools import lru_cache
import json
import resource
import time

from literal import HEAD, MASKS, PANELS, PARTNERS, RING, ROOT, eye_inputs
from title_projection import physical_step

WORK_RESULTS = ROOT / 'results/work/W164'
HORIZONS = ('four', '24', 'full')


def physical_graph(stride, mask):
    graph = [[set() for _ in range(RING)] for _ in range(2)]
    for reader in range(len(HEAD)):
        emit, after = physical_step(list(range(RING)), reader, stride, PARTNERS, mask)
        for new_site, glyph in enumerate(after):
            graph[int(glyph == emit)][glyph].add(new_site)
    return [[tuple(sorted(neighbors)) for neighbors in category] for category in graph]


def earliest_for_initial_sites(pattern, graph):
    """Follow all physical paths, retaining a mask of origins at each site."""
    origins = [1 << i for i in range(RING)]
    live = (1 << RING) - 1
    stopped = [None] * RING
    for clock, observed in enumerate(pattern):
        successors = [0] * RING
        for predecessors, destinations in zip(origins, graph[observed]):
            if predecessors:
                for dest in destinations:
                    successors[dest] |= predecessors
        next_live = 0
        for site in successors:
            next_live |= site
        lost = live ^ next_live
        while lost:
            bit = lost & -lost
            stopped[bit.bit_length() - 1] = clock
            lost ^= bit
        if not next_live:
            break
        origins, live = successors, next_live
    return stopped


def audit(stride, mask, body_list, offset, expected):
    graph = physical_graph(stride, mask)

    @lru_cache(maxsize=4096)
    def stops(pattern):
        return earliest_for_initial_sites(pattern, graph)

    assert stops((1,)) == [None if site in range(0, 60, 2) else 0 for site in range(RING)]
    assert stops((1, 1)) == [1 if site in range(0, 60, 2) else 0 for site in range(RING)]

    witnesses = []
    count_by_horizon = {horizon: [] for horizon in HORIZONS}
    for body, earlier in zip(body_list, expected):
        high_ranks = sorted(glyph for glyph in set(body) if glyph >= len(HEAD))
        by_phase = [None] * RING
        for glyph in high_ranks:
            mask_trace = tuple(int(rank == glyph) for rank in body)
            trace = mask_trace[:len(body) - mask_trace[::-1].index(1)]
            failures = stops(trace)
            for phase in range(RING):
                index = failures[(glyph - phase) % RING]
                if index is not None:
                    assert body[index] == glyph
                    point = (index + offset, glyph)
                    if by_phase[phase] is None or point < by_phase[phase]:
                        by_phase[phase] = point
        for horizon, width in zip(HORIZONS, (4, 24, len(body))):
            count_by_horizon[horizon].append(sum(point is None or point[0] >= width + offset
                                                 for point in by_phase))
        assert count_by_horizon['full'][-1] == earlier.get('pass', 0) + earlier.get('hall', 0)
        witnesses.append(by_phase)
    return {'high_only_body_phases': count_by_horizon, 'earliest_rejections_by_body_phase': witnesses}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
    began = time.perf_counter()
    broad = json.loads((WORK_RESULTS / 'keyword_scope.json').read_text(encoding='utf-8'))
    exact = json.loads((WORK_RESULTS / 'title_projection.json').read_text(encoding='utf-8'))
    exact = {(row['stride'], row['mask']): row['frames'] for row in exact['rows']}
    _, raw, chart, _ = eye_inputs()
    canonical = [tuple(chart.index(value) for value in panel[1:]) for panel in raw]
    result = {'panels': PANELS, 'rows': []}
    for frame, offset in (('canonical', 0), ('indicator_removed', 1)):
        bodies = [body[offset:] for body in canonical]
        for row in broad['results']:
            if not all(body.get('pass') for body in row['framings'][frame]['full']['body_phases']):
                continue
            stride = row['stride']
            for name, mask in MASKS.items():
                earlier = exact[stride, name][frame]['per_body_one_card']
                outcome = audit(stride, mask, bodies, offset, earlier)
                result['rows'].append({'frame': frame, 'stride': stride, 'mask': name, **outcome})
    result['wall_seconds'] = time.perf_counter() - began
    path = WORK_RESULTS / 'high_rank_audit.json'
    path.write_text(json.dumps(result, separators=(',', ':')) + '\n', encoding='utf-8')
    for frame in ('canonical', 'indicator_removed'):
        rows = [row for row in result['rows'] if row['frame'] == frame]
        survivors = {horizon: [(row['stride'], row['mask']) for row in rows
                               if all(row['high_only_body_phases'][horizon])] for horizon in HORIZONS}
        print(frame, len(rows), survivors)
    print('Wall seconds:', result['wall_seconds'])


if __name__ == '__main__':
    main()
