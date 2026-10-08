"""Independent saved full-deck calibration check; no Eye input."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / 'results/insertion_joint_full_order_search_v1/attempt_02'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def decode_ranks(bodies, deck, k):
    assert sorted(deck) == list(range(83)) and 0 <= k <= 82
    ranks = []
    # Position-map simulation independently shifts affected indices.
    for body in bodies:
        pos = {label: i for i, label in enumerate(deck)}
        for c in body:
            rank = pos[c]
            ranks.append(rank)
            for label in pos:
                if label != c:
                    if rank < pos[label] <= k:
                        pos[label] -= 1
                    elif k <= pos[label] < rank:
                        pos[label] += 1
            pos[c] = k
            assert len(set(pos.values())) == 83
    return ranks


paths = [Path(__file__), TRIAL / 'TRIALS.jsonl', TRIAL / 'STARTED.json'] + [TRIAL / f'truth_case_{i:02d}.json' for i in range(4)]
save('JOINT_REVIEW_STARTED.json', {'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
    'scope': 'Sixteen saved generated-control optimizer outputs and two planted rank traces; no new optimizer run or actual input.'})
rows = [json.loads(line) for line in (TRIAL / 'TRIALS.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(rows) == 16
checks = []
events = 0
for ci in range(4):
    case = json.loads((TRIAL / f'truth_case_{ci:02d}.json').read_bytes())
    bodies = case['bodies']
    assert list(map(len, bodies)) == [98, 102, 117, 101, 136, 123, 118, 119]
    planted = None
    if case['kind'] == 'positive':
        ranks = decode_ranks(bodies, case['deck'], case['k'])
        assert ranks == [r for body in case['rank_traces'] for r in body]
        assert set(ranks) == set(case['palette']) and len(set(ranks)) == case['m']
        planted = True
    fits = 0
    best = None
    selected = [r for r in rows if r['case'] == ci]
    assert len(selected) == 4 and sorted(r['restart'] for r in selected) == list(range(4))
    for row in selected:
        q = row['result']
        ranks = decode_ranks(bodies, q['deck'], q['k'])
        assert len(ranks) == 914
        hist = [ranks.count(r) for r in range(83)]
        support = len(set(ranks))
        overflow = 914 - sum(sorted(hist, reverse=True)[:case['m']])
        objective = overflow + .01 * support
        assert hist == q['histogram']
        assert support == q['support'] and overflow == q['overflow_events']
        assert abs(objective - q['objective']) < 1e-9
        assert q['fit'] == (support <= case['m'])
        fits += support <= case['m']
        events += 914
        if best is None or objective < best['objective']:
            best = {'objective': objective, 'support': support, 'overflow': overflow}
    checks.append({'case': ci, 'kind': case['kind'], 'm': case['m'], 'fits': fits,
                   'planted_rank_trace_verified': planted, 'best': best})
save('JOINT_REVIEW_RESULT.json', {'status': 'PASS', 'candidates': len(rows), 'candidate_events': events,
    'planted_events': 1828, 'cases': checks,
    'correction': 'The earlier first-event control increments its counter once per compared order configuration, not per event. Its reported564 counts configurations comparing lists of first-occurrence ranks. This checkpoint makes no564-event claim.',
    'scope': 'Corrected attempt02 has914 events/case; attempt01 used7312 and remains preserved. Neither planted case fit; no Eye screen justified by this heuristic.'})
print(json.dumps({'status': 'PASS', 'candidate_events': events, 'cases': checks}))
