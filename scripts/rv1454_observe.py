"""Reconstruct the planted frontier branch from passive post-run logs."""
from collections import defaultdict

from lb1394_common import READERS, parse_packet, prefix_graph
from rv1454_common import WORK, load


def key_cells(packet, truth):
    n, a = len(truth['q']), len(truth['T'])
    states, edges, _ = prefix_graph(packet['ciphertext'], packet['crib'])
    rows = [tuple((r+1) % n for r in t) for t in truth['T']]
    trajectories = [tuple(truth['q'])] + [None]*(states-1)
    for u, v, x in edges:
        trajectories[v] = tuple(trajectories[u][r] for r in rows[x])
    cells = []
    for row in rows+trajectories:
        cells.extend(row)
        cells.extend(row.index(r) for r in range(n))
    return cells


def rank(frontier, key):
    return 1+sum(other > key for other in frontier.values())


def observe(case, arm, native):
    prepared = parse_packet(WORK/'packets'/f'{case}.txt')
    answer = WORK/'answers'/f'{case}.json'
    truth = load(answer) if answer.exists() else None
    layout_supported = truth is not None
    readers = truth.get('readers', READERS) if layout_supported else ()
    a = len(READERS)
    cells = key_cells(prepared, truth) if layout_supported else []
    frontier, reader = {}, defaultdict(list)
    live = None
    current = None
    current_true = False
    deepest = None
    evicted = None
    reached_leaf = False
    absent_reason = None
    events = native.with_suffix('.json.reader-events')
    last_expanded = None
    current_closed = True
    expansions = 0
    decisions = []
    depth_one = None
    if events.exists():
        with events.open() as stream:
            for line in stream:
                kind, *parts = line.split()
                if kind == 'r':
                    depth, need, options, propagated, accepted = map(int, parts)
                    reader[depth].append((options, propagated, accepted))
                    if current_true:
                        decisions.append(dict(depth=depth, need=need, attempted=options,
                                              propagated=propagated, queued=accepted))
                    continue
                serial = int(parts[0])
                if kind == 'q':
                    _, parent, branch, choice, option, depth, decided, score = parts
                    parent, choice, option, depth, decided = map(int, (parent, choice, option, depth, decided))
                    key = (float(score), decided, depth, -serial)
                    frontier[serial] = key
                    match = False
                    if layout_supported:
                        if branch == 'o':
                            match = True
                        elif current_true:
                            assert current == parent
                            if branch == 'k':
                                match = bool(option & (1 << cells[choice]))
                            elif choice < a:
                                match = readers[choice] == option
                            else:
                                match = readers[option] == choice-a
                    if match:
                        assert live is None
                        live = serial
                elif kind == 'p':
                    current_true = serial == live
                    current = serial
                    current_closed = False
                    key = frontier.pop(serial)
                    expansions += 1
                    if current_true:
                        actual = dict(node=expansions, depth=key[2], decided=key[1],
                                      rank=rank(frontier, key), frontier=len(frontier)+1)
                        last_expanded = actual
                        if deepest is None or actual['depth'] >= deepest['depth']:
                            deepest = actual
                        live = None
                elif kind == 'x':
                    key = frontier.pop(serial)
                    if live == serial:
                        evicted = dict(after_node=expansions, depth=key[2],
                                       decided=key[1], rank=rank(frontier, key),
                                       frontier=len(frontier)+1)
                        live = None
                elif kind in ('d', 'f', 'b'):
                    assert current == serial
                    current_closed = True
                    if current_true and kind == 'd' and expansions == 1 and live is not None:
                        key = frontier[live]
                        assert key[2] == 1
                        peers = {i: other for i, other in frontier.items() if other[2] == 1}
                        depth_one = dict(rank=rank(peers, key), peers=len(peers), decided=key[1])
                    if current_true and kind == 'f':
                        reached_leaf = True
                    if current_true and kind == 'b':
                        absent_reason = 'planted branch rejected during physical trace'
                else:
                    raise ValueError(f'Bad observer record {kind}')
    end = None
    if live is not None:
        key = frontier[live]
        end = dict(state='queued', depth=key[2], decided=key[1], rank=rank(frontier, key),
                   frontier=len(frontier))
    elif current_true and not current_closed and evicted is None:
        end = dict(state='expanding', **last_expanded)
    elif not layout_supported:
        absent_reason = 'control has no planted key'
    elif evicted is None and not reached_leaf and absent_reason is None:
        absent_reason = 'root unavailable or compatible branch not queued'
    counts = []
    for depth, samples in sorted(reader.items()):
        counts.append(dict(depth=depth, branches=len(samples),
                           **{name: dict(min=min(values), max=max(values), sum=sum(values),
                                         mean=sum(values)/len(values))
                              for name, values in zip(('attempted', 'propagated', 'queued'),
                                                      zip(*samples, strict=True), strict=True)}))
    return dict(layout_supported=layout_supported, deepest_expanded=deepest, cutoff=end, eviction=evicted,
                planted_reader_decisions=decisions, reached_leaf=reached_leaf, absence=absent_reason,
                reader_branching_by_depth=counts, logged_expansions=expansions, depth_one_initial=depth_one)
