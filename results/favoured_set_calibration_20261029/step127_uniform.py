"""Independent step98 finite-m implementation. No historical research imports."""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_v] = '1'
import argparse
import collections
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import random
import re
import time

ROOT = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
OUT = Path('results/favoured_set_calibration_20261029')
GEN = OUT / 'generated'
PROTO = json.loads((ROOT / 'results/finite_m_redteam_20261029/PROTOCOL.json').read_text())
START = dt.datetime.fromisoformat(PROTO['start_utc'])
BOOT = time.monotonic()
INITIAL = (dt.datetime.now(dt.timezone.utc) - START).total_seconds()
N = 83
LENGTHS = PROTO['framing']['lengths']
PREFIX = PROTO['framing']['pair_prefixes']
OPEN = PROTO['opening_mask']
NAMES = PROTO['framing']['names']
EYE = {'b': 110.9041095890411, 'S2': 66, 'drop': 48,
       'T_b': 7116.508650519031, 'flatness': 155.4469328140214}


def dump(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False,
                                     allow_nan=False) + '\n')


def pin(path):
    p = Path(path)
    return {'path': str(p), 'bytes': p.stat().st_size,
            'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    charge = max((now - START).total_seconds(), INITIAL + time.monotonic() - BOOT)
    row = {'stage': stage, 'utc': now.isoformat(), 'charged_seconds': charge}
    with (OUT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    if charge >= 10800:
        raise RuntimeError('Three-hour cap reached')
    return charge


def rng(stage, trial, stream):
    tag = json.dumps([127000000, stage, trial, stream], separators=(',', ':'))
    return random.Random(int.from_bytes(hashlib.sha256(tag.encode()).digest(), 'big'))


def lcp(a, b):
    for k, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return k
    return min(len(a), len(b))


def geometry(bodies):
    assert list(map(len, bodies)) == LENGTHS
    assert [lcp(bodies[i], bodies[j]) for i in range(9)
            for j in range(i + 1, 9)] == PREFIX
    assert all(0 <= x < N for a in bodies for x in a)


def pearson(items, bins):
    c = collections.Counter(items)
    size = sum(c.values())
    return (bins * sum(x*x for x in c.values()) - size*size) / size


def scalar_scores(bodies):
    trimmed = [a[o:] for a, o in zip(bodies, OPEN)]
    pairs = [(x, y) for a in trimmed for x, y in zip(a, a[1:])]
    assert all(x != y for x, y in pairs)
    return {'b': pearson((x for a in trimmed for x in a), N),
            'flatness': pearson((x for a in bodies for x in a), N),
            'T_b': pearson(pairs, N*(N-1))}


def returns(bodies):
    total = opportunities = dropped = drop_n = 0
    rows = []
    for i in range(len(bodies)):
        for j in range(i + 1, len(bodies)):
            a, b = bodies[i], bodies[j]
            d = lcp(a, b)
            if d == 0 or d == min(len(a), len(b)):
                continue
            stop = min(d + 33, len(a), len(b))
            hits = sum(a[t] == b[t] for t in range(d + 1, stop))
            count = stop - d - 1
            total += hits
            opportunities += count
            if (i, j) != (0, 1):
                dropped += hits
                drop_n += count
            rows.append([i, j, d, hits, count])
    return {'S2': total, 'opportunities': opportunities, 'drop': dropped,
            'drop_opportunities': drop_n, 'rows': rows}


def saved_rows():
    """Named synthetic paths only; authenticate committed historical manifests."""
    groups = collections.defaultdict(list)
    comparisons = []
    provenance = []
    available = 0
    for step, folder, laws in [(92, 'finite_m_card_s2_20261029', {'m8', 'm16'}),
                               (94, 'finite_m_refine_20261029', {'m12', 'm16', 'm20'})]:
        base = ROOT / 'results' / folder
        manifest = json.loads((base / 'GENERATED_MANIFEST.json').read_text())['files']
        files = {Path(x['path']).name: x for x in manifest}
        packets, scores = base/'generated/main_packets.jsonl', base/'generated/main_scores.jsonl'
        if not (packets.exists() and scores.exists()):
            provenance.append({'step': step, 'packets_readable': False})
            continue
        for p in [packets, scores]:
            meta = pin(p)
            assert meta['sha256'] == files[p.name]['sha256']
            assert meta['bytes'] == files[p.name]['bytes']
            provenance.append(meta)
        scores_by_id = {}
        for line in scores.open():
            s = json.loads(line)
            scores_by_id[(s['law'], s['trial'], s['key_hash'])] = s
        for line in packets.open():
            p = json.loads(line)
            if p['law'] not in laws:
                continue
            old = scores_by_id[(p['law'], p['trial'], p['key_hash'])]
            available += 1
            fresh = scalar_scores(p['S'])
            ret = returns(p['S'])
            geometry(p['S'])
            ok = (fresh['b'] == old['b'] and ret['S2'] == p['values']['S2']
                  and ret['drop'] == p['values']['drop_E1W1'])
            comparisons.append({'step': step, 'law': p['law'], 'trial': p['trial'],
                                'exact_b_S2_drop': ok,
                                'T_b_delta': fresh['T_b'] - old['T_b'],
                                'flatness_delta': fresh['flatness'] - old['flatness']})
            if not ok:
                comparisons[-1]['old'] = {'b': old['b'], 'S2': p['values']['S2']}
                comparisons[-1]['fresh'] = {**fresh, **ret}
            groups[p['law']].append({'b': old['b'], 'S2': p['values']['S2'],
                                      'trial': p['trial'], 'step': step})
    return groups, comparisons, provenance, available


def scorer_check():
    clock('stage1_before')
    raw = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    bodies = [raw[name]['values'][1:] for name in NAMES]
    geometry(bodies)
    # Sole scalar measurement here: b. No T_b/flatness or additional Eye statistic.
    b = pearson((x for a, o in zip(bodies, OPEN) for x in a[o:]), N)
    ret = returns(bodies)
    eye_ok = (abs(b-EYE['b']) < 1e-9 and ret['S2'] == 66 and
              ret['opportunities'] == 1152 and ret['drop'] == 48 and
              ret['drop_opportunities'] == 1120)
    del raw, bodies
    groups, comparisons, provenance, available = saved_rows()
    ok = eye_ok and all(x['exact_b_S2_drop'] for x in comparisons)
    assert available == 0 or available >= 64
    dump('SAVED_BASELINES.json', groups)
    dump('SCORER_CHECK.json', {'pass': ok, 'Eye': {'b': b, **ret},
         'Eye_scope': 'Deterministic recount only; three preparatory raw schema/range reads plus this recount; no later raw/cached Eye access. Protocol listed first schema read; two further schema/range inspections occurred after freeze. No new Eye statistics.',
         'saved_packets': available, 'exact_matches': sum(x['exact_b_S2_drop'] for x in comparisons),
         'max_T_b_abs_delta': max([abs(x['T_b_delta']) for x in comparisons], default=0),
         'max_flatness_abs_delta': max([abs(x['flatness_delta']) for x in comparisons], default=0),
         'provenance': provenance, 'rows': comparisons})
    clock('stage1_after')
    if not ok:
        raise RuntimeError('Scorer gate FAIL: stop for definition diagnosis')


def balanced(base, n):
    count = {'en': 0, 'fi': 0}
    out = []
    trial = base
    while len(out) < n:
        lang = 'en' if trial % 9 < 3 else 'fi'
        if count[lang] < n//2:
            out.append(trial)
            count[lang] += 1
        trial += 1
    return out


def load_books():
    books = []
    for desc in PROTO['source_choices']['books']:
        path = Path(PROTO['source_choices']['root'].removesuffix(' (read-only)'))/desc['path']
        meta = pin(path)
        assert meta['sha256'] == desc['sha256'] and meta['bytes'] == desc['bytes']
        text = path.read_text(encoding='utf8').replace('\r\n', '\n')
        start = re.search(r'^.*\*\*\*\s*START OF.*$', text, re.M | re.I)
        ends = list(re.finditer(r'^.*\*\*\*\s*END OF.*$', text, re.M | re.I))
        if start:
            text = text[start.end():ends[-1].start() if ends else len(text)]
        elif ends:
            text = text[:ends[-1].start()]
        alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if desc['language']=='fi' else '') + ' '
        text = re.sub('[^'+alpha+']', ' ', text.upper())
        text = ' '.join(text.split())
        codes = [alpha.index(ch) for ch in text]
        books.append({'desc': desc, 'pin': meta, 'alphabet': alpha, 'codes': codes})
    dump('BOOKS.json', [{'book': b['desc']['book'], 'pin': b['pin'],
                        'normalized_length': len(b['codes']),
                        'normalized_sha256': hashlib.sha256(bytes(b['codes'])).hexdigest()}
                       for b in books])
    return books


def partition(t):
    matrix = [[99 if i == j else 0 for j in range(9)] for i in range(9)]
    k = 0
    for i in range(9):
        for j in range(i + 1, 9):
            matrix[i][j] = matrix[j][i] = PREFIX[k]
            k += 1
    groups = []
    for i in range(9):
        for g in groups:
            if matrix[i][g[0]] > t:
                g.append(i)
                break
        else:
            groups.append([i])
    return groups


def source(stage, trial, books):
    book = books[trial % 9]
    a = len(book['alphabet'])
    text = book['codes']
    r = rng(stage, trial, 'source-background')
    base_offset = r.randrange(len(text)-max(LENGTHS)+1)
    common = text[base_offset:base_offset+max(LENGTHS)]
    pt = []
    for length in LENGTHS:
        row = common[:length]
        for j in range(length):
            if r.random() < .12:
                v = r.randrange(a-1)
                row[j] = v + (v >= row[j])
        pt.append(row)
    for t in range(25):
        parents = [list(range(9))] if t == 0 else partition(t-1)
        children = partition(t)
        for parent in parents:
            kids = [g for g in children if g[0] in parent]
            if len(kids) > 1:
                used = set()
                for k, g in enumerate(kids):
                    value = common[t] if k == 0 else r.choice([v for v in range(a) if v not in used])
                    used.add(value)
                    for i in g:
                        pt[i][t] = value
            elif len(parent) > 1:
                for i in parent:
                    pt[i][t] = common[t]
    r = rng(stage, trial, 'source-copies')
    orig = r.randrange(24, 41)
    offset = r.randrange(len(text)-orig)
    length = min(orig, 30)
    tokens = text[offset:offset+length]
    events = []
    for i in range(9):
        if r.random() < .6:
            at = OPEN[i] + 1 + r.randrange(LENGTHS[i]-OPEN[i]-orig)
            if i not in (1, 2):
                events.append([i, at])
    rr = rng(stage, trial, 'source-forced-copies')
    for i, lag in [(1, 30), (2, 35)]:
        at = rr.randrange(OPEN[i]+1, LENGTHS[i]-length-lag+1)
        events += [[i, at], [i, at+lag]]
    for i, at in events:
        pt[i][at:at+length] = tokens
    geometry(pt)
    return pt, {'book': book['desc']['book'], 'language': book['desc']['language'],
                'alphabet_size': a, 'events': events, 'motif_length': length,
                'original_motif_length': orig, 'base_offset': base_offset}


def key(stage, trial, law, a):
    r = rng(stage, trial, 'key-'+law)
    deck = r.sample(range(N), N)
    if law == 'full':
        reads = r.sample(range(1, N), a)
        updates = []
        for site in reads:
            rest = r.sample([x for x in range(N) if x != site], N-1)
            updates.append([site]+rest)
        return {'D': deck, 'R': reads, 'U': updates, 'law': law}
    cycle = r.sample(range(N), N)
    shuffle = [0]*N
    for i, x in enumerate(cycle):
        shuffle[x] = cycle[(i+1) % N]
    # Uniform weak composition of83-2a into a via stars and bars.
    extra = N-2*a
    bars = sorted(r.sample(range(extra+a-1), a-1))
    gaps = [y-x-1 for x, y in zip([-1]+bars, bars+[extra+a-1])]
    reads = []
    site = r.randrange(N)
    for gap in gaps:
        reads.append(cycle[site % N])
        site += 2+gap
    r.shuffle(reads)
    assert not set(reads) & {shuffle[x] for x in reads}
    updates, products, rejections = [], [], []
    for reader in reads:
        for attempt in range(10000):
            product = list(range(N))
            swaps = []
            for _ in range(int(law[1:])):
                x = r.randrange(N)
                y = r.randrange(N-1)
                y += y >= x
                product[x], product[y] = product[y], product[x]
                swaps.append([x, y])
            action = [shuffle[product[x]] for x in range(N)]
            if reader not in {action[x] for x in reads}:
                break
        else:
            raise RuntimeError('Legal key rejection cap')
        updates.append(action)
        products.append(swaps)
        rejections.append(attempt)
    return {'D': deck, 'R': reads, 'S': shuffle, 'U': updates,
            'swaps': products, 'rejections': rejections, 'law': law}


def encode(plaintext, k):
    out = []
    for row in plaintext:
        deck = k['D'][:]
        body = []
        for letter in row:
            body.append(deck[k['R'][letter]])
            deck = [deck[site] for site in k['U'][letter]]
        out.append(body)
    return out


def decode(ciphertext, k):
    # Independent inverse-position representation; no encode calls.
    read_letter = {site: letter for letter, site in enumerate(k['R'])}
    inv_updates = []
    for action in k['U']:
        inv = [0]*N
        for site, value in enumerate(action):
            inv[value] = site
        inv_updates.append(inv)
    out = []
    for row in ciphertext:
        position = [0]*N
        for site, label in enumerate(k['D']):
            position[label] = site
        body = []
        for label in row:
            letter = read_letter[position[label]]
            body.append(letter)
            position = [inv_updates[letter][site] for site in position]
        out.append(body)
    return out


def packet(stage, trial, law, books):
    pt, meta = source(stage, trial, books)
    k = key(stage, trial, law, meta['alphabet_size'])
    bodies = encode(pt, k)
    assert decode(bodies, k) == pt
    geometry(bodies)
    assert all(x != y for row in bodies for x, y in zip(row, row[1:]))
    ret = returns(bodies)
    assert ret['opportunities'] == 1152 and ret['drop_opportunities'] == 1120
    kh = hashlib.sha256(json.dumps(k, sort_keys=True).encode()).hexdigest()
    return {'stage': stage, 'trial': trial, 'law': law, **meta, 'key_hash': kh,
            'source_hash': hashlib.sha256(bytes(x for row in pt for x in row)).hexdigest(),
            'S': bodies, 'plaintext': pt, 'key': k,
            'scores': {**scalar_scores(bodies), **ret}}


def cohort(stage, base, n, laws, books):
    rows = []
    for law in laws:
        clock(stage+'_'+law+'_before')
        path = GEN/(stage+'_'+law+'.jsonl')
        with path.open('w') as f:
            for trial in balanced(base, n):
                p = packet(stage, trial, law, books)
                f.write(json.dumps(p, separators=(',', ':'))+'\n')
                rows.append({k: v for k, v in p.items() if k not in ('S', 'plaintext', 'key')})
        clock(stage+'_'+law+'_after')
    (GEN/(stage+'_rows.json')).write_text(json.dumps(rows, separators=(',', ':'))+'\n')
    return rows


def interval(values, lo=.025, hi=.975):
    s = sorted(values)
    return [s[math.ceil(lo*len(s))-1], s[math.ceil(hi*len(s))-1]]


def summary(values, eye=None):
    import statistics
    out = {'n': len(values), 'median': statistics.median(values),
           'central95': interval(values), 'IQR': interval(values, .25, .75)}
    if eye is not None:
        le, ge = sum(x <= eye for x in values), sum(x >= eye for x in values)
        out.update({'eye': eye, 'inside': out['central95'][0] <= eye <= out['central95'][1],
                    'le': le, 'ge': ge, 'lower_add_one': (1+le)/(len(values)+1),
                    'upper_add_one': (1+ge)/(len(values)+1)})
    return out


def binomial(k, n):
    from scipy.stats import beta
    return {'k': k, 'n': n, 'fraction': k/n,
            'clopper_pearson95': [float(beta.ppf(.025, k, n-k+1)) if k else 0,
                                 float(beta.ppf(.975, k+1, n-k)) if k<n else 1]}


def validate():
    clock('stage2_before')
    books = load_books()
    rows = cohort('validation', 98000000, 8, ['m8', 'm12', 'm20', 'full'], books)
    dump('VALIDATION.json', {'pass': True, 'packets': len(rows), 'characters': 1027*len(rows),
         'checks': 'Exact inverse-position roundtrip, labels0..82, zero doubles, lengths,36opening pairs,1152/1120opportunities; every production packet gets same checks.'})
    clock('stage2_after')


def pilot():
    from scipy.stats import mannwhitneyu
    clock('stage3_before')
    rows = cohort('pilot', 98010000, 64, ['m8', 'm20', 'full'], load_books())
    def vals(law, score):
        return [r['scores'][score] for r in rows if r['law']==law]
    s2 = mannwhitneyu(vals('m8', 'S2'), vals('m20', 'S2'), alternative='greater', method='asymptotic', use_continuity=True)
    b = mannwhitneyu(vals('full', 'b'), vals('m8', 'b'), alternative='less', method='asymptotic', use_continuity=True)
    ok = s2.pvalue < .01 and b.pvalue < .01
    dump('PILOT.json', {'pass': bool(ok), 'S2_m8_greater_m20': {'U': float(s2.statistic), 'p':float(s2.pvalue)},
         'b_full_less_m8': {'U':float(b.statistic), 'p':float(b.pvalue)},
         'cells': {law:{s:summary(vals(law,s)) for s in ['b','S2']} for law in ['m8','m20','full']}})
    clock('stage3_after')
    if not ok:
        raise RuntimeError('too weak to tell')


def main_run():
    from scipy.stats import ks_2samp, spearmanr
    assert json.loads((OUT/'PILOT.json').read_text())['pass']
    clock('stage4_before')
    rows = cohort('main', 98100000, 256, ['m8','m12','m16','m20'], load_books())
    old = json.loads((OUT/'SAVED_BASELINES.json').read_text())
    cells, compare = {}, {}
    replicated, discrepant = True, False
    for law in ['m8','m12','m16','m20']:
        rr = [r for r in rows if r['law']==law]
        assert len(set(r['key_hash'] for r in rr)) == 256
        assert collections.Counter(r['language'] for r in rr) == {'en':128,'fi':128}
        assert len(set(r['book'] for r in rr)) == 9
        scores = {s:[r['scores'][s] for r in rr] for s in EYE}
        cell = {s:summary(v,EYE[s]) for s,v in scores.items()}
        cell['b_tail'] = binomial(sum(x>=EYE['b'] for x in scores['b']),256)
        corner = sum(r['scores']['b']>=EYE['b'] and r['scores']['S2']<=66 for r in rr)
        cell['corner'] = binomial(corner,256)
        corr = spearmanr(scores['b'],scores['S2'])
        cell['spearman_b_S2'] = {'rho':float(corr.statistic),'p':float(corr.pvalue)}
        cells[law] = cell
        compare[law] = {}
        replicated &= corner <= 5
        discrepant |= corner >= 13
        for s in ['b','S2']:
            baseline = [r[s] for r in old[law]]
            bs = summary(baseline)
            med = cell[s]['median']
            iqr_ok = bs['IQR'][0] <= med <= bs['IQR'][1]
            central_ok = bs['central95'][0] <= med <= bs['central95'][1]
            ks = ks_2samp(scores[s],baseline,alternative='two-sided',method='exact')
            compare[law][s] = {'saved':bs,'KS_D':float(ks.statistic),'KS_p':float(ks.pvalue),
                                'median_shift':med-bs['median'],'fresh_median_in_saved_IQR':iqr_ok,
                                'fresh_median_in_saved_central95':central_ok}
            replicated &= iqr_ok
            discrepant |= not central_ok
    reading = 'DISCREPANT' if discrepant else 'REPLICATED' if replicated else 'PARTIAL'
    dump('CELLS.json', cells)
    dump('COMPARE.json', {'reading':reading,'cells':compare,'frozen_rule':PROTO['reading']})
    clock('stage4_after_'+reading)


def manifest():
    dump('GENERATED_MANIFEST.json', {'files':[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]})
    clock('manifest_checkpoint')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['scorer','validate','pilot','main','manifest'])
    arg = parser.parse_args().stage
    GEN.mkdir(parents=True, exist_ok=True)
    {'scorer':scorer_check,'validate':validate,'pilot':pilot,'main':main_run,'manifest':manifest}[arg]()
