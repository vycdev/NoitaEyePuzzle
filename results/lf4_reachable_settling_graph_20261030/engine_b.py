"""Independent face-to-site machine and inverse decoder; no engine A imports."""


def reset(spec):
    return ({face: face for face in range(spec['N'])}, [], None)


def import_state(value):
    return ({face: site for site, face in enumerate(value['D'])}, list(value['h']),
            None if value['last'] == -1 else value['last'])


def export_state(state):
    positions, memory, last = state
    deck = [None] * len(positions)
    for face, site in positions.items():
        deck[site] = face
    return {'D': deck, 'h': list(memory), 'last': -1 if last is None else last}


def bank_and_metadata(state, spec):
    positions, memory, last = state
    by_site = {site: face for face, site in positions.items()}
    occupied = positions[last] if last is not None else None
    active = spec['guard'] and occupied in spec['readers']
    # Construct the temporary site -> face lookup by moving faces, independently.
    visible = dict(positions)
    if active:
        for face, site in positions.items():
            if site == occupied:
                visible[face] = spec['spare']
            elif site == spec['spare']:
                visible[face] = occupied
    at = {site: face for face, site in visible.items()}
    chart = [at[site] for site in range(spec['N'])]
    requested = []
    for a in range(spec['A']):
        k = (sum(memory) - a) % spec['A'] if spec['mode'] == 'LF4' else a
        requested.append(spec['readers'][k])
        chart[spec['readers'][a]] = at[spec['readers'][k]]
    return chart, requested, bool(active), occupied, by_site


def advance(state, a, face, spec):
    positions, memory, _ = state
    inverse_action = {target: source for source, target in enumerate(spec['actions'][a])}
    return ({f: inverse_action[site] for f, site in positions.items()},
            (memory + [a])[-3:], face)


def step(state, a, spec):
    chart, requested, active, occupied, by_site = bank_and_metadata(state, spec)
    face = chart[spec['readers'][a]]
    effective = spec['spare'] if active and requested[a] == occupied else requested[a]
    after = advance(state, a, face, spec)
    trace = {'before': export_state(state), 'input': a, 'face': face,
             'requested_reader': requested[a], 'effective_reader': effective,
             'raw_face': by_site[requested[a]], 'bank': [chart[r] for r in spec['readers']],
             'full_effective': chart, 'guard_bank_activation': active,
             'selected_emission_change': face != by_site[requested[a]],
             'after': export_state(after)}
    return after, trace


def inverse(state, face, spec):
    positions, memory, last = state
    if face not in positions:
        raise ValueError('unknown face')
    occupied = positions[last] if last is not None else None
    active = spec['guard'] and occupied in spec['readers']
    site = positions[face]
    if active:
        if site == spec['spare']:
            site = occupied
        elif site == occupied:
            site = spec['spare']
    if site not in spec['readers']:
        raise ValueError('face outside instantaneous reader bank')
    k = spec['readers'].index(site)
    a = (sum(memory) - k) % spec['A'] if spec['mode'] == 'LF4' else k
    return advance(state, a, face, spec), a


def run(word, spec, state=None):
    state = reset(spec) if state is None else state
    traces = []
    for a in word:
        state, trace = step(state, a, spec)
        traces.append(trace)
    return state, traces


def equality_kernel(left, right):
    for j in range(len(left)):
        for i in range(j):
            if (left[i] == left[j]) != (right[i] == right[j]):
                return j
    return None


def in_C(values):
    left, right = [import_state(v) for v in values]
    if left[1] != right[1]:
        return False
    if left[2] is None or right[2] is None:
        return left[2] is right[2] is None
    return left[0][left[2]] == right[0][right[2]]
