"""Compact summary of W686 outputs for results/work/W686/."""
import json, collections, hashlib, os, statistics as stt, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w686lib import load_messages
HERE = os.path.dirname(os.path.abspath(__file__))
msgs = load_messages()
t1 = json.load(open(os.path.join(HERE, 'out', 'test1.json')))
t2 = json.load(open(os.path.join(HERE, 'out', 'test2.json')))
pl = json.load(open(os.path.join(HERE, 'out', 'plants.json')))
TU = json.load(open(os.path.join(HERE, 'tuples.json')))
def sha(p): return hashlib.sha256(open(os.path.join(HERE, p), 'rb').read()).hexdigest()
def gaps(b):
    last = {}; g = []
    for t, c in enumerate(b):
        if c in last: g.append(t - last[c])
        last[c] = t
    return g
S = {}
S['inputs_sha256'] = {p: sha(p) for p in ['messages.json', 'trigrams.csv', 'MAP_AND_COMMUNITY.json', 'EXAMPLE_LOCATIONS.csv',
                                         'w674/coupled_pilot.json', 'w674/coupled.json', 'w674/part_0_96.json',
                                         'w674/part_96_128.json', 'w674/lymmsbinoculars.py']}
S['body_facts'] = {}
for st in (1, 3):
    S['body_facts']['c%d' % st] = dict(distinct=[len(set(m[st:])) for m in msgs], min_gap=[min(gaps(m[st:])) for m in msgs],
                                      repeats_gap_lt54=[sum(1 for x in gaps(m[st:]) if x < 54) for m in msgs])
S['tuples'] = dict(distinct_by_target=dict(collections.Counter(str(t['target']) for t in TU['tuples'])),
                   target0=sum(t['target'] == 0 for t in TU['tuples']), direct_extra=len(TU['direct']))
def t1sum(rows):
    out = {}
    for ru in ('U1', 'U2', 'U3'):
        for st in (1, 3):
            a = [r['agree'] for r in rows if r['set'][3] == ru and r['set'][2] == st]
            out['%s_c%d' % (ru, st)] = dict(n=len(a), mean=round(sum(a) / len(a), 3), max=max(a), of=109 if st == 1 else 93)
    f2 = [r['first2'] for r in rows if r['first2'] is not None]
    out['first_two_c1c2_of16'] = dict(mean=round(sum(f2) / len(f2), 3), max=max(f2), all16=sum(x == 16 for x in f2))
    out['fully_legal_A30'] = sum(r['legal'] for r in rows)
    out['longest_legal_prefix_any_panel'] = max(max(r['legal_pref']) for r in rows)
    out['settings'] = len(rows)
    return out
S['test1_perpanel'] = {k: t1sum(t1[k]) for k in ('eye', 'shift', 'ctrl')}
def t2sum(rows):
    out = dict(settings=len(rows), alias_S0_settings=sum(r['alias'] for r in rows), fully_legal_A30=sum(r['legal'] for r in rows),
               reached_second_panel=sum(r['panels_done'] >= 2 for r in rows))
    for ru in ('U1', 'U2', 'U3'):
        e1 = [r['legal_pref'][0] for r in rows if r['set'][3] == ru]
        out['E1_longest_legal_prefix_' + ru] = max(e1)
        out['E1_mean_legal_prefix_' + ru] = round(sum(e1) / len(e1), 3)
    out['distinct_key_states'] = len({r['state'] for r in rows})
    return out
S['test2_commonkey'] = dict(eye=t2sum(t2['eye']), ctrl=t2sum(t2['ctrl']), duplicate_settings_skipped=dict(eye=t2['dup'], ctrl=t2['dupc']))
pc = collections.defaultdict(list)
for r in pl: pc['%s_%s_c%d' % (r['mode'], r['set'][3], r['set'][2])].append(r)
S['plants'] = {k: dict(n=len(v), roundtrip_exact=all(r['roundtrip'] for r in v),
                       tree_full=sum(r['tree_held'] == r['tree_total'] for r in v),
                       tree_mean=round(sum(r['tree_held'] / r['tree_total'] for r in v) / len(v), 4),
                       max_distinct=max(r['max_distinct'] for r in v), min_gap=min(r['min_gap'] for r in v)) for k, v in sorted(pc.items())}
os.makedirs(os.path.join(HERE, 'publish'), exist_ok=True)
json.dump(S, open(os.path.join(HERE, 'publish', 'summary.json'), 'w'), indent=1)
# compact target-0 tuple list
tl = [dict(world=t['world'], mask=['october2020', 'installed'][t['mask']], slot=t['slot'], d=t['d'], locs=t['locs'], states=t['sig'])
      for t in TU['tuples'] if t['target'] == 0] + [dict(world=t['world'], mask=['october2020', 'installed'][t['mask']], slot=None,
      d=0, locs=t['locs'], states=t['sig'], direct=True) for t in TU['direct']]
json.dump(tl, open(os.path.join(HERE, 'publish', 'tuples_target0.json'), 'w'), separators=(',', ':'))
print(json.dumps({k: S[k] for k in ('test1_perpanel', 'test2_commonkey')}, indent=0)[:3000])
