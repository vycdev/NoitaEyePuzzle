"""Independent exact synthetic panel; standard library, one sequential worker."""
import os
for _name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[_name] = '1'
import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction as F
from itertools import permutations, product
import hashlib
import json
from math import comb
from pathlib import Path
import time
from writer635 import write_result

ROOT = Path(__file__).resolve().parent
GEN = ROOT / 'generated'
START = datetime(2026, 10, 30, 9, 51, 16, tzinfo=timezone.utc).timestamp()
LIMIT = START + 10800
RESERVE = 1200
PIS = ((1, 1), (1, 2))


def save(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n')


def stage(stage_name, **extra):
    now = time.time()
    row = dict(stage=stage_name, utc=datetime.now(timezone.utc).isoformat(),
               charged_awake_seconds=now-START, remaining_seconds=LIMIT-now)
    row.update(extra)
    with (ROOT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row, sort_keys=True)+'\n')
    print(json.dumps(row), flush=True)
    if now >= LIMIT:
        raise TimeoutError('three-hour hard deadline')


def pair_builder(sites, j):
    """Choose first remaining site; leave it free or pair with a later site."""
    sites = tuple(sites)
    if j == 0:
        yield ()
    elif len(sites) >= 2*j:
        a, rest = sites[0], sites[1:]
        yield from pair_builder(rest, j)
        for index, b in enumerate(rest):
            for tail in pair_builder(rest[:index]+rest[index+1:], j-1):
                yield ((a, b),)+tail


def filtered_involutions(m, j):
    """Independent complete permutation filter; no pair-builder use."""
    out = []
    for p in permutations(range(m)):
        if sum(p[i] != i for i in range(m)) != 2*j:
            continue
        if all(p[p[i]] == i for i in range(m)):
            out.append(tuple((i, p[i]) for i in range(m) if i < p[i]))
    return sorted(out)


def transposition(n, edges):
    p = list(range(n))
    for a, b in edges:
        p[a], p[b] = b, a
    return tuple(p)


def check_equal(actual, expected, context):
    if actual != expected:
        raise AssertionError(dict(context=context, actual=actual, expected=expected))


