"""Frozen projection -> original-H path -> residual -> q/count -> tables route."""
import copy
import hashlib
import json
import math
import time
from collections import Counter
from fractions import Fraction

import calculation as calc
import exporter
import path_reference as ref
import span_reference
from common import blob, dump, load, manifest

HORIZONS = (0, 256, 2048)
MAIN_DOMAIN = 478200000
PILOT_DOMAIN = 478100000


def independent_bases(packet, P, openings):
    """Position-map implementation independent of reference array masks."""
    assert sorted(P) == list(range(len(P))), 'P permutation'
    result = []
    for i, source in enumerate(packet['S']):
        positions = {t: v for t, v in enumerate(source) if t <= openings[i]}
        for h in packet['H']:
            for body, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
                if body != i:
                    continue
                for t in range(start, start+h['length']):
                    value = P[source[t]]
                    if t in positions:
                        assert positions[t] == value, 'must-fixed conflict'
                    positions[t] = value
        row = [positions.get(t) for t in range(len(source))]
        assert Counter(v for v in row if v is not None) <= Counter(source), 'hist capacity'
        assert all(a is None or a != b for a, b in zip(row, row[1:])), 'known adjacency'
        result.append(row)
    return result


def states(packet):
    """Literal unchanged tagged original-H chain. No completion draws here."""
    span_reference.original_spans(packet['S'], packet['H'])
    _, _, must = ref.masks(packet, ref.OPEN)
    rng = ref.RNG(packet['trial'], packet['id'])
    P = list(range(83))
    accepted = 0
    digest = hashlib.sha256()
    result = []
    for horizon in range(2049):
        if horizon in HORIZONS:
            bases = ref.bases(packet, P)
            assert bases == independent_bases(packet, P, ref.OPEN)
            result.append(dict(horizon=horizon, P=P.copy(), accepted=accepted,
                               proposal_decisions_sha256=digest.hexdigest()))
        if horizon == 2048:
            break
        a, b = rng.below(83), rng.below(83)
        ok = False
        if a != b and a not in must and b not in must:
            Q = P.copy()
            Q[a], Q[b] = Q[b], Q[a]
            partial = ref.bases(packet, Q)
            assert (partial is not None) == ref.independent_partial(packet, Q, ref.OPEN)
            if partial is not None:
                P, ok = Q, True
                accepted += 1
        digest.update(bytes([ok]))
    meta = packet['path_metadata']
    assert meta['rng_tags'] == [370000000, 'block-null', packet['trial'], packet['id']]
    receipt = meta['saved_null_receipt']
    assert P == receipt['P'] and accepted == receipt['accepted'], 'saved tagged path'
    assert receipt['proposals'] == 2048
    return result


def cell(source, base, trials, seed, identity):
    pool, d = calc.residual(source, base)
    # Independent multinomial denominator from incremental combinations.
    left = len(pool)
    second_d = 1
    for n in Counter(pool).values():
        second_d *= math.comb(left, n)
        left -= n
    assert second_d == d, 'q denominator'
    exact = calc.exact_count(source, base)
    obs = calc.probes(source, base, trials, seed)
    bound = calc.bounds(exact, obs)
    delta = calc.floor_delta(len(pool))
    lo, hi = map(Fraction, bound['q_interval'])
    floor_interval = [str(max(Fraction(0), lo-delta)), str(min(Fraction(1), hi+delta))]
    if exact['c'] in (0, d):
        floor_interval = [str(Fraction(exact['c'], d))]*2
    return dict(**identity, base=base, residual_histogram=sorted(Counter(pool).items()),
                free_positions=len(pool), d=str(d), exact=exact, observation=obs, bounds=bound,
                iid_floor_one_shuffle_TV_bound=str(delta),
                iid_floor_q_interval=floor_interval)


