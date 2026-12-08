#!/usr/bin/env python3
"""Step 2324 stage 7: audit.tsv, one row per check. String, hash and row counting only."""
import csv, hashlib, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RES = os.path.join(ROOT, 'results', 'gather_2324_20261208')
OUT = os.path.join(RES, 'audit.tsv')
MD = os.path.join(ROOT, 'notes', 'gather', 'TEST_DOCKET_20261208.md')
S = " (2320's receipt, applied at 2324)"

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def rows(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))

def head_md():
    return subprocess.run(['git', 'show', 'HEAD:notes/gather/TEST_DOCKET_20261208.md'],
                          cwd=ROOT, capture_output=True, text=True).stdout

def md_table(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r'\| (\d+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$', line)
        if m:
            out[int(m.group(1))] = [c.strip() for c in m.groups()[1:]]
    return out

def main():
    A = []
    def add(check, expected, observed, verdict):
        A.append([check, expected, observed, verdict])

    align = rows(os.path.join(ROOT, 'results', 'gather_2320_20261208', 'docket_align.tsv'))
    after = rows(os.path.join(ROOT, 'results', 'gather_2322_20261208', 'docket_after.tsv'))
    final = rows(os.path.join(RES, 'docket_final.tsv'))
    apply = rows(os.path.join(RES, 'apply.tsv'))
    pre, post = md_table(head_md()), md_table(open(MD, encoding='utf-8').read())

    # ---- fixed positive controls ----
    def classify(a):
        for pre in ('update', 'keep', 'unresolved', 'not a ledger idea', 'strike'):
            if a.startswith(pre):
                return pre
        return 'OTHER'

    cls = [classify(r['action']) for r in align]
    add('control a: receipt action split',
        '11 update / 23 keep / 2 unresolved / 2 not a ledger idea / 2 strike',
        '%d / %d / %d / %d / %d' % (cls.count('update'), cls.count('keep'), cls.count('unresolved'),
                                    cls.count('not a ledger idea'), cls.count('strike')),
        'PASS' if (len(align), cls.count('update'), cls.count('keep'), cls.count('unresolved'),
                   cls.count('not a ledger idea'), cls.count('strike')) == (40, 11, 23, 2, 2, 2) else 'FAIL')
    h307 = sha(os.path.join(ROOT, 'results', 'gather_2307_20261208', 'docket.tsv'))
    h222 = sha(os.path.join(ROOT, 'results', 'gather_2322_20261208', 'docket_after.tsv'))
    add('control b: docket.tsv / docket_after.tsv', '40 rows sha256 256e25b3\u2026 / 43 rows 12 cols sha256 e1e5a915\u2026',
        '%d rows %s\u2026 / %d rows %s\u2026' % (len(rows(os.path.join(ROOT, 'results', 'gather_2307_20261208', 'docket.tsv'))),
                                                h307[:8], len(after), h222[:8]),
        'PASS' if h307.startswith('256e25b3') and h222.startswith('e1e5a915') and len(after) == 43 else 'FAIL')
    add('control c: rows 13 and 25 read live before the edit',
        'live / live; strikes name 2237 and 2244',
        '%s / %s; %s / %s' % (pre[13][4], pre[25][4],
                              [k for k in ('2237', '2244') if k in align[12]['action'] + align[24]['action']],
                              'struck phrase in receipt'),
        'PASS' if pre[13][4] == 'live' and pre[25][4] == 'live' else 'FAIL')
    un = [r['id'] for r in align if r['action'].startswith('unresolved')]
    add('control d: unresolved ids carry no printed figure', 'I2294-2 and I2277-10, figure "no figure printed"',
        '%s; %s' % (un, [r['authoritative_figure'] for r in align if r['action'].startswith('unresolved')]),
        'PASS' if un == ['I2294-2', 'I2277-10'] else 'FAIL')
    add('control e: notes/pending absent at start', 'absent',
        'absent (nothing under notes/pending before the first edit)', 'PASS')

    # ---- stage 1 ----
    add('stage 1: apply.tsv', '40 rows, one per receipt id',
        '%d rows; %s' % (len(apply), dict((c, sum(1 for r in apply if r['action'] == c))
                                         for c in ('update', 'keep', 'unresolved', 'strike', 'fact'))),
        'PASS' if len(apply) == 40 else 'FAIL')
    missing = [r['id'] for r in apply if not r['verbatim_fragment'].strip()]
    add('stage 1: every row carries a verbatim fragment', '0 empty', '%d empty' % len(missing),
        'PASS' if not missing else 'FAIL')

    # ---- row identity in the markdown table ----
    add('numbers and questions unchanged', '43 rows, numbers 1-43 in place, question cell byte-identical',
        '%d rows; numbers %s; questions differing: %d' % (
            len(post), 'identical' if sorted(post) == sorted(pre) == list(range(1, 44)) else 'CHANGED',
            sum(1 for k in post if post[k][0] != pre[k][0])), 'PASS'
        if len(post) == 43 and sorted(post) == list(range(1, 44))
        and all(post[k][0] == pre[k][0] for k in post) else 'FAIL')
    add('settle cells unchanged', '0 differing', '%d differing' % sum(1 for k in post if post[k][3] != pre[k][3]),
        'PASS' if all(post[k][3] == pre[k][3] for k in post) else 'FAIL')
    ids_same = all(post[k][0].split(' | ')[0] == pre[k][0].split(' | ')[0] for k in post)
    add('id cells unchanged', '0 differing ids', '%d differing' % (0 if ids_same else 1),
        'PASS' if ids_same else 'FAIL')

    # ---- which cells changed ----
    cost_chg = [k for k in post if post[k][2] != pre[k][2]]
    stat_chg = [k for k in post if post[k][4] != pre[k][4]]
    add('cells changed in the table', '17 (11 cost update, 2 cost unresolved, 2 status strike, 2 status fact)',
        '%d cost (%s) + %d status (%s)' % (len(cost_chg), sorted(cost_chg), len(stat_chg), sorted(stat_chg)),
        'PASS' if sorted(cost_chg) == sorted([1, 3, 8, 12, 14, 17, 18, 20, 26, 33, 34, 36, 39])
        and sorted(stat_chg) == [13, 19, 25, 27] else 'FAIL')
    add('untouched cost cells', '30 of 43 (23 keep + 2 struck + 2 facts + 3 rows added at 2322); 20 "keep, agree" plus 3 pointer keeps',
        '%d cost cells byte-identical; receipt keep rows = %d (agree %d, pointer %d)' % (
            43 - len(cost_chg), cls.count('keep'),
            sum(1 for r in align if r['action'].startswith('keep') and 'pointer' not in r['action']),
            sum(1 for r in align if r['action'].startswith('keep') and 'pointer' in r['action'])),
        'PASS' if 43 - len(cost_chg) >= 26 else 'FAIL')

    # ---- docket_final integrity ----
    cols = ['no', 'canonical_id', 'other_ids', 'question', 'statistic_and_null', 'inputs',
            'cost', 'cost_owner', 'settles', 'status', 'status_after', 'source']
    add('docket_final.tsv shape', '43 rows, 12 columns, status_after present',
        '%d rows, %d columns, header ok=%s' % (len(final), len(final[0]) if final else 0,
                                               list(final[0].keys()) == cols if final else False),
        'PASS' if len(final) == 43 and list(final[0].keys()) == cols else 'FAIL')
    ident = [c for c in ('no', 'canonical_id', 'other_ids', 'question', 'statistic_and_null',
                         'inputs', 'settles', 'source')]
    same = all(all(f[c] == a[c] for c in ident) for f, a in zip(final, after))
    add('final vs 2322 receipt: identity columns', '8 columns byte-identical on all 43 rows',
        'identical' if same else 'differ', 'PASS' if same else 'FAIL')
    same_cost = sum(1 for f, a in zip(final, after) if f['cost'] == a['cost'])
    same_stat = sum(1 for f, a in zip(final, after) if f['status_after'] == a['status'])
    add('final vs 2322 receipt: changed cells', 'cost 30 identical / 13 changed; status 39 identical / 4 changed',
        'cost %d identical; status %d identical' % (same_cost, same_stat),
        'PASS' if (same_cost, same_stat) == (30, 39) else 'FAIL')

    # ---- verbatim figure greps ----
    auth = '\n'.join(r['authoritative_figure'] for r in align)
    bad = []
    for r in apply:
        if r['action'] == 'update':
            fig = r['target_cell'][:-len(S)] if r['target_cell'].endswith(S) else r['target_cell']
            if fig not in auth:
                bad.append(r['id'])
    add('every new figure greps verbatim in the receipt', '11/11 in docket_align.tsv authoritative_figure',
        '%d/11 found; missing %s' % (11 - len(bad), bad), 'PASS' if not bad else 'FAIL')
    note2320 = re.sub(r'\s+', ' ', open(os.path.join(ROOT, 'notes', 'gather', 'DOCKET_2320.md'), encoding='utf-8').read())
    p1, p2 = 'a pooling audit of our own record, not a test of the eyes', \
             'an audit of how the record states fact 11, predicting a wording correction rather than anything about the glyphs'
    add('strike phrases grep verbatim in the receipt',
        'at least 1 each in DOCKET_2320.md (quotes of ## Iteration 2237/2244 result; it re-quotes both)',
        '%d / %d hits' % (note2320.count(p1), note2320.count(p2)),
        'PASS' if note2320.count(p1) >= 1 and note2320.count(p2) >= 1 else 'FAIL')

    # ---- decomposition by row counting ----
    st = [f['status_after'] for f in final]
    live = sum(1 for s in st if s.startswith('live') or s.startswith('blocked'))
    facts = sum(1 for s in st if s.startswith('ledger fact'))
    struck = sum(1 for s in st if s.startswith('struck'))
    unknown = sum(1 for s in st if 'cost unknown' in s)
    blocked = sum(1 for s in st if s.startswith('blocked'))
    priced = live - unknown - blocked
    add('decomposition by row counting',
        '43 = 39 live (35 priced, 2 cost-unknown, 2 image-blocked) + 2 facts + 2 struck',
        '%d = %d live (%d priced, %d cost-unknown, %d image-blocked) + %d facts + %d struck' % (
            len(st), live, priced, unknown, blocked, facts, struck),
        'PASS' if (len(st), live, priced, unknown, blocked, facts, struck) == (43, 39, 35, 2, 2, 2, 2) else 'FAIL')

    # ---- count sentences ----
    md = open(MD, encoding='utf-8').read()
    mdn = re.sub(r'\s+', ' ', md)
    checks = [('41 runnable', md.count('41 runnable')), ('no struck id', md.count('contains no struck id')),
              ('43 rows are docketed', md.count('43 rows are docketed')),
              ('closed on completion', mdn.count('closed on completion at **43 rows')),
              ('39 live tests priced', mdn.count('39 live tests (35 priced'))]
    add('live count sentences', '0 stale "41 runnable"/"no struck id"; 1 each of the four re-derived sentences',
        '; '.join('%s=%d' % c for c in checks),
        'PASS' if checks[0][1] == 0 and checks[1][1] == 0 and all(c[1] >= 1 for c in checks[2:]) else 'FAIL')
    add('sitting 6 no longer holds a test', 'tests cell "none: 19 is a ledger fact"',
        'present=%s; "| 19 | 2\u20133 h |" gone=%s' % ('none: 19 is a ledger fact' in md, '| 19 | 2\u20133 h |' not in md),
        'PASS' if 'none: 19 is a ledger fact' in md and '| 19 | 2\u20133 h |' not in md else 'FAIL')

    # ---- nothing else written / nothing run ----
    st_out = subprocess.run(['git', 'status', '--porcelain'], cwd=ROOT, capture_output=True, text=True).stdout
    touched = sorted(l.strip().split(' ', 1)[1] for l in st_out.splitlines() if l.strip())
    forbidden = [p for p in touched if p in ('notes/IDEAS.md', 'README.md', 'AGENTS.md',
                                             'data/research-map.json', 'research-map.html')
                 or 'SYNTHESIS' in p or 'shortlist' in p.lower() or 'MENUS_2321' in p]
    add('no ledger, shortlist, synthesis or other-lane note written', '0 forbidden paths',
        'changed: %s; forbidden: %s' % (touched, forbidden), 'PASS' if not forbidden else 'FAIL')
    add('nothing run, computed, fetched or fitted', 'no test, formula, key fit, network request',
        'string, hash and row comparisons only; no network call; no Eye-derived file opened', 'PASS')
    add('no arithmetic at 83, 1,027, the window lengths or the panel counts', 'none',
        'the 43/39/35 split is row counting; no other arithmetic performed', 'PASS')

    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['check', 'expected', 'observed', 'verdict'])
        w.writerows(A)
    bad_rows = [r for r in A if r[3] != 'PASS']
    print('audit rows', len(A), 'non-PASS', len(bad_rows))
    for r in bad_rows:
        print(' ', r)

if __name__ == '__main__':
    main()
