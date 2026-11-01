"""A: chronological two-register physical machine, own-subsequence inverse."""

def encode(cfg, word, meter, mutant='lawful', step=1):
    state = cfg['reset'][:]
    out, states = [], []
    for v, a, unused_k in word:
        state[v] = (state[v] + step + a) % cfg['M'][v]
        meter.add(transitions=1)
        if mutant == 'inactive':
            u = 1 - v
            state[u] = (state[u] + 1 + a) % cfg['M'][u]
            meter.add(transitions=1)
        j = state[v]
        emitted = cfg['C'][v][j]
        if mutant == 'overlap' and v == 1:
            emitted = cfg['C'][0][j % cfg['M'][0]]
        out.append(emitted)
        states.append(state[:])
    return {'out': out, 'states': states}

def invert(cfg, out, supplied, meter):
    p = supplied['reset'][:]
    k = [0, 0]
    ans = []
    for v, label in zip(supplied['schedule'], out):
        if label not in cfg['C'][v]:
            a = None
        else:
            j = cfg['C'][v].index(label)
            d = (j - p[v] - 1) % cfg['M'][v]
            a = d if d < cfg['A'][v] else None
            p[v] = j
            meter.add(transitions=1)
        ans.append([v, a, k[v]])
        k[v] += 1
    return ans

def reencrypt(cfg, decoded, supplied, meter):
    if any(x[1] is None for x in decoded):
        return None
    c = dict(cfg, reset=supplied['reset'])
    return encode(c, decoded, meter)['out']

def observe_body(cfg, word, body, supplied, meter):
    meter.visit()
    issues = []
    state = cfg['reset'][:]
    previous = cfg['pred']
    correct_states, local_index = [], [0, 0]
    for t, (v, a, k) in enumerate(word):
        if k != local_index[v]:
            issues.append('local_index')
        local_index[v] += 1
        state[v] = (state[v] + 1 + a) % cfg['M'][v]
        meter.add(transitions=1)
        correct_states.append(state[:])
        label = body['out'][t]
        if label not in cfg['C'][v] or not 0 <= label < cfg['N']:
            issues.append('range')
        if label == previous:
            issues.append('no_double')
        previous = label
        meter.add(pairs=1)
    if correct_states != body['states']:
        issues.append('state')
    if body['decoded'] != word:
        issues.append('source')
    if body['reencrypted'] != body['out']:
        issues.append('reencryption')
    #The inactive mutant may preserve outputs on unary tiny cells but must still
    #be rejected on its concrete altered inactive register histories.
    expected = []
    for t, (v, unused_a, unused_k) in enumerate(word):
        expected.append(cfg['C'][v][correct_states[t][v]])
    if expected != body['out']:
        issues.append('law')
    return set(issues)

def observe_row(row, meter):
    issues = observe_body(row['cfg'], row['word'], row['body'], row['access'], meter)
    if row['kind'] == 'copy':
        issues |= observe_body(row['other'], row['word'], row['copy_body'],
                               row['copy_access'], meter)
        out, other = row['body']['out'], row['copy_body']['out']
        cfg, c2 = row['cfg'], row['other']
        translated = []
        for (v, unused_a, unused_k), x in zip(row['word'], out):
            if x not in cfg['C'][v]:
                translated.append(None)
            else:
                j = cfg['C'][v].index(x)
                translated.append(c2['C'][v][(j + c2['reset'][v] - cfg['reset'][v])
                                               % cfg['M'][v]])
        if translated != other:
            issues.add('translation')
        for i in range(len(out)):
            for j in range(len(out)):
                meter.add(pairs=1, labels=8)
                if (out[i] == out[j]) != (other[i] == other[j]):
                    issues.add('partition')
    return sorted(issues)
