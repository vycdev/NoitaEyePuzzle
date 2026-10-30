"""Step 589: pilot, frozen full census, independent physical rebuild."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from itertools import product
import json
from pathlib import Path
import time

from domain589 import G, MUL, INV, compose, power, reconstruct, tables
from physical589 import add, distinguish, literal, physical_dp, trace, validate

ROOT = Path(__file__).resolve().parent
START = datetime.fromisoformat('2026-10-30T08:05:41+00:00').timestamp()


def dump(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


def checkpoint(stage, **extra):
    now = time.time()
    rec = {'utc': datetime.fromtimestamp(now, timezone.utc).isoformat(),
           'stage': stage, 'charged_seconds': round(now - START, 3), **extra}
    with (ROOT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(rec, sort_keys=True) + '\n')
    if now - START > 10800:
        raise RuntimeError('HARD_TIME_LIMIT')
    print(json.dumps(rec, sort_keys=True), flush=True)
    return rec


def relative_dp(spec, depth):
    """Paired-state quotient by the free common left action: d=g^-1 q."""
    m, read, up, act = (spec[k] for k in ['inputs', 'readers', 'updates', 'action_table'])
    result, witnesses = Counter(), {}

    def emit(key, count, path):
        result[key] += count
        if key not in witnesses or path < witnesses[key]:
            witnesses[key] = path

    def step(d, a, b):
        return MUL[MUL[INV[up[a]]][d]][up[b]]

    cur = {}
    for a in range(m):
        for b in range(m):
            if a != b:
                add(cur, step(0, a, b), 1, ((a, b),))
    for lag in range(1, depth + 1):
        nxt = {}
        for d, (count, word) in cur.items():
            for x in range(m):
                w = word + ((x, x),)
                if read[x] == act[d][read[x]]:
                    emit(f'C:K={1 if d == 0 else "inf"}:R={lag}', count, w)
                else:
                    add(nxt, step(d, x, x), count, w)
        cur = nxt
    for d, (count, word) in cur.items():
        emit(f'C:K={1 if d == 0 else "inf"}:R=inf', count, word)

    cur = {(0, 0): (1, ())}
    for tick in range(depth):
        nxt = {}
        for (d, first), (count, word) in cur.items():
            for a in range(m):
                for b in range(m):
                    if tick == 0 and a == b:
                        continue
                    w = word + ((a, b),)
                    rr = first
                    if tick > 0 and not rr and read[a] == act[d][read[b]]:
                        rr = tick
                    dd = step(d, a, b)
                    if dd == 0:
                        emit(f'D:K={tick+1}:R={rr or tick+1}', count, w)
                    else:
                        add(nxt, (dd, rr), count, w)
        cur = nxt
    for (d, rr), (count, word) in cur.items():
        emit(f'D:K=inf:R={rr or "inf"}', count, word)
    return dict(sorted(result.items())), {k: list(v) for k, v in sorted(witnesses.items())}


def normalized(result):
    return json.dumps(result, sort_keys=True, separators=(',', ':'))


def require_equal(a, b, label):
    if normalized(a) != normalized(b):
        raise AssertionError(f'FAILED_CONTROL: {label}')


def controls(domain, legal):
    expected = [0, 0, 1, 1, 2]
    assert [len(a['representatives']) for a in domain['actions']] == expected
    # Canonical presentation ordering need not order the two action types as 553 did.
    target = next(c for c in domain['cells'] if c['visited'] == 12960 and c['legal'] == 432)
    assert [target[k] for k in ['visited', 'reachable', 'covered', 'legal', 'collision']] == [12960,10080,9072,432,144]
    assert domain['legal_count'] == 570
    archived = json.loads((ROOT.parent / 'minimum_faithful_register_escape_v2_20261030' /
                           'witness_comparison.json').read_text())
    # Historical state numbering differs. Read its tables as data, reconstruct the
    # left action from its output rows, without any historical group/classifier code.
    e, t = archived['banks'], archived['transitions']
    read = e[0]
    # Output permutations natural+sign in the historical state's lex S3 numbering.
    from itertools import permutations
    oa = []
    for p in permutations(range(3)):
        sign = sum(p[i] > p[j] for i in range(3) for j in range(i+1,3)) % 2
        oa.append(list(p) + ([4,3] if sign else [3,4]))
    sa = []
    for a in oa:
        sa.append([next(q for q in range(6) if e[q] == [a[v] for v in e[p]])
                   for p in range(6)])
    physical = {'outputs': e, 'transitions': t, 'output_action': oa,
                'state_action': sa, 'labels': 5, 'inputs': 3}
    ar, ass = [1,2,0,3,4], [0,2,1,4,3]
    archived_spec = {'inputs': 3, 'labels': 5, 'readers': [0,1,3],
                     'updates': [2,1,1], 'action_table':
                     [list(compose(power(ar,i),power(ass,j))) for i,j in G]}
    assert all(validate(physical).values())
    for word, expected_path in zip([[1,0,2,1,0], [2,0,2,1,0]], archived['paths']):
        require_equal(trace(physical, word), expected_path, 'archived path')
    assert trace(physical, [1,0,2,1,0], after=True) != archived['paths'][0]
    # Fresh machines are constructed from the new presentation, not transplanted.
    fresh_ids = sorted({0, len(legal)//2, len(legal)-1,
                        next(s['id'] for s in legal if s['inputs'] == 3)})
    machines = [('archived', physical)] + [(f'fresh_{i}', tables(legal[i])) for i in fresh_ids]
    agreements = []
    for name, machine in machines:
        assert all(validate(machine).values())
        for depth in range(1,5):
            a = literal(machine, depth)
            b = physical_dp(machine, depth)
            require_equal(a, b, f'{name}:literal/physical depth{depth}')
            if name == 'archived':
                require_equal(a, relative_dp(archived_spec, depth),
                              f'{name}:literal/relative depth{depth}')
            else:
                require_equal(a, relative_dp(legal[int(name.split('_')[1])], depth),
                              f'{name}:literal/relative depth{depth}')
            agreements.append({'fixture': name, 'depth': depth, 'event_rows': len(a[0])})
    # Mutated first-return flag: an immediate fork produces four matches at lags
    # 1..4. A latest-match flag incorrectly reports 4 instead of preregistered 1.
    la = trace(physical, [1,0,0,0,0])
    lb = trace(physical, [2,0,0,0,0])
    equal_lags = [i for i in range(1,5) if la['outputs'][i] == lb['outputs'][i]]
    assert min(equal_lags) == 1 and max(equal_lags) == 4
    mutated = deepcopy(physical)
    mutated['outputs'][1][0] = (mutated['outputs'][1][0] + 1) % 5
    assert not validate(mutated)['covariance']
    invalid_results = {'covariance': validate(mutated)}
    mutated = deepcopy(physical)
    mutated['transitions'] = [[p]*3 for p in range(6)]
    assert not validate(mutated)['reachable'] and not validate(mutated)['no_doubles']
    invalid_results['unreachable_identity_updates'] = validate(mutated)
    mutated = deepcopy(physical)
    mutated['labels'] += 1
    mutated['output_action'] = [a + [5] for a in mutated['output_action']]
    assert not validate(mutated)['future_coverage']
    invalid_results['unused_label'] = validate(mutated)
    mutated = deepcopy(physical)
    mutated['output_action'] = [[0,1,2]+([4,3] if a[3] == 4 else [3,4]) for a in oa]
    assert not validate(mutated)['nonabelian_image'] and not validate(mutated)['faithful']
    invalid_results['abelian_sign_image'] = validate(mutated)
    mutated = deepcopy(physical)
    for p in range(6):
        mutated['transitions'][p][0] = p
    assert not validate(mutated)['no_doubles']
    invalid_results['identity_no_double'] = validate(mutated)
    mutated = deepcopy(physical)
    mutated['transitions'][1][0] = mutated['transitions'][0][0]
    assert not validate(mutated)['same_input_bijective']
    invalid_results['same_input_merge'] = validate(mutated)
    # Literal output-permutation products: concatenate updates in correct order.
    product_words = 0
    for spec in [legal[i] for i in fresh_ids]:
        act, up = spec['action_table'], spec['updates']
        for length in range(5):
            for word in product(range(spec['inputs']), repeat=length):
                g, p = 0, list(range(spec['labels']))
                for x in word:
                    g = MUL[g][up[x]]
                    p = list(compose(p, act[up[x]]))
                assert p == act[g]
                assert trace(tables(spec), word)['states'][-1] == g
                product_words += 1
    involutions = [a for a in range(1,6) if MUL[a][a] == 0]
    a,b = involutions[:2]
    assert a != b and MUL[a][a] == MUL[b][b] == 0
    return {'verdict': 'PASS', 'literal_dp_agreements': agreements,
            'fresh_fixture_ids': fresh_ids, 'archived_checks': validate(physical),
            'invalid_controls': invalid_results, 'update_product_words': product_words,
            'archived_machine': physical, 'archived_relative_spec': archived_spec,
            'abstract_distinct_involutions': [a,b], 'abstract_is_not_physical_certificate': True,
            'altered_emission_timing_detected': True, 'altered_first_return_detected': True,
            'harness_fixes': []}


def run_census(domain, legal, directory, physical=False):
    directory.mkdir(parents=True, exist_ok=False)
    totals, exists = Counter(), Counter()
    cells = defaultdict(Counter)
    cell_exists = defaultdict(Counter)
    chosen = {}
    per_tuple = []
    for spec in legal:
        machine = tables(spec)
        flags = validate(machine)
        assert all(flags.values()), (spec['id'], flags)
        counts, words = physical_dp(machine, 6) if physical else relative_dp(spec, 6)
        per_tuple.append({'id': spec['id'], 'counts': counts, 'witness_words': words})
        totals.update(counts)
        exists.update(counts.keys())
        cells[spec['cell']].update(counts)
        cell_exists[spec['cell']].update(counts.keys())
        for key, word in words.items():
            candidate = spec['id'], tuple(tuple(p) for p in word)
            if key not in chosen or candidate < chosen[key]:
                chosen[key] = candidate
    witnesses = {}
    for key, (sid, word) in sorted(chosen.items()):
        spec, word = legal[sid], list(word)
        machine = tables(spec)
        left = trace(machine, [a for a,b in word])
        right = trace(machine, [b for a,b in word])
        rec = {'tuple_id': sid, 'cell': spec['cell'], 'readers': spec['readers'],
               'updates': spec['updates'], 'machine': machine, 'paired_word': word,
               'left': left, 'right': right, 'physical_checks': validate(machine)}
        if key.startswith('D:') and ':K=inf:' not in key:
            k = int(key.split(':')[1].split('=')[1])
            assert left['states'][k] == right['states'][k]
            assert all(left['states'][j] != right['states'][j] for j in range(1,k))
            rr = next((r for r in range(1,k) if left['outputs'][r] == right['outputs'][r]), k)
            assert rr == int(key.rsplit('=',1)[1])
            rec['common_probe'] = 0
            rec['left_with_probe'] = trace(machine, [a for a,b in word]+[0])
            rec['right_with_probe'] = trace(machine, [b for a,b in word]+[0])
            if rr < k:
                p,q = left['states'][rr], right['states'][rr]
                assert p != q
                separating = distinguish(machine,p,q)
                assert separating is not None
                rec['earlier_output_match_states'] = [p,q]
                rec['earlier_output_match_inputs'] = list(word[rr])
                rec['distinguishing_common_word_from_match_states'] = separating
                rec['left_from_match_state'] = trace(machine,separating,p)
                rec['right_from_match_state'] = trace(machine,separating,q)
        if key.startswith('C:K=inf:') and not key.endswith('R=inf'):
            lag = int(key.rsplit('=',1)[1])
            p,q = left['states'][lag], right['states'][lag]
            assert p != q and left['outputs'][lag] == right['outputs'][lag]
            # Continue after the coincident emission's update, not before it.
            pp,qq = left['states'][lag+1], right['states'][lag+1]
            separating = distinguish(machine, pp, qq)
            assert separating is not None
            rec['output_only_coincidence_states'] = [p,q]
            rec['distinguishing_common_continuation'] = separating
            rec['left_continuation'] = trace(machine, separating, pp)
            rec['right_continuation'] = trace(machine, separating, qq)
            assert rec['left_continuation']['outputs'] != rec['right_continuation']['outputs']
        witnesses[key] = rec
    common_fixed = {}
    for cid, cts in sorted(cells.items()):
        m = next(s['inputs'] for s in legal if s['cell'] == cid)
        out = {}
        for key, count in cts.items():
            if not key.startswith('C:'):
                continue
            r = key.rsplit('=',1)[1]
            out[key] = count if r == 'inf' else count * m**(6-int(r))
        tuples = sum(s['cell'] == cid for s in legal)
        assert sum(out.values()) == tuples*m*(m-1)*m**6
        common_fixed[cid] = out
    summary = {'depth': 6, 'domain': domain,
               'event_prefix_counts': dict(sorted(totals.items())),
               'tuple_existence_counts': dict(sorted(exists.items())),
               'cell_event_prefix_counts': {c: dict(sorted(x.items())) for c,x in sorted(cells.items())},
               'cell_tuple_existence_counts': {c: dict(sorted(x.items())) for c,x in sorted(cell_exists.items())},
               'common_fixed_lag6_counts': common_fixed,
               'legal_tuples': len(legal), 'all_physical_machine_checks': True}
    dump(directory/'summary.json', summary)
    dump(directory/'witnesses.json', witnesses)
    dump(directory/'per_tuple.json', per_tuple)
    dump(directory/'legal_domain.json', legal)
    return summary, witnesses


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['pilot','full','rebuild','compare','manifest'])
    p.add_argument('--storage',type=Path,default=ROOT/'generated')
    args = p.parse_args()
    args.storage=args.storage.resolve()
    assert args.storage.is_relative_to(ROOT/'generated'), 'owned generated storage only'
    args.storage.mkdir(parents=True,exist_ok=True)
    checkpoint('BEFORE_'+args.stage.upper())
    if args.stage in ['pilot','full','rebuild']:
        t0 = time.perf_counter()
        domain, legal = reconstruct()
        domain_seconds = time.perf_counter()-t0
        if args.stage == 'pilot':
            check = controls(domain, legal)
            pilot = args.storage/'pilot'
            if pilot.exists():
                raise RuntimeError('pilot storage must be empty')
            pilot.mkdir()
            # Full counting/export/re-read route on archived and fresh machines.
            selected = [legal[i] for i in check['fresh_fixture_ids']]
            t1 = time.perf_counter()
            samples=[]
            for s in selected:
                counts, words = relative_dp(s,6)
                require_equal((counts,words),physical_dp(tables(s),6), 'depth6 physical forecast')
                samples.append({'id':s['id'],'counts':counts,'words':words})
            ac,aw=relative_dp(check['archived_relative_spec'],6)
            require_equal((ac,aw),physical_dp(check['archived_machine'],6),'archived depth6')
            samples.append({'id':'archived','counts':ac,'words':aw})
            dump(pilot/'export.json', samples)
            require_equal(samples,json.loads((pilot/'export.json').read_text()), 'export round trip')
            second = args.storage/'pilot_rebuild'
            second.mkdir(exist_ok=False)
            rebuilt=[]
            for s in selected:
                counts, words=physical_dp(tables(s),6)
                rebuilt.append({'id':s['id'],'counts':counts,'words':words})
            ac,aw=physical_dp(check['archived_machine'],6)
            rebuilt.append({'id':'archived','counts':ac,'words':aw})
            dump(second/'export.json', rebuilt)
            require_equal(samples,rebuilt,'pilot empty rebuild')
            seconds=time.perf_counter()-t1
            # Both engines plus physical validation, exports and reconstruction.
            forecast=2*(seconds/len(selected)*len(legal)+2*domain_seconds)
            remaining=10800-(time.time()-START)-1200
            check.update({'domain_seconds':domain_seconds,'pilot_depth6_seconds':seconds,
                          'pilot_tuple_count':len(selected),'doubled_full_rebuild_forecast_seconds':forecast,
                          'available_before_reserve_seconds':remaining,
                          'forecast_verdict':'PASS' if forecast<remaining else 'INFEASIBLE_FORECAST'})
            dump(ROOT/'pilot.json',check)
            assert forecast<remaining, 'INFEASIBLE_FORECAST'
        else:
            pre=json.loads((ROOT/'pilot.json').read_text())
            assert pre['verdict']==pre['forecast_verdict']=='PASS'
            out=args.storage/args.stage
            run_census(domain,legal,out,physical=args.stage=='rebuild')
    elif args.stage == 'compare':
        for name in ['summary.json','witnesses.json','per_tuple.json','legal_domain.json']:
            a=args.storage/'full'/name
            b=args.storage/'rebuild'/name
            require_equal(json.loads(a.read_text()),json.loads(b.read_text()),'full rebuild '+name)
        dump(ROOT/'rebuild.json',{'verdict':'PASS','matched_files':
             ['summary.json','witnesses.json','per_tuple.json','legal_domain.json'],
             'independent_rebuild_engine':'literal physical state-pair DP',
             'full_engine':'presentation relative-state DP',
             'all_selected_paths_literally_replayed':True})
    else:
        rows=[]
        for f in sorted((ROOT/'generated').rglob('*')):
            if f.is_file():
                b=f.read_bytes()
                rows.append({'path':str(f.relative_to(ROOT)),'bytes':len(b),
                             'sha256':hashlib.sha256(b).hexdigest()})
        dump(ROOT/'MANIFEST.json',rows)
    checkpoint('AFTER_'+args.stage.upper())


if __name__=='__main__':
    main()