def verify_cell(packet, state, row, openings=ref.OPEN):
    """Rehashed semantic faults must fail even with valid file hashes."""
    base = independent_bases(packet, state['P'], openings)[row['body']]
    assert row['base'] == base, 'semantic base/original-H/P/opening'
    source = packet['S'][row['body']]
    pool, d = calc.residual(source, base)
    assert row['residual_histogram'] == [list(x) for x in sorted(Counter(pool).items())] or row['residual_histogram'] == sorted(Counter(pool).items()), 'semantic residual bag'
    assert row['d'] == str(d) and row['exact']['d'] == str(d), 'semantic denominator'
    exact = calc.exact_count(source, base)
    assert exact == row['exact'], 'semantic exact count'
    assert row['bounds'] == calc.bounds(exact, row['observation']), 'semantic q interval/count'
    if row['observation']['first_order'] is not None:
        assert calc.legal_b(source, base, row['observation']['first_order']), 'positive witness'
    return True


def reduce_cells(rows, state_rows):
    groups = {}
    for row in rows:
        groups.setdefault((row['trial'], row['horizon']), []).append(row)
    result = []
    for state in state_rows:
        key = state['trial'], state['horizon']
        cells = groups[key]
        assert [c['body'] for c in cells] == list(range(9))
        agg = calc.aggregate(cells)
        floor_cells = copy.deepcopy(cells)
        for c in floor_cells:
            c['bounds']['q_interval'] = c['iid_floor_q_interval']
        floor_agg = calc.aggregate(floor_cells)
        result.append(dict(**state, **agg,
                           iid_floor_A_C_interval_float=floor_agg['A_C_interval_float'],
                           iid_floor_log_failure_union_upper=floor_agg['log_failure_union_upper'],
                           exact_zero_bodies=[c['body'] for c in cells if c['exact']['c'] == 0],
                           positive_witness_bodies=[c['body'] for c in cells if c['observation']['successes'] > 0],
                           q_lower_min=min(float(Fraction(c['bounds']['q_interval'][0])) for c in cells),
                           q_upper_max=max(float(Fraction(c['bounds']['q_interval'][1])) for c in cells)))
    return result


def summaries(cells, aggregated):
    by_trial = {}
    for row in aggregated:
        by_trial.setdefault(row['trial'], []).append(row)
    ratios = []
    for trial, rows in by_trial.items():
        # Range among these three positions only, retaining repeated positions.
        lows = [r['log2M_interval'][0] for r in rows]
        highs = [r['log2M_interval'][1] for r in rows]
        if '-inf' in lows or '-inf' in highs:
            interval = ['UNKNOWN_ZERO_OR_INFINITE', 'UNKNOWN_ZERO_OR_INFINITE']
        else:
            interval = [max(0.0, max(lows)-min(highs)), max(highs)-min(lows)]
        ratios.append(dict(trial=trial, language=rows[0]['language'],
                           log2_sampled_max_over_min_M_interval=interval,
                           positions=len(rows), distinct_P=len({tuple(r['P']) for r in rows})))
    statuses = Counter(c['exact']['status'] for c in cells)
    qs = [float(Fraction(q)) for c in cells for q in c['bounds']['q_interval']]
    logs = [v for r in aggregated for v in r['log2M_interval'] if isinstance(v, (int, float))]
    return dict(originals=len(by_trial), states=len(aggregated), body_state_cells=len(cells),
                trials=sum(c['observation']['trials'] for c in cells),
                successes=sum(c['observation']['successes'] for c in cells),
                per_cell_success_range=[min(c['observation']['successes'] for c in cells), max(c['observation']['successes'] for c in cells)],
                q_interval_envelope=[min(qs), max(qs)], exact_count_statuses=dict(statuses),
                exact_zero_cells=sum(c['exact']['c'] == 0 for c in cells),
                positive_witness_cells=sum(c['observation']['successes'] > 0 for c in cells),
                zero_observed_cells=sum(c['observation']['successes'] == 0 for c in cells),
                unique_trial_P=sum(r['distinct_P'] for r in ratios),
                repeated_design_positions=sum(r['positions']-r['distinct_P'] for r in ratios),
                finite_log2M_bound_envelope=[min(logs), max(logs)] if logs else None,
                infinite_log_bound_states=sum(r['infinite_log_bound'] for r in aggregated),
                A_C_lower_min=min(r['A_C_interval_float'][0] for r in aggregated),
                largest_log_failure_union_upper=max((r['log_failure_union_upper'] for r in aggregated if r['log_failure_union_upper'] != '-inf'), default='-inf'),
                iid_floor_one_shuffle_delta_max=max(float(Fraction(c['iid_floor_one_shuffle_TV_bound'])) for c in cells),
                iid_floor_A_C_lower_min=min(r['iid_floor_A_C_interval_float'][0] for r in aggregated),
                iid_floor_largest_log_failure_union_upper=max((r['iid_floor_log_failure_union_upper'] for r in aggregated if r['iid_floor_log_failure_union_upper'] != '-inf'), default='-inf'),
                ratios=ratios, confidence_family=calc.FAMILY, family_alpha='1/20',
                scope='sampled deterministic design positions; inference conditional on iid probes only')


