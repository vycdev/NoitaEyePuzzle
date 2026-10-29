"""Step181 exact integer census. Standard library; one worker, no research inputs."""
import collections
import datetime
import hashlib
import itertools
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def save(name, obj):
    (ROOT / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')


def clock(stage):
    start = json.loads((ROOT / 'START.json').read_text())
    elapsed = time.monotonic() - start['monotonic']
    row = dict(stage=stage, utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               awake_seconds=elapsed, remaining_seconds=start['cap_seconds'] - elapsed)
    with (ROOT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    if elapsed >= start['cap_seconds']:
        raise RuntimeError('hard measured awake cap')
    return row


def canon(seq):
    names = {}
    return tuple(names.setdefault(v, len(names)) for v in seq)


def sources():
    return sorted((a, b, c, d, a, 1-b, e, f)
                  for a, b, c, d, e, f in itertools.product(range(2), repeat=6))


def keys(n):
    """Unique explicit factorized tuples, cycle construction, endpoint swaps."""
    swaps = []
    for i, j in itertools.combinations(range(n), 2):
        t = list(range(n)); t[i], t[j] = t[j], t[i]
        swaps.append(tuple(t))
    for tail in itertools.permutations(range(1, n)):
        order = (0,) + tail
        s = [0]*n
        for x, y in zip(order, order[1:] + order[:1]):
            s[x] = y
        s = tuple(s)
        for read in itertools.permutations(range(n), 2):
            domains = [[(t, tuple(s[x] for x in t)) for t in swaps
                        if all(s[t[r]] != read[a] for r in read)] for a in range(2)]
            for (t0, u0), (t1, u1) in itertools.product(*domains):
                yield (s, read, t0, t1), (read, u0, u1)


def path(e, text):
    read, u0, u1 = e
    us = (u0, u1); n = len(u0); out = []
    for body in (text[:4], text[4:]):
        history = tuple(range(n))
        for a in body:
            out.append(history[read[a]])
            history = tuple(history[x] for x in us[a])
    return tuple(out)


def obs(q):
    opening = next((t for t in range(4) if q[t] != q[t+4]), 4)
    mask = tuple(int(q[t] == q[t+4]) for t in range(opening+1, 4))
    return (opening,) + mask, (opening, sum(mask))


def entropy(counts):
    total = sum(counts)
    return -math.fsum((v/total)*math.log2(v/total) for v in counts if v)


def ratio(num, den):
    f = Fraction(num, den)
    return {'numerator': f.numerator, 'denominator': f.denominator, 'decimal': float(f)}


def make(n, limit=None):
    factorized = list(keys(n))
    assert len({k for k, e in factorized}) == len(factorized)
    if limit is not None:
        factorized = factorized[:limit]
    multiplicity = collections.Counter(e for k, e in factorized)
    es = sorted(multiplicity)
    texts = sources(); ps = sorted({canon(t) for t in texts})
    pids = {p:i for i,p in enumerate(ps)}
    cube = collections.Counter()
    representatives = {}
    for eid, e in enumerate(es):
        for text in texts:
            sites = path(e, text); q = canon(sites); pid = pids[canon(text)]
            cube[eid, pid, q] += multiplicity[e]
            representatives.setdefault((q, pid), (e, text, sites))
    return factorized, es, multiplicity, texts, ps, cube, representatives


def analyze(es, multiplicity, ps, cube):
    total = sum(cube.values())
    action_ids = {a:i for i,a in enumerate(sorted({e[1:] for e in es}))}
    target_maps = {'actions':[action_ids[e[1:]] for e in es], 'encoder':list(range(len(es)))}
    output = {'total_mass_numerator': total, 'mass_denominator': total,
              'plaintext_classes': len(ps), 'effective_action_pairs': len(action_ids),
              'effective_encoders': len(es), 'observations': {}}
    full = collections.Counter()
    for (eid, pid, q), count in cube.items(): full[q] += count
    for name in ('Q', 'M', 'R', 'Z'):
        om = {}; ot = collections.Counter(); joints = {k:collections.Counter() for k in (*target_maps, 'plaintext')}
        for q in full:
            m, r = obs(q); om[q] = {'Q':q, 'M':m, 'R':r, 'Z':(0,)}[name]
        for (eid, pid, q), c in cube.items():
            o = om[q]; ot[o] += c
            for target, mapping in target_maps.items(): joints[target][o, mapping[eid]] += c
            joints['plaintext'][o, pid] += c
        result = {'support': len(ot), 'entropy_bits': entropy(list(ot.values())),
                  'collision_probability':ratio(sum(c*c for c in ot.values()), total*total),
                  'targets':{}, 'cells':[]}
        for target, joint in joints.items():
            prior = collections.Counter(); cells = collections.defaultdict(dict)
            for (o,t),c in joint.items(): prior[t]+=c; cells[o][t]=c
            h = entropy(list(prior.values()))
            hc = math.fsum((ot[o]/total)*entropy(list(row.values())) for o,row in cells.items())
            sh = collections.Counter()
            for o,row in cells.items(): sh[len(row)] += ot[o]
            result['targets'][target] = {
                'prior_support':len(prior), 'prior_entropy_bits':h,
                'conditional_entropy_bits':hc, 'mutual_information_bits':h-hc,
                'posterior_support_min':min(len(x) for x in cells.values()),
                'posterior_support_max':max(len(x) for x in cells.values()),
                'posterior_support_mean':ratio(sum(ot[o]*len(row) for o,row in cells.items()), total),
                'posterior_support_distribution_mass':{str(k):v for k,v in sorted(sh.items())},
                'bayes_success':ratio(sum(max(row.values()) for row in cells.values()), total)}
            if target == 'plaintext':
                result['best_98pct_aligned_ball_success'] = result['targets'][target]['bayes_success']
                for o,row in sorted(cells.items()):
                    result['cells'].append({'observation':o, 'mass_numerator':ot[o],
                        'plaintext_numerators':dict(sorted(row.items())), 'posterior_support':len(row),
                        'best_class_ids':[i for i,v in sorted(row.items()) if v==max(row.values())],
                        'best_posterior':ratio(max(row.values()),ot[o])})
        output['observations'][name] = result
    for target in ('actions','encoder','plaintext'):
        mi = [output['observations'][o]['targets'][target]['mutual_information_bits'] for o in ('Q','M','R','Z')]
        assert all(a >= b-1e-11 for a,b in zip(mi,mi[1:])), (target,mi)
    qh, mh, rh = (output['observations'][o]['entropy_bits'] for o in ('Q','M','R'))
    output['extra_observation_entropy_bits']={'Q_over_M':qh-mh,'M_over_R':mh-rh}
    output['extra_target_information_bits']={t:{
        'Q_over_M':output['observations']['Q']['targets'][t]['mutual_information_bits']-output['observations']['M']['targets'][t]['mutual_information_bits'],
        'M_over_R':output['observations']['M']['targets'][t]['mutual_information_bits']-output['observations']['R']['targets'][t]['mutual_information_bits']}
        for t in ('actions','encoder','plaintext')}
    return output


def export_main():
    clock('main_before')
    result = make(5)
    factorized, es, mult, texts, ps, cube, reps = result
    summary = analyze(es, mult, ps, cube)
    summary['factorized_keys'] = len(factorized)
    summary['sources'] = len(texts)
    summary['source_class_multiplicity'] = dict(collections.Counter(collections.Counter(canon(t) for t in texts).values()))
    summary['effective_encoder_multiplicity_histogram'] = dict(sorted(collections.Counter(mult.values()).items()))
    fm = collections.Counter()
    for e,m in mult.items(): fm[e[1:]] += m
    summary['action_pair_factorized_multiplicity_histogram'] = dict(sorted(collections.Counter(fm.values()).items()))
    summary['joint_cells'] = len(cube)
    save('SUMMARY.json',summary)
    save('generated/MODEL.json',{'effective_encoders':es,'encoder_multiplicities':[mult[e] for e in es],
                                'plaintext_classes':ps, 'sources':texts})
    with (ROOT/'generated/JOINT.jsonl').open('w') as f:
        for (eid,pid,q), c in sorted(cube.items()):
            f.write(json.dumps([eid,pid,q,c],separators=(',',':'))+'\n')
    # One explicit factorized representative per effective encoder.
    repkey = {}
    for k,e in factorized: repkey.setdefault(e,k)
    # Collision: distinct plaintext classes producing exactly one Q.
    byq = collections.defaultdict(list)
    for q,pid in reps: byq[q].append(pid)
    qcol = next(q for q in sorted(byq) if len(byq[q])>1)
    p1,p2 = sorted(byq[qcol])[:2]
    def certificate(q,pid):
        e,text,sites = reps[q,pid]
        assign = dict(zip(sites,q)); unused = iter(sorted(set(range(5))-set(q)))
        deck = tuple(assign[i] if i in assign else next(unused) for i in range(5))
        s,read,t0,t1 = repkey[e]
        return dict(S=s, readers=read, transpositions=(t0,t1), actions=e[1:], D0=deck,
                    plaintext=text, plaintext_class=canon(text), ciphertext=q, site_path=sites)
    witnesses = {'full_collision':{'Q':qcol,'members':[certificate(qcol,p1),certificate(qcol,p2)]}}
    # Same M, differing Q and differing plaintext posterior. Select deterministically.
    cells = summary['observations']['Q']['cells']; candidates=collections.defaultdict(list)
    for row in cells: candidates[obs(tuple(row['observation']))[0]].append(row)
    pair = None
    for m, rows in sorted(candidates.items()):
        for a,b in itertools.combinations(rows,2):
            pa={k:Fraction(v,a['mass_numerator']) for k,v in a['plaintext_numerators'].items()}
            pb={k:Fraction(v,b['mass_numerator']) for k,v in b['plaintext_numerators'].items()}
            if pa != pb:
                pair=(m,a,b);break
        if pair:break
    if pair:
        m,a,b=pair
        witnesses['full_improvement']={'M':m,'cells':[a,b], 'representatives':[
            certificate(tuple(row['observation']), min(row['plaintext_numerators'])) for row in (a,b)]}
    save('WITNESSES.json',witnesses)
    save('MAIN_CHECKPOINT.json',clock('main_checkpoint'))
    print(json.dumps({'keys':len(factorized),'effective_encoders':len(es),'joint_cells':len(cube),
                      'observations':{o:{'support':v['support'],'H':v['entropy_bits'],
                        'I_plaintext':v['targets']['plaintext']['mutual_information_bits'],
                        'I_actions':v['targets']['actions']['mutual_information_bits']} for o,v in summary['observations'].items()},
                      'extra_information':summary['extra_target_information_bits']}))


if __name__ == '__main__':
    if sys.argv[1:] == ['main']: export_main()
