"""Separate final C consumer. No A/B encoder, observer or decision imports."""
from domain847 import specs
from report847 import parse_entire

def body_checks(cfg, word, record, supplied, meter):
    meter.visit()
    faults = set()
    outputs = record['out']
    wanted_states, wanted_outputs = [], []
    for t in range(len(word)):
        state = []
        for voice in (0, 1):
            inputs = [e[1] for e in word[:t + 1] if e[0] == voice]
            meter.add(prefix_incidences=len(inputs), labels=len(inputs))
            state.append((cfg['reset'][voice] + sum(a + 1 for a in inputs)) % cfg['M'][voice])
        wanted_states.append(state)
        v, unused_a, k = word[t]
        wanted_outputs.append(cfg['C'][v][state[v]])
        if k != len([e for e in word[:t] if e[0] == v]):
            faults.add('local_index')
        if not 0 <= outputs[t] < cfg['N'] or outputs[t] not in cfg['C'][v]:
            faults.add('range')
    if record['states'] != wanted_states:
        faults.add('state')
    if outputs != wanted_outputs:
        faults.add('law')
    wire = [cfg['pred']] + outputs
    meter.add(pairs=len(outputs))
    if any(wire[t] == wire[t + 1] for t in range(len(outputs))):
        faults.add('no_double')
    #Reconstruct the supplied-access inverse using occurrence positions and
    #coordinate differences, without invoking the producing inverse.
    decoded = [None] * len(outputs)
    for v in (0, 1):
        positions = [t for t, voice in enumerate(supplied['schedule']) if voice == v]
        local_coords = [cfg['C'][v].index(outputs[t]) if outputs[t] in cfg['C'][v] else None
                        for t in positions]
        for k, t in enumerate(positions):
            before = [j for j in local_coords[:k] if j is not None]
            meter.add(prefix_incidences=k, labels=k)
            start = before[-1] if before else supplied['reset'][v]
            j = local_coords[k]
            a = None if j is None else (j - start - 1) % cfg['M'][v]
            if a is not None and a >= cfg['A'][v]:
                a = None
            decoded[t] = [v, a, k]
    rebuilt = None
    if all(e[1] is not None for e in decoded):
        rebuilt = []
        for t, (v, unused_a, unused_k) in enumerate(decoded):
            values = [e[1] for e in decoded[:t + 1] if e[0] == v]
            meter.add(prefix_incidences=len(values), labels=len(values))
            j = (supplied['reset'][v] + sum(a + 1 for a in values)) % cfg['M'][v]
            rebuilt.append(cfg['C'][v][j])
    if decoded != word:
        faults.add('source')
    if rebuilt != outputs:
        faults.add('reencryption')
    internal = []
    if record['decoded'] != decoded:
        internal.append('inverse_report')
    if record['reencrypted'] != rebuilt:
        internal.append('reencryption_report')
    return faults, internal

def row_checks(row, meter):
    issues, errors = body_checks(row['cfg'], row['word'], row['body'], row['access'], meter)
    if row['kind'] == 'copy':
        f, e = body_checks(row['other'], row['word'], row['copy_body'], row['copy_access'], meter)
        issues |= f; errors += e
        x, y = row['body']['out'], row['copy_body']['out']
        target = []
        for t, entry in enumerate(row['word']):
            voice = entry[0]
            left, right = row['cfg'], row['other']
            palette = left['C'][voice]
            if x[t] not in palette:
                target.append(None)
            else:
                j = palette.index(x[t])
                shifted = (j - left['reset'][voice] + right['reset'][voice]) % len(palette)
                target.append(right['C'][voice][shifted])
        if target != y:
            issues.add('translation')
        for t in range(len(x)):
            for u in range(len(x)):
                meter.add(pairs=1, labels=8)
                if (x[t] == x[u]) != (y[t] == y[u]):
                    issues.add('partition')
    return sorted(issues), errors

def consume(markdown, meter):
    parsed, errors = parse_entire(markdown, meter)
    if errors:
        return {'valid': False, 'errors': errors, 'rows': [], 'decision': 'INVALID'}
    meta, rows, decision = parsed
    #ENTIRE report has been parsed before these recipe/oracle comparisons.
    expected_claims = {'arbitrary_service_bound': None, 'period_event_gaps': [3, 2],
                       'extra_decode_events': 0, 'supplied_schedule_is_free': False,
                       'unknown_naming_is_free': False, 'full_occupancy_certified': False,
                       'source_arrival_time_claim': False, 'cadence_credit': False,
                       'eye_access': False, 'owner_gate_used': False}
    expected = specs(meta['domain'], meta['relabel'])
    ids = [s['id'] for s in expected]
    if meta['format'] != 'independent-stream847-v1' or meta['claims'] != expected_claims:
        errors.append('interface_claims')
    if meta['expected_ids'] != ids:
        errors.append('recipe_declarations')
    got_ids = [r['id'] for r in rows]
    desired_ids = ids if meta['complete'] else ids[:len(rows)]
    if got_ids != desired_ids or (not meta['complete'] and len(rows) >= len(ids)):
        errors.append('missing_duplicate_or_cap_rows')
    by_id = {s['id']: s for s in expected}
    checked, issue_counts = [], {}
    for row in rows:
        ident = row['id']
        recipe = by_id.get(ident)
        if recipe is None or any(row.get(k) != value for k, value in recipe.items()):
            errors.append('recipe:' + ident)
        issues, internal = row_checks(row, meter)
        errors.extend(x + ':' + ident for x in internal)
        if issues != row['issues']:
            errors.append('observation:' + ident)
        for issue in issues:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
        checked.append({'id': ident, 'issues': issues,
                        'events': len(row['word']), 'retained': True})
    chosen = 'INCOMPLETE' if not meta['complete'] else ('FAIL' if issue_counts else 'PASS')
    recomputed = {'rows': len(rows), 'issues': dict(sorted(issue_counts.items())),
                  'bad_rows': sum(bool(r['issues']) for r in checked), 'decision': chosen}
    if decision != recomputed:
        errors.append('report_decision')
    return {'valid': not errors, 'errors': errors, 'rows': checked,
            'decision': chosen, 'summary': recomputed}