def write_products(out, cells, state_rows):
    from reporting import prose
    (out/'cells.jsonl').write_text(''.join(json.dumps(c, sort_keys=True, separators=(',', ':'))+'\n' for c in cells))
    dump(out/'states.json', state_rows)
    dump(out/'measurement_seal.json', {name: blob(out/name) for name in ('projection.jsonl', 'cells.jsonl', 'states.json')})
    # Numerical products consume the serialized, sealed measurements.
    cells = [json.loads(line) for line in (out/'cells.jsonl').read_text().splitlines()]
    state_rows = load(out/'states.json')
    aggregate = reduce_cells(cells, state_rows)
    dump(out/'per_P.json', aggregate)
    summary = summaries(cells, aggregate)
    dump(out/'summary.json', summary)
    (out/'per_P.tsv').write_text('trial\tlanguage\thorizon\tduplicate_of\tlog2M_lower\tlog2M_upper\tA_C_lower\tA_C_upper\tln_failure_upper\n'+''.join(
        '\t'.join(str(x) for x in (r['trial'], r['language'], r['horizon'], r['duplicate_of'],
                                   *r['log2M_interval'], *r['A_C_interval_float'], r['log_failure_union_upper']))+'\n'
        for r in aggregate))
    (out/'numerical_report.md').write_text(prose(summary, aggregate))
    return summary


def run_study(out, trials, pilot=False):
    originals = exporter.export(out)
    if pilot:
        selected = [p for language in ('en', 'fi') for p in [p for p in originals if p['language'] == language][:2]]
    else:
        selected = originals
    cells, state_rows = [], []
    for index, packet in enumerate(selected):
        global_index = next(i for i, p in enumerate(originals) if p['trial'] == packet['trial'])
        seen = {}
        for hindex, state in enumerate(states(packet)):
            P = tuple(state['P'])
            duplicate = seen.get(P)
            seen.setdefault(P, state['horizon'])
            bases = independent_bases(packet, state['P'], ref.OPEN)
            state_rows.append(dict(**state, trial=packet['trial'], language=packet['language'], duplicate_of=duplicate))
            for body, (source, base) in enumerate(zip(packet['S'], bases)):
                seed = (PILOT_DOMAIN if pilot else MAIN_DOMAIN)+global_index*27+hindex*9+body
                row = cell(source, base, trials, seed,
                           dict(trial=packet['trial'], language=packet['language'], horizon=state['horizon'], body=body))
                assert verify_cell(packet, state, row)
                cells.append(row)
        print(json.dumps(dict(trial=packet['trial'], done=index+1, total=len(selected))), flush=True)
    summary = write_products(out, cells, state_rows)
    return summary
