"""Full-law finite study, plus independent reconstruction and N83 certificates."""
import hashlib
import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import permutations, product
from math import prod
from pathlib import Path
import bound as B
import oracle as O


def clean(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [clean(v) for v in x]
    return x


def canonical(x):
    return (json.dumps(clean(x), sort_keys=True, indent=2)+'\n').encode()


def compact(x):
    """Keep enormous exact rationals in ignored bulk, with authenticated pointers."""
    if isinstance(x, F):
        s = str(x)
        if len(s) > 240:
            return dict(exact_rational_sha256=hashlib.sha256(s.encode()).hexdigest(),
                        exact_rational_bytes=len(s), display_approx=float(x))
        return s
    if isinstance(x, dict):
        return {str(k): compact(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [compact(v) for v in x]
    return x


def write(path, x):
    Path(path).write_bytes(canonical(x))


def law_pin(law):
    records = [[repr(k), str(v)] for k, v in sorted(law.items(), key=lambda kv: repr(kv[0])) if v]
    return hashlib.sha256(canonical(records)).hexdigest()


def tv(a, b):
    return sum((abs(a.get(k, F(0))-b.get(k, F(0))) for k in a.keys() | b.keys()), F(0))/2


def conditional_tv(a, b):
    p, q = 1-a.get(None, F(0)), 1-b.get(None, F(0))
    if not p or not q:
        return None
    return tv({k: v/p for k, v in a.items() if k is not None},
              {k: v/q for k, v in b.items() if k is not None})


def endpoint(rows, den, origin, horizons):
    mass = {origin: 1}
    answer = {}
    for h in range(max(horizons)+1):
        if h in horizons:
            answer[h] = {i: F(x, den**h) for i, x in mass.items() if x}
        nxt = defaultdict(int)
        if h < max(horizons):
            for i, v in mass.items():
                for j, w in rows[i].items():
                    nxt[j] += v*w
            mass = dict(nxt)
    return answer


def components(rows):
    todo = set(range(len(rows)))
    sizes = []
    while todo:
        seen, stack = {min(todo)}, [min(todo)]
        while stack:
            for j, p in rows[stack.pop()].items():
                if p and j not in seen:
                    seen.add(j)
                    stack.append(j)
        todo -= seen
        sizes.append(len(seen))
    return sorted(sizes)


def packet(attempts, C, independent):
    result = {(): F(1)}
    for attempt in attempts:
        if independent:
            success, fail = O.repeat(attempt, C)
        else:
            p = sum(attempt.values(), F(0))
            factor = sum(((1-p)**j for j in range(C)), F(0))
            success = {w: v*factor for w, v in attempt.items()}
            fail = (1-p)**C
        nxt = defaultdict(F)
        for prefix, mass in result.items():
            if prefix is None:
                nxt[None] += mass
            else:
                nxt[None] += mass*fail
                for w, v in success.items():
                    nxt[prefix+(w,)] += mass*v
        result = dict(nxt)
    result.setdefault(None, F(0))
    assert sum(result.values(), F(0)) == 1
    return result


def carrier(c, dst, independent=False):
    graph = O.kernel if independent else B.graph
    states, rows, den = graph(c)
    si, ri, di = graph(c, True)
    assert states == si
    origin = states.index(tuple(range(c['N'])))
    mu = endpoint(rows, den, origin, c['h'])
    nu = endpoint(ri, di, origin, c['h'])
    basefun = O.partial if independent else B.base
    allbases = [basefun(c, p) for p in states]
    unique = sorted(set(allbases), key=repr)
    stats = {}
    attempt = {}
    truth = []
    for base in unique:
        bb = []
        for source, row in zip(c['S'], base):
            s = tuple(source)
            primary = O.independent_bound(s, row, c['M']) if independent else B.body_bound(s, row, c['M'])
            primary.pop('states', None)
            at = O.paths if independent else B.attempt
            floor, ideal = at(s, row, c['M']), at(s, row, c['M'], True)
            p, q = sum(floor.values(), F(0)), sum(ideal.values(), F(0))
            assert q == primary['uniform']
            B.certify(p, primary['lower'])
            assert primary['legal'] == len(ideal)
            bb.append(primary)
            attempt[(s, row)] = (floor, ideal)
        stats[base] = bb
        truth.append(dict(base=base, body_bounds=bb))
    free = [x['free'] for x in stats[unique[0]]]
    pl = {}
    for base in unique:
        attempts = [attempt[(tuple(s), row)] for s, row in zip(c['S'], base)]
        for C in c['C']:
            pl[(base, C)] = tuple(packet([a[j] for a in attempts], C, independent) for j in (0, 1))
    comparisons = []
    for h in c['h']:
        placement = []
        for distribution in (mu[h], nu[h]):
            agg = defaultdict(F)
            for i, p in distribution.items():
                agg[allbases[i]] += p
            placement.append(dict(agg))
        for C in c['C']:
            laws, lower = [], []
            for j in (0, 1):
                law = defaultdict(F)
                alpha = F(0)
                for base, p in placement[j].items():
                    for packetword, mass in pl[(base, C)][j].items():
                        law[packetword] += p*mass
                    alpha += p*prod((B.cap_mass(s['lower' if j == 0 else 'uniform'], C)
                                      for s in stats[base]), start=F(1))
                laws.append(dict(law))
                lower.append(alpha)
            exact = [1-law.get(None, F(0)) for law in laws]
            for p, a in zip(exact, lower):
                B.certify(p, a)
            old = B.old_lower(c, h, free)
            assert all(old <= p for p in exact)
            alpha = min(lower)
            bound = B.all_output(c['N'], c['M'], h, C, free)
            actual, cond = tv(*laws), conditional_tv(*laws)
            assert actual <= bound
            upper = B.conditional(bound, alpha)
            if cond is not None:
                assert cond <= upper
            comparisons.append(dict(h=h, C=C, exact_floor_success=exact[0],
                exact_ideal_success=exact[1], certified_floor_alpha=lower[0],
                certified_ideal_alpha=lower[1], certified_common_alpha=alpha,
                old_alpha=old, B=bound, actual_all_output_TV=actual,
                actual_conditional_TV=cond, certified_conditional_upper=upper,
                old_conditional_upper=B.conditional(bound, old),
                floor_packet_law_sha256=law_pin(laws[0]), ideal_packet_law_sha256=law_pin(laws[1])))
    record = dict(name=c['name'], N=c['N'], M=c['M'], feasible_full_P=len(states),
                  components=components(rows), distinct_bases=len(unique),
                  zero_completion_bases=sum(any(not s['legal'] for s in stats[b]) for b in unique),
                  body_truth=truth, comparisons=comparisons)
    write(Path(dst)/(c['name']+'.json'), record)
    return record


def finite_study(specs, dst, independent=False):
    Path(dst).mkdir(parents=True, exist_ok=False)
    rows = [carrier(c, dst, independent) for c in specs]
    cells = [r for c in rows for r in c['comparisons']]
    return dict(schema='finite-cap588/v1', carriers=rows, exact_carriers=len(rows),
                cells=len(cells), total_feasible_full_P=sum(c['feasible_full_P'] for c in rows),
                zero_completion_bases=sum(c['zero_completion_bases'] for c in rows),
                informative_cells=sum(r['certified_conditional_upper'] < 1 for r in cells),
                improved_alpha_cells=sum(r['certified_common_alpha'] > r['old_alpha'] for r in cells),
                min_alpha=min(r['certified_common_alpha'] for r in cells),
                max_alpha=max(r['certified_common_alpha'] for r in cells),
                min_conditional_upper=min(r['certified_conditional_upper'] for r in cells),
                max_conditional_upper=max(r['certified_conditional_upper'] for r in cells))


def panel_study(specs, dst):
    Path(dst).mkdir(parents=True, exist_ok=False)
    result = []
    for c in specs:
        _, U, A = B.setup(c)
        # Necessary candidate images: each occurrence consumes a source histogram.
        candidates = []
        for u in U:
            allowed = set(range(c['N']))
            BB, _, _ = B.setup(c)
            for i, ts in enumerate(BB):
                if any(c['S'][i][t] == u for t in ts):
                    allowed &= set(c['S'][i])
            candidates.append(sorted(allowed))
        placements = []
        for q in product(*candidates):
            if len(set(q)) != len(q) or any(q[U.index(a)] != a for a in A):
                continue
            p = list(range(c['N']))
            # Complete this injection only to call the literal feasibility predicate.
            rest = iter(sorted(set(range(c['N']))-set(q)))
            mapping = dict(zip(U, q))
            p = [mapping[a] if a in mapping else next(rest) for a in range(c['N'])]
            base = B.base(c, p)
            if base is not None:
                placements.append((q, base, [B.body_bound(tuple(s), row, c['M'])
                                           for s, row in zip(c['S'], base)]))
        identity = next(x for x in placements if x[0] == tuple(U))
        # For the declared sparse near-saturated case only, |U|=1 and all
        # possible feasible alternate images are enumerated. Each exchange rate
        # is <=2*w_u*wmax, uniformly over hidden inverse assignments/history.
        subset_supported = len(U) == 1
        w = [F(x, c['M']) for x in B.bins(c['N'], c['M'])]
        k = len(placements)-1
        escape_floor = min(F(1), 2*w[U[0]]*max(w)*k) if subset_supported else F(1)
        escape_ideal = F(2*k, c['N']**2) if subset_supported else F(1)
        records = []
        for h in c['h']:
            for C in c['C']:
                floors = [prod((B.cap_mass(s['lower'], C) for s in z[2]), start=F(1)) for z in placements]
                ideals = [prod((B.cap_mass(s['uniform'], C) for s in z[2]), start=F(1)) for z in placements]
                f, i = min(floors), min(ideals)
                subset_f = subset_i = F(0)
                if subset_supported:
                    subset_f = (1-escape_floor)**h*prod(
                        (B.cap_mass(s['lower'], C) for s in identity[2]), start=F(1))
                    subset_i = (1-escape_ideal)**h*prod(
                        (B.cap_mass(s['uniform'], C) for s in identity[2]), start=F(1))
                    f, i = max(f, subset_f), max(i, subset_i)
                a = min(f, i)
                free = [s['free'] for s in identity[2]]
                bound = B.all_output(c['N'], c['M'], h, C, free)
                old = B.old_lower(c, h, free)
                records.append(dict(h=h, C=C, certified_floor_alpha=f, certified_ideal_alpha=i,
                    certified_common_alpha=a, all_placement_floor_min=min(floors),
                    identity_subset_floor_alpha=subset_f, old_alpha=old, B=bound,
                    certified_conditional_upper=B.conditional(bound, a)))
        record = dict(name=c['name'], feasible_injections=len(placements), U=U,
                      zero_completion_placements=sum(any(s['legal'] == 0 for s in z[2]) for z in placements),
                      identity_subset_escape_floor=escape_floor, identity_subset_escape_ideal=escape_ideal,
                      placements=[dict(q=q, base=base, body_bounds=st) for q, base, st in placements],
                      comparisons=records)
        result.append(record)
        write(Path(dst)/(c['name']+'.json'), record)
    return dict(schema='synthetic-N83-cap588/v1', panels=result, exact_full_law=False,
                scaling='N83 full permutation/output-law enumeration not attempted; all feasible protected injections and body DPs certified')


def report(census, panel):
    rows = ['# Exact finite and synthetic N83 numerical report', '',
            '| Carrier | Full P | Bases | Zero bases | Informative / cells |',
            '|---|---:|---:|---:|---:|']
    for c in census['carriers']:
        rows.append(f"| {c['name']} | {c['feasible_full_P']} | {c['distinct_bases']} | {c['zero_completion_bases']} | "
                    f"{sum(x['certified_conditional_upper'] < 1 for x in c['comparisons'])}/{len(c['comparisons'])} |")
    rows += ['', 'N83 numbers certify success bounds, not exact packet laws.', '',
             '| Panel | Feasible q / zero | h | C | alpha (decimal) | B/alpha capped |',
             '|---|---:|---:|---:|---:|---:|']
    for c in panel['panels']:
        for r in c['comparisons']:
            rows.append(f"| {c['name']} | {c['feasible_injections']}/{c['zero_completion_placements']} | {r['h']} | {r['C']} | "
                        f"{float(r['certified_common_alpha']):.12g} | {float(r['certified_conditional_upper']):.12g} |")
    return '\n'.join(rows)+'\n'