def matching_panel():
    rows = []
    for m in (3, 4, 5):
        for j in range(m//2+1):
            aa = sorted(pair_builder(range(m), j))
            bb = filtered_involutions(m, j)
            check_equal(aa, bb, ['matching_enumerators', m, j])
            hist_a, hist_b = Counter(), Counter()
            for x in aa:
                for y in aa:
                    tx, ty = transposition(m, x), transposition(m, y)
                    hist_a[sum(tx[i] != ty[i] for i in range(m))] += 1
            for x in bb:
                for y in bb:
                    p, q = dict(x), dict(y)
                    p.update({b:a for a,b in x})
                    q.update({b:a for a,b in y})
                    # Enumerate V through inverse image lookup, not T_a!=T_b.
                    inverse = {p.get(i, i):i for i in range(m)}
                    s = sum(inverse[q.get(i, i)] != i for i in range(m))
                    hist_b[s] += 1
            check_equal(hist_a, hist_b, ['matching_histograms', m, j])
            mean = F(sum(s*c for s,c in hist_a.items()), len(aa)**2)
            expected = 4*j-F(4*j*j, m-1)
            check_equal(mean, expected, ['matching_expectation', m, j])
            rows.append(dict(m=m, j=j, matchings=len(aa), ordered_pairs=len(aa)**2,
                             support_histogram=dict(sorted(hist_a.items())),
                             mean=str(mean), formula=str(expected)))
    return rows


def keys(n):
    x = tuple(range(0, n-1, 2))
    y = tuple(i for i in range(n) if i not in x)
    actions = [a+b for a in pair_builder(x, 1) for b in pair_builder(y, 1)]
    for index, (a, b) in enumerate(product(actions, repeat=2)):
        yield dict(id=f'N{n}-K{index:04d}', n=n, edges=[a, b])


def tick_deck(state, letter, t, d, fault=None):
    deck, queue, last = state
    n, r = len(deck), len(deck)//2
    shift = sum(q+1 for q in queue if q >= 0)
    reader = 2*((letter+shift) % r)
    output = deck[reader]
    old = letter if d == 0 else queue[0]
    if old < 0:
        updated = tuple(deck[(i+1) % n] for i in range(n))
    else:
        updated = tuple(deck[(t[old][i]+1) % n] for i in range(n))
    return output, (updated, queue[1:]+(letter,) if d else (), output)


def tick_locations(state, letter, edges, d, fault=None):
    """Move labeled cards using inverse locations; independently build maps."""
    locations, queue, last = state
    n = len(locations)
    displacement = 0
    if fault != 'omit_queue':
        for queued in queue:
            if queued != -1:
                displacement += queued+1
    wanted = 2*((letter+displacement) % (n//2))
    output = locations.index(wanted)
    fifo = list(queue)
    if d:
        committed = fifo.pop(0)
        fifo.append(letter)
    else:
        committed = letter
    updated = []
    for site in locations:
        p = (site-1) % n
        if fault == 'opposite_composition':
            p = site
        if committed >= 0:
            for left, right in edges[committed]:
                if p == left:
                    p = right
                    break
                if p == right:
                    p = left
                    break
        if fault == 'opposite_composition':
            p = (p-1) % n
        updated.append(p)
    return output, (tuple(updated), tuple(fifo), output)


def enumerate_paths(key, fork, d, fault=None, keep_boundaries=False):
    n = key['n']
    t = tuple(transposition(n, e) for e in key['edges'])
    lagmax = d+3
    bins_a = [[0]*(d+ell+1) for ell in range(1, lagmax+1)]
    bins_b = [[0]*(d+ell+1) for ell in range(1, lagmax+1)]
    first_engine_error = None
    boundary = []
    visits = 0
    doubles = 0
    state_errors = 0

    def common(sa, sb, la, lb, prefix, ones, pre):
        nonlocal visits, doubles, first_engine_error, state_errors
        ell = len(prefix)+1
        for letter in (0, 1):
            out_a, na = tick_deck(sa, letter, t, d)
            out_b, nb = tick_deck(sb, letter, t, d)
            inv_a, ia = tick_locations(la, letter, key['edges'], d, fault)
            inv_b, ib = tick_locations(lb, letter, key['edges'], d, fault)
            suffix = prefix+(letter,)
            k = ones+letter
            visits += 1
            bins_a[ell-1][k] += out_a == out_b
            bins_b[ell-1][k] += inv_a == inv_b
            if (out_a, out_b) != (inv_a, inv_b) and first_engine_error is None:
                first_engine_error = dict(key=key, fork=fork, d=d, prehistory=pre,
                    suffix=suffix, direct_outputs=[out_a, out_b],
                    inverse_outputs=[inv_a, inv_b], lag=ell)
            doubles += (sa[2] == out_a)+(sb[2] == out_b)
            decks_equal = sa[0] == sb[0]
            queues_equal = sa[1] == sb[1]
            expected_decks = ell <= d or key['edges'][0] == key['edges'][1]
            expected_queue = ell > d
            state_errors += (decks_equal != expected_decks or queues_equal != expected_queue)
            if keep_boundaries and pre == (0,)*d and suffix == (0,)*ell and ell in (d, d+1):
                boundary.append(dict(key=key, fork=fork, d=d, prehistory=pre,
                    suffix=suffix, lag=ell, deck_a=sa[0], deck_b=sb[0],
                    queue_a=sa[1], queue_b=sb[1], output_a=out_a, output_b=out_b))
            if ell < lagmax:
                common(na, nb, ia, ib, suffix, k, pre)

    for pre in product((0, 1), repeat=d):
        reset = (tuple(range(n)), (-1,)*d, -1)
        sa = la = reset
        for letter in pre:
            _, sa = tick_deck(sa, letter, t, d)
            _, la = tick_locations(la, letter, key['edges'], d, fault)
        _, a = tick_deck(sa, fork[0], t, d)
        _, b = tick_deck(sa, fork[1], t, d)
        _, ia = tick_locations(la, fork[0], key['edges'], d, fault)
        _, ib = tick_locations(la, fork[1], key['edges'], d, fault)
        common(a, b, ia, ib, (), sum(pre), pre)
    return dict(direct=bins_a, inverse=bins_b, visits=visits, doubles=doubles,
                state_errors=state_errors, first_engine_error=first_engine_error,
                boundaries=boundary)


def formula(key, fork, d, pi, lag, mutation=None):
    if lag <= d:
        return F(0)
    n = key['n']
    r = n//2
    ts = [transposition(n, e) for e in key['edges']]
    v = [int(ts[fork[0]][i] == ts[fork[1]][i]) for i in range(n)]
    exponent = lag-d-1+(mutation == 'flush_shift')
    u0, u1 = pi
    den = u0+u1
    for _ in range(exponent):
        v = [u0*v[(ts[0][i]+1) % n]+u1*v[(ts[1][i]+1) % n] for i in range(n)]
    numerator = sum(comb(d+1, k)*u0**(d+1-k)*u1**k*v[2*((d+k) % r)]
                    for k in range(d+2))
    return F(numerator, den**(d+1+exponent))


def weighted(counts, length, pi):
    a, b = pi
    return F(sum(count*a**(length-k)*b**k for k,count in enumerate(counts)),
             (a+b)**length)


def compare_path_record(record, key, fork, d, mutation=None):
    errors = []
    if record['first_engine_error']:
        errors.append(dict(kind='physical_engine', witness=record['first_engine_error']))
    for ell, (aa, bb) in enumerate(zip(record['direct'], record['inverse']), 1):
        if aa != bb:
            errors.append(dict(kind='integer_counts', key=key, fork=fork, d=d,
                               lag=ell, direct=aa, inverse=bb))
        for pi in PIS:
            actual = weighted(aa, d+ell, pi)
            expected = formula(key, fork, d, pi, ell, mutation)
            if actual != expected:
                errors.append(dict(kind='formula', key=key, fork=fork, d=d, lag=ell,
                    pi=pi, direct=str(actual), formula=str(expected)))
    if record['doubles'] or record['state_errors']:
        errors.append(dict(kind='physical_control', key=key, fork=fork, d=d,
                          doubles=record['doubles'], state_errors=record['state_errors']))
    return errors


def controls():
    stage('controls_start')
    GEN.mkdir(exist_ok=True)
    matching = matching_panel()
    save(ROOT / 'MATCHINGS.json', matching)
    mutations = []
    small = list(keys(7))
    for fault in ('opposite_composition', 'omit_queue', 'flush_shift'):
        found = None
        for key in small:
            d = 2 if fault == 'omit_queue' else 0
            record = enumerate_paths(key, (0, 1), d,
                                     fault if fault != 'flush_shift' else None)
            errors = compare_path_record(record, key, (0, 1), d,
                                         fault if fault == 'flush_shift' else None)
            if errors:
                found = dict(mutation=fault, rejected=True, witness=errors[0])
                break
        assert found, fault
        mutations.append(found)
    # Actually overweight both matchings containing edge(0,1), then submit
    # its exact weighted histogram to the same equality comparator.
    mm = list(pair_builder(range(3), 1))
    bad_hist, good_hist = Counter(), Counter()
    for a,b in product(mm, repeat=2):
        ta,tb = transposition(3,a),transposition(3,b)
        s = sum(ta[i] != tb[i] for i in range(3))
        good_hist[s] += 1
        bad_hist[s] += (2 if (0,1) in a else 1)*(2 if (0,1) in b else 1)
    good = {k:F(v,sum(good_hist.values())) for k,v in good_hist.items()}
    bad = {k:F(v,sum(bad_hist.values())) for k,v in bad_hist.items()}
    try:
        check_equal(bad, good, 'wrong_matching_weighting')
    except AssertionError:
        mutations.append(dict(mutation='wrong_matching_weighting', rejected=True,
            m=3,j=1,expected={str(k):str(v) for k,v in good.items()},
            faulty={str(k):str(v) for k,v in bad.items()}))
    else:
        raise AssertionError('wrong matching weights not rejected')

    boundary = []
    control_rows = []
    # N9-K0010 has fixed X site0 and moves X sites2,4,6; this gives
    # a nontrivial independently known nonuniform first-flush control.
    for key in (small[0], small[1], list(keys(9))[10]):
        ts = [transposition(key['n'],e) for e in key['edges']]
        fix = [i for i in range(key['n']) if ts[0][i] == ts[1][i]]
        for d in (0,2,3):
            record = enumerate_paths(key,(0,1),d,keep_boundaries=True)
            assert not compare_path_record(record,key,(0,1),d)
            boundary += record['boundaries']
            for pi in PIS:
                # Independently known first post-flush probability by literal
                # reader windows, without transport/formula machinery.
                numerator = 0
                den = sum(pi)**(d+1)
                for window in product((0,1),repeat=d+1):
                    site = 2*((window[-1]+sum(c+1 for c in window[:-1])) % (key['n']//2))
                    weight = 1
                    for c in window:
                        weight *= pi[c]
                    numerator += weight*(site in fix)
                expected = F(numerator, den)
                actual = weighted(record['direct'][d],2*d+1,pi)
                check_equal(actual,expected,['known_fixed_set_first_flush',key['id'],d,pi])
                if d:
                    check_equal(sum(record['direct'][d-1]),0,['last_suppressed',d])
                control_rows.append(dict(key=key['id'],d=d,pi=pi,fixed_set=fix,
                                         first_postflush=str(expected)))
    bank = 0
    for n in (7,9):
        x = set(range(0,n-1,2))
        for key in keys(n):
            for edges in key['edges']:
                t = transposition(n,edges)
                assert all((t[i] in x) == (i in x) for i in range(n))
                assert not x.intersection((t[i]+1)%n for i in x)
                assert not x.intersection((i+1)%n for i in x)
                bank += 1

    fixtures = []
    base = dict(controls_pass=True,covered_cells=1,expected_cells=1,discrepancies=0,
                independent_replay=True,budget_stop=False)
    for name,change,expected in (
        ('agreement',{},'AGREES_FINITE'),
        ('discrepancy',{'discrepancies':1},'COUNTEREXAMPLE'),
        ('incomplete',{'covered_cells':0},'INCOMPLETE'),
        ('control_failure',{'controls_pass':False},'FAILED_CONTROL'),
        ('budget_stop',{'budget_stop':True},'INCOMPLETE')):
        folder = GEN/'writer_fixtures'/name
        result = write_result(folder,dict(base,**change))
        check_equal(result['verdict'],expected,['writer',name])
        check_equal(json.loads((folder/'SUMMARY.json').read_text()),result,['serialized_writer',name])
        assert expected in (folder/'SUMMARY.md').read_text()
        fixtures.append(dict(name=name,verdict=result['verdict']))
    save(ROOT/'CONTROLS.json',dict(pass_all=True,matching_cells=len(matching),
        ordered_matching_pairs=sum(x['ordered_pairs'] for x in matching),
        mutations=mutations,fixed_set_controls=control_rows,bank_actions=bank,
        writer_fixtures=fixtures,harness_repairs=3))
    save(ROOT/'BOUNDARIES.json',boundary)
    stage('controls_complete',bank_actions=bank,mutations_rejected=len(mutations))


def panel(name, selected):
    stage(name+'_start')
    start = time.monotonic()
    totals = Counter()
    discrepancies = []
    hist = {}
    witnesses = []
    path = GEN/(name+'_paths.jsonl')
    keypath = GEN/(name+'_keys.jsonl')
    with path.open('w') as output, keypath.open('w') as kout:
        for count,key in enumerate(selected,1):
            kout.write(json.dumps(key,separators=(',',':'))+'\n')
            totals['keys'] += 1
            for fork in ((0,1),(1,0)):
                for d in (0,2,3):
                    record = enumerate_paths(key,fork,d)
                    errors = compare_path_record(record,key,fork,d)
                    discrepancies += errors
                    output.write(json.dumps(dict(key_id=key['id'],fork=fork,d=d,
                        direct=record['direct'],inverse=record['inverse'],
                        visits=record['visits'],doubles=record['doubles'],
                        state_errors=record['state_errors'],
                        first_engine_error=record['first_engine_error']),separators=(',',':'))+'\n')
                    totals['records'] += 1
                    totals['suffix_prefix_visits'] += record['visits']
                    totals['maximal_suffix_paths'] += 2**(2*d+3)
                    totals['prehistory_fork_roots'] += 2**d
                    totals['rational_cells'] += 2*(d+3)
                    totals['integer_lag_rows'] += d+3
                    totals['doubles'] += record['doubles']
                    totals['state_errors'] += record['state_errors']
                    for ell,aa in enumerate(record['direct'],1):
                        for pi in PIS:
                            label = f"N{key['n']}/d{d}/pi{pi[0]}-{pi[1]}/lag{ell}"
                            if label not in hist:
                                hist[label] = F(0)
                            hist[label] += weighted(aa,d+ell,pi)
            if count % 200 == 0:
                stage(name+'_checkpoint',keys=count,visits=totals['suffix_prefix_visits'])
                if time.time() >= LIMIT-RESERVE:
                    totals['budget_stop'] = 1
                    break
    counts = {7:sum(1 for _ in keys(7)),9:sum(1 for _ in keys(9))}
    # Per-N denominator is serialized rather than assumed by the consumer.
    actual_n = Counter(json.loads(line)['n'] for line in keypath.open())
    summaries = {k:str(v/(2*actual_n[int(k.split('/')[0][1:])])) for k,v in hist.items()}
    result = dict(name=name,totals=dict(totals),expected_full_keys=sum(counts.values()),
                  elapsed_seconds=time.monotonic()-start,discrepancies=len(discrepancies),
                  mean_occupancy=summaries,keys_by_n=dict(actual_n))
    save(ROOT/(name.upper()+'.json'),result)
    save(GEN/(name+'_discrepancies.json'),discrepancies)
    stage(name+'_complete',**{k:v for k,v in result.items() if k not in ('name','mean_occupancy','totals')},
          totals=dict(totals))
    return result


def pilot():
    stage('pilot_precheck')
    assert json.loads((ROOT/'CONTROLS.json').read_text())['pass_all']
    small = list(keys(7))
    selected = [small[i] for i in (0,1,17,18,161,323)]
    result = panel('pilot',selected)
    # Scientific disagreements are retained and independently replayed by the
    # consumer; they are not a pilot stop or a reason to change the domain.
    # Execute a scientific exponent mutation against this retained pilot.
    caught = None
    for key in selected:
        record = enumerate_paths(key,(0,1),0)
        errors = compare_path_record(record,key,(0,1),0,'flush_shift')
        if errors:
            caught = errors[0]
            break
    assert caught
    save(ROOT/'PILOT_SENSITIVITY.json',dict(rejected=True,witness=caught))
    # Consumer reconstruction and actual writer must finish before forecast.


def forecast():
    stage('forecast_start')
    pilot_result = json.loads((ROOT/'PILOT.json').read_text())
    consumer = json.loads((GEN/'pilot_rebuild'/'CONSUMER.json').read_text())
    assert consumer['pass_all']
    # Include measured serialization/reconstruction, and overcount by running
    # the whole panel twice even though a stratified physical replay suffices.
    scaled = (pilot_result['elapsed_seconds']+consumer['elapsed_seconds'])*3924/6
    remaining = LIMIT-time.time()
    result = dict(full_work_forecast_seconds=scaled,doubled_work_seconds=2*scaled,
        delivery_reserve_seconds=RESERVE,remaining_seconds=remaining,
        feasible=2*scaled+RESERVE < remaining,pilot_keys=6,full_keys=3924)
    save(ROOT/'FORECAST.json',result)
    stage('forecast_complete',**result)


def manifest():
    rows=[]
    for path in sorted(GEN.rglob('*')):
        if path.is_file():
            rows.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,
                             sha256=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()))
    save(ROOT/'GENERATED_MANIFEST.json',rows)


def finalize():
    stage('finalize_start')
    full=json.loads((ROOT/'FULL.json').read_text())
    audit=json.loads((GEN/'full_rebuild'/'CONSUMER.json').read_text())
    controls_ok=json.loads((ROOT/'CONTROLS.json').read_text())['pass_all'] and audit['pass_all']
    evidence=dict(controls_pass=controls_ok,expected_cells=219744,
        covered_cells=full['totals']['rational_cells'],discrepancies=full['discrepancies'],
        independent_replay=audit['pass_all'],budget_stop=bool(full['totals'].get('budget_stop')),
        keys=full['totals']['keys'],suffix_prefix_visits=full['totals']['suffix_prefix_visits'],
        maximal_suffix_paths=full['totals']['maximal_suffix_paths'],
        missing_cells=219744-full['totals']['rational_cells'],readable_text_sought=False)
    write_result(ROOT,evidence)
    stage('research_complete',verdict=json.loads((ROOT/'SUMMARY.json').read_text())['verdict'])
    manifest()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('controls','pilot','forecast','full','finalize','manifest'))
    mode=parser.parse_args().mode
    if mode=='controls': controls()
    elif mode=='pilot': pilot()
    elif mode=='forecast': forecast()
    elif mode=='full':
        assert json.loads((ROOT/'FORECAST.json').read_text())['feasible']
        panel('full',list(keys(7))+list(keys(9)))
    elif mode=='finalize': finalize()
    elif mode=='manifest': manifest()
