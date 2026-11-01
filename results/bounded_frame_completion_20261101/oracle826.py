"""Bounded physical assignment observer; no phase-formula/model imports."""
from math import factorial


STATS = {'calls': 0, 'operations': 0, 'bound_sum': 0, 'placements': 0,
         'witness_labels': 0, 'rejections': 0, 'max_operations': 0,
         'candidate_search_entries': 0}
LAST = None


class Meter:
    def __init__(self, n, length, frames):
        self.bound = 20*(length+frames*n+3*n+frames+1)
        self.ops = 2*frames*n  # Physical slots and direct label-indexed first sites.
        self.ready = False
        self.placements = 0

    def candidate_search(self):
        raise AssertionError('FACTORIAL_SEARCH_FORBIDDEN')

    def place(self):
        assert self.ready, 'PREFLIGHT_REQUIRED_BEFORE_PLACEMENT'
        self.ops += 1
        self.placements += 1

    def finish(self, ok, labels):
        global LAST
        assert self.ops <= self.bound, 'OPERATION_BOUND_EXCEEDED'
        LAST = {'operations': self.ops, 'bound': self.bound,
                'placements': self.placements, 'witness_labels': labels,
                'accepted': ok, 'preflight_complete': self.ready}
        STATS['calls'] += 1
        STATS['operations'] += self.ops
        STATS['bound_sum'] += self.bound
        STATS['placements'] += self.placements
        STATS['witness_labels'] += labels
        STATS['rejections'] += int(not ok)
        STATS['max_operations'] = max(STATS['max_operations'], self.ops)


def phase(w, n, s):
    assert n >= 3 and 0 <= s < n and all(0 <= x < n for x in w)
    frames = (s+len(w)+n-1)//n if w else 1
    meter = Meter(n, len(w), frames)
    slots = [[None]*n for _ in range(frames)]
    first = [[-1]*n for _ in range(frames)]
    conflicts = []
    for i, x in enumerate(w):
        f, at = divmod(s+i, n)
        slots[f][at] = x
        if first[f][x] >= 0:
            conflicts.append([first[f][x], i])
        else:
            first[f][x] = i
        meter.ops += 1
    adjacent = []
    for i in range(len(w)-1):
        meter.ops += 1
        if w[i] == w[i+1]:
            adjacent.append([i, i+1])
    meter.ready = True
    if adjacent or conflicts:
        c = {'kind': 'adjacent' if adjacent else 'same_frame',
             'sites': (adjacent or conflicts)[0]}
        meter.finish(False, 0)
        return {'s': s, 'ok': False, 'certificate': c}
    core = []
    for f, frame in enumerate(slots):
        missing = []
        for label in range(n):
            meter.ops += 1
            if first[f][label] < 0:
                missing.append(label)
        at = 0
        for index in range(n):
            meter.ops += 1
            if frame[index] is None:
                meter.place()
                frame[index] = missing[at]
                at += 1
        assert at == len(missing)
        core.extend(frame)
        meter.ops += n
    # Independent lexicographically first guard permutations, no candidate iterator.
    left = [x for x in range(n)]
    right = [x for x in range(n)]
    meter.ops += 2*n
    if core[0] == n-1:
        left = left[:-2]+[n-1, n-2]
    if core[-1] == 0:
        right = [1, 0]+right[2:]
    meter.finish(True, len(core)+2*n)
    return {'s': s, 'ok': True, 'certificate': {'kind': 'extension',
            'core': core, 'left': left, 'right': right}}


def encode(ranks, n, entering=0):
    answer, cursor = [], entering
    for value in ranks:
        assert 0 <= value < 2**(((n-1)*factorial(n-1)).bit_length()-1)
        f = 1
        while value >= factorial(n-1):
            value -= factorial(n-1)
            f += 1
        base = list(range(f+1, n))+list(range(f))
        order = [f]
        while base:
            branch = factorial(len(base)-1)
            index = 0
            while value >= branch:
                value -= branch
                index += 1
            order.append(base[index])
            base = base[:index]+base[index+1:]
        emitted = [(x+cursor) % n for x in order]
        answer.extend(emitted)
        cursor = emitted[-1]
    return answer


def decode(out, n, entering=0):
    assert not len(out) % n
    answer, previous = [], entering
    for start in range(0, len(out), n):
        rel = [(v-previous) % n for v in out[start:start+n]]
        assert sorted(rel) == list(range(n)) and rel[0] != 0
        order = list(range(rel[0]+1, n))+list(range(rel[0]))
        indices = [order.index(v) for v in rel[1:]]
        rank = (rel[0]-1)*factorial(n-1)
        for i, x in enumerate(indices):
            rank += sum(y < x for y in indices[i+1:])*factorial(n-2-i)
        assert rank < 2**(((n-1)*factorial(n-1)).bit_length()-1)
        answer.append(rank)
        previous = out[start+n-1]
    return answer


def relabelling(a, b, n):
    assert len(a) == len(b)
    images = []
    for x in range(n):
        ys = {b[i] for i, v in enumerate(a) if v == x}
        if len(ys) != 1:
            return None
        images.append(next(iter(ys)))
    return images if sorted(images) == list(range(n)) else None
