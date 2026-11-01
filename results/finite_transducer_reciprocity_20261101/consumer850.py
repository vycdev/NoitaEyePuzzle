"""Entire-report parser and final edge-constraint consumer; imports neither A nor B."""
from collections import Counter
import json


def audit_graph(m, meter):
    root = (m['reset'],)*2
    todo = [root]; route = {root: []}; edges = []; i = 0; bad = None
    while i < len(todo):
        pair = todo[i]; i += 1
        for a in range(m['A']):
            q, r = pair; b = m['pi'][q][a]; c = m['pi'][r][b]
            target = (m['delta'][q][a], m['delta'][r][b])
            meter.add('visits'); meter.add('transitions', 2); meter.add('labels', 6)
            edges.append([q, r, a, b, c, *target])
            if c != a and bad is None:
                bad = route[pair]+[a]
            if target not in route:
                route[target] = route[pair]+[a]; todo.append(target)
    return dict(verdict='YES' if bad is None else 'NO', witness=bad,
                pairs=[list(p) for p in sorted(route)], edges=sorted(edges),
                parents=[[q, r, route[q, r]] for q, r in sorted(route)],
                unreachable=[[q, r] for q in range(m['Q']) for r in range(m['Q']) if (q, r) not in route])


def consume(report, expected_models, meter):
    errors = Counter(); details = []; checks = Counter()

    def check(ok, name, detail=None):
        checks[name] += 1; meter.add('visits')
        if not ok:
            errors[name] += 1
            if len(details) < 20:
                details.append([name, detail])

    check(report['schema'] == 'finite-source-reciprocity850-v1', 'schema')
    check(len(report['models']) == len(expected_models), 'all_models')
    expected_rows = []; certs = {}; verdicts = Counter(); edge_count = 0
    for index, m in enumerate(expected_models):
        meter.add('rows', 3)  # parsed model, certificate consumer, summary visit
        item = report['models'][index]
        check(item['table'] == m, 'input_table', m['id'])
        expected = audit_graph(m, meter)
        cert = item['certificate']; certs[m['id']] = expected
        # Entire report graph parse, closure comparison, all parents/pairs and
        # unreachable complement are paid even when a mismatch was found.
        meter.add('visits', 2*len(expected['edges'])+3*len(expected['pairs'])+len(expected['unreachable']))
        if cert['verdict'] == 'INCOMPLETE':
            check(not report['complete'], 'incomplete_not_complete', m['id'])
            check(cert['witness'] is None, 'incomplete_no_witness', m['id'])
            verdicts['INCOMPLETE'] += 1
        else:
            edge_count += len(expected['edges'])
            for field in ('verdict', 'witness', 'pairs', 'edges', 'parents', 'unreachable'):
                check(cert[field] == expected[field], 'certificate_'+field, m['id'])
            verdicts[cert['verdict']] += 1
        words = [list(w) for w in m['words']]
        if expected['witness'] is not None and expected['witness'] not in words:
            words.append(expected['witness'])
        for word in sorted(words, key=lambda w: (len(w), w)):
            expected_rows.append((m, word))
    check(len(report['traces']) == len(expected_rows), 'all_traces')
    empties = 0; unchanged = 0; physical_source_failures = 0; inverse_failures = 0
    # Entire parser completes before final consumer is invoked by worker. This
    # function checks every row even when a preceding row has failed semantics.
    for row_index, ((m, word), row) in enumerate(zip(expected_rows, report['traces'])):
        meter.add('rows', 4)  # parsed trace, observer/decision verification, final summary
        meter.add('constructions')  # one fused path constraint verification
        check(row['model'] == m['id'] and row['word'] == word, 'trace_identity', row_index)
        empties += not word
        f, s, inv, replay = [row[key] for key in ('first', 'second', 'inverse', 'replay')]
        for name, path in (('first', f), ('second', s), ('replay', replay)):
            length = len(path['src'])
            check(len(path['out']) == length and len(path['states']) == length+1 and
                  len(path['coords']) == length+1, 'path_lengths', [row_index, name])
            check(path['states'][0] == m['reset'] and path['coords'][0] == 0,
                  'physical_reset', [row_index, name])
            for j, a in enumerate(path['src']):
                q = path['states'][j]; b = path['out'][j]
                meter.add('transitions'); meter.add('labels', 8)
                check(b == m['pi'][q][a], 'physical_output', [row_index, name, j])
                check(path['states'][j+1] == m['delta'][q][a], name+'_update', [row_index, j])
                check(path['coords'][j+1] == (path['coords'][j]+1+b) % m['N'],
                      'physical_carrier', [row_index, name, j])
                check(path['coords'][j+1] != path['coords'][j], 'no_double', [row_index, name, j])
        check(f['src'] == word and s['src'] == f['out'], 'second_source', row_index)
        check(inv['coords'] == f['coords'] and inv['src'] == f['out'], 'inverse_wire', row_index)
        check(len(inv['states']) == len(word)+1 and len(inv['out']) == len(word), 'inverse_lengths', row_index)
        check(inv['states'][0] == m['reset'], 'inverse_reset', row_index)
        for j, (b, a) in enumerate(zip(inv['src'], inv['out'])):
            q = inv['states'][j]
            meter.add('transitions'); meter.add('labels', 8)
            check((f['coords'][j+1]-f['coords'][j]-1) % m['N'] == b, 'inverse_decode', row_index)
            check(m['pi'][q][a] == b, 'inverse_output', row_index)
            check(inv['states'][j+1] == m['delta'][q][a], 'inverse_update', [row_index, j])
        check(replay['src'] == inv['out'], 'replay_source', row_index)
        check(row['reciprocal'] == (s['out'] == word), 'observer_reciprocal', row_index)
        check(row['invertible'] == (inv['out'] == word), 'observer_inverse', row_index)
        check(row['replay_ok'] == (replay['coords'] == f['coords']), 'observer_replay', row_index)
        check(inv['out'] == word, 'source_inverse', row_index)
        check(replay['coords'] == f['coords'], 'source_replay', row_index)
        cert = certs[m['id']]
        if cert['verdict'] == 'YES':
            check(s['out'] == word, 'yes_source_identity', row_index)
        if word == cert['witness']:
            check(s['out'] != word, 'no_witness_source', row_index)
        physical_source_failures += s['out'] != word
        inverse_failures += inv['out'] != word
        unchanged += inv['out'] == word and s['out'] == word
    complete = report['complete'] and not verdicts['INCOMPLETE']
    check(report['summary'] == dict(models=len(expected_models), traces=len(expected_rows),
                                   yes=verdicts['YES'], no=verdicts['NO'], incomplete=verdicts['INCOMPLETE'],
                                   edges=edge_count, empty=empties), 'complete_summary')
    return dict(status='REJECT' if errors else 'PASS' if complete else 'INCOMPLETE',
                errors=dict(sorted(errors.items())), checks=dict(sorted(checks.items())),
                details=details, models=len(expected_models), traces=len(expected_rows),
                verdicts=dict(sorted(verdicts.items())), empty=empties, product_edges=edge_count,
                source_disagreements=physical_source_failures, inverse_failures=inverse_failures,
                unchanged=unchanged)


def parse_entire(raw, meter):
    meter.add('bytes', len(raw))
    report = json.loads(raw)
    # Walk ALL report JSON nodes, including unused fields; no prefix parser.
    stack = [report]
    while stack:
        value = stack.pop()
        meter.add('labels')
        if isinstance(value, dict):
            stack.extend(value.values())
        elif isinstance(value, list):
            stack.extend(value)
    return report
