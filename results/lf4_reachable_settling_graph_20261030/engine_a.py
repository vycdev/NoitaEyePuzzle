"""Site-to-face physical machine. No historical implementation imports."""
from itertools import product


def reset(spec):
    return (tuple(range(spec['N'])), (), -1)


def step(state, a, spec):
    deck, history, previous = state
    readers, spare = spec['readers'], spec['spare']
    A = spec['A']
    guard_site = deck.index(previous) if previous != -1 else -1
    active = bool(spec['guard'] and guard_site in readers)
    temporary = list(deck)
    if active:
        temporary[guard_site], temporary[spare] = temporary[spare], temporary[guard_site]
    latin = [(sum(history) - b) % A for b in range(A)] if spec['mode'] == 'LF4' else list(range(A))
    chart = list(temporary)
    for b, site in enumerate(readers):
        chart[site] = temporary[readers[latin[b]]]
    requested = readers[latin[a]]
    effective = spare if active and requested == guard_site else requested
    face = chart[readers[a]]
    after = (tuple(deck[j] for j in spec['actions'][a]), (history + (a,))[-3:], face)
    trace = {'before': encode(state), 'input': a, 'face': face,
             'requested_reader': requested, 'effective_reader': effective,
             'raw_face': deck[requested], 'bank': [chart[r] for r in readers],
             'full_effective': chart, 'guard_bank_activation': active,
             'selected_emission_change': face != deck[requested], 'after': encode(after)}
    return after, trace


def encode(state):
    return {'D': list(state[0]), 'h': list(state[1]), 'last': state[2]}


def decode(value):
    return tuple(value['D']), tuple(value['h']), value['last']


def run(word, spec, state=None):
    state = reset(spec) if state is None else state
    traces = []
    for a in word:
        state, trace = step(state, a, spec)
        traces.append(trace)
    return state, traces


def pair_encode(pair):
    return [encode(x) for x in pair]


def pair_decode(value):
    return tuple(decode(x) for x in value)


def raw_map(pair):
    left, right = pair
    return tuple(right[0][left[0].index(p)] for p in range(len(left[0])))


def in_C(pair):
    left, right = pair
    if left[1] != right[1]:
        return False
    if left[2] == -1 or right[2] == -1:
        return left[2] == right[2] == -1
    return raw_map(pair)[left[2]] == right[2]


def fixed_dictionary(left, right):
    forward, reverse = {}, {}
    for j, (x, y) in enumerate(zip(left, right)):
        if x in forward and forward[x][0] != y:
            return {'first': j, 'earlier': forward[x][1], 'arrows': [[x, forward[x][0]], [x, y]]}
        if y in reverse and reverse[y][0] != x:
            return {'first': j, 'earlier': reverse[y][1], 'arrows': [[reverse[y][0], y], [x, y]]}
        forward.setdefault(x, (y, j))
        reverse.setdefault(y, (x, j))
    return None


def words(A, maximum):
    for size in range(maximum + 1):
        yield from product(range(A), repeat=size)
