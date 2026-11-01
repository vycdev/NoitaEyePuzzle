"""B: direct prefix sums/first differences. Imports no A algorithms or outputs."""

def encode(cfg, word, meter, mutant='lawful', step=1):
    if mutant != 'lawful' or step != 1:
        raise ValueError('B route is lawful only')
    streams = [[x[1] for x in word if x[0] == v] for v in (0, 1)]
    seen = [0, 0]
    outputs, states = [], []
    for v, unused_a, unused_k in word:
        seen[v] += 1
        coordinates = []
        for u in (0, 1):
            prefix = streams[u][:seen[u]]
            meter.add(prefix_incidences=len(prefix), labels=len(prefix))
            coordinates.append((cfg['reset'][u] + len(prefix) + sum(prefix)) % cfg['M'][u])
        outputs.append(cfg['C'][v][coordinates[v]])
        states.append(coordinates)
        meter.add(transitions=1)
    return {'out': outputs, 'states': states}

def invert(cfg, out, supplied, meter):
    schedule = supplied['schedule']
    answer = [None] * len(out)
    for v in (0, 1):
        positions = [t for t, u in enumerate(schedule) if u == v]
        coords = [cfg['C'][v].index(out[t]) if out[t] in cfg['C'][v] else None
                  for t in positions]
        for k, t in enumerate(positions):
            #A foreign coordinate leaves the previous valid coordinate intact,
            #matching the documented reject-but-retain inverse convention.
            prior_valid = [q for q in coords[:k] if q is not None]
            meter.add(prefix_incidences=k, labels=k)
            p = prior_valid[-1] if prior_valid else supplied['reset'][v]
            j = coords[k]
            d = None if j is None else (j - p - 1) % cfg['M'][v]
            a = d if d is not None and d < cfg['A'][v] else None
            answer[t] = [v, a, k]
            meter.add(transitions=int(j is not None))
    return answer

def reencrypt(cfg, decoded, supplied, meter):
    if any(x[1] is None for x in decoded):
        return None
    outputs = []
    for t, (v, unused_a, unused_k) in enumerate(decoded):
        prefix = [x[1] for x in decoded[:t + 1] if x[0] == v]
        meter.add(prefix_incidences=len(prefix), labels=len(prefix), transitions=1)
        j = (supplied['reset'][v] + len(prefix) + sum(prefix)) % cfg['M'][v]
        outputs.append(cfg['C'][v][j])
    return outputs

def observe_row(row, meter):
    issues = set()
    for key, cfg, acc in [('body', row['cfg'], row['access'])] + (
            [('copy_body', row['other'], row['copy_access'])] if row['kind'] == 'copy' else []):
        meter.visit()
        body, word = row[key], row['word']
        desired_out, desired_states = [], []
        for t, (v, a, k) in enumerate(word):
            prefix = word[:t + 1]
            coordinates = []
            for u in (0, 1):
                local = [b for w, b, unused in prefix if w == u]
                meter.add(prefix_incidences=len(local), labels=len(local))
                coordinates.append((cfg['reset'][u] + len(local) + sum(local)) % cfg['M'][u])
            desired_out.append(cfg['C'][v][coordinates[v]])
            desired_states.append(coordinates)
            if k != sum(x[0] == v for x in word[:t]):
                issues.add('local_index')
        if desired_out != body['out']:
            issues.add('law')
        if desired_states != body['states']:
            issues.add('state')
        if body['decoded'] != word:
            issues.add('source')
        if body['reencrypted'] != body['out']:
            issues.add('reencryption')
        if any(x not in cfg['C'][v] or not 0 <= x < cfg['N']
               for (v, unused_a, unused_k), x in zip(word, body['out'])):
            issues.add('range')
        augmented = [cfg['pred']] + body['out']
        meter.add(pairs=len(body['out']))
        if any(a == b for a, b in zip(augmented, augmented[1:])):
            issues.add('no_double')
    if row['kind'] == 'copy':
        a, b = row['body']['out'], row['copy_body']['out']
        transformed = []
        for (v, unused_a, unused_k), x in zip(row['word'], a):
            cfg, c2 = row['cfg'], row['other']
            if x not in cfg['C'][v]:
                transformed.append(None)
            else:
                j = cfg['C'][v].index(x)
                offset = c2['reset'][v] - cfg['reset'][v]
                transformed.append(c2['C'][v][(j + offset) % cfg['M'][v]])
        if transformed != b:
            issues.add('translation')
        for i in range(len(a)):
            for j in range(len(a)):
                meter.add(pairs=1, labels=8)
                if (a[i] == a[j]) != (b[i] == b[j]):
                    issues.add('partition')
    return sorted(issues)
