"""W706 eye rows: contradiction checks only (cert3 + vcert) on W685-capped, W675-open rows of trie0.in.
No key is printed, named or decoded: an open row is reported only as 'survives (complete branch)'."""
import hashlib, json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'src'))

CAP, VCAP = float(os.environ.get('W706_CAP', '10')), float(os.environ.get('W706_VCAP', '10'))

def job(arg):
    from lib3 import run
    idx, row, keep, scope_g = arg
    res = run(83, row['R'], row['menu'], bool(row['safe']), row['panels'], cap=CAP, vcap=VCAP,
              keep=os.path.join(HERE, ('certs_f2' if scope_g == 'followup' else 'certs'), 'row%03d.sk' % idx) if keep else None)
    out = dict(idx=idx, group=row['group'], tag=row['tag'], deck=row['deck'], frame=row['frame'], safe=row['safe'],
               readers=len(row['R']), actions=len(row['menu']))
    for k, v in res.items():
        if k == 'f':
            continue
        out[k] = v
    if res['status'] == 'open':
        out['survives'] = bool(res['replay'] and res['legal'])
        out['readers_bound'] = len(res['f'])
    return out

if __name__ == '__main__':
    scope = sys.argv[1]
    allowed = set(map(int, sys.argv[2].split(',')))  # reader-set sizes whose calibration cell passed
    from partB import parse
    from w685lib import seeded_deck, NAMES
    os.chdir(os.path.join(HERE, 'src'))
    raw = open('w675/trie0.in', 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == '3c545de26c26be59b97cfaa1e560926441468d4a1e574d26292482981f274b3d', sha
    rows = parse('w675/trie0.in')
    pb = json.load(open('res685/partB.json'))
    D, H = seeded_deck()
    msgs = json.load(open('messages.json'))['messages']
    md = msgs if isinstance(msgs, dict) else {str(i): x for i, x in enumerate(msgs)}
    byname = {('E' if m['side'] == 'east' else 'W') + str(m['ordinal']): m['values'] for m in md.values()}
    ref = [[D.index(c) for c in byname[nm][1:]] for nm in NAMES]
    os.chdir(HERE)
    nskip = 0
    for r in rows:
        if r['deck'] == 'D' and r['frame'] == 'skip':
            assert r['panels'] == ref; nskip += 1
    print('D skip panels rebuilt independently:', nskip, flush=True)
    capped = [r for r in pb if r.get('C2') == 'cap' and not r['w675'].startswith('closed')]
    assert len(capped) == 137
    if scope == 'primary':
        sel = [r for r in capped if r['deck'] == 'D' and r['frame'] == 'skip' and 'cut' in r['tag'].split('_')[-1]]
    elif scope == 'secondary':
        prim = {r['idx'] for r in capped if r['deck'] == 'D' and r['frame'] == 'skip' and 'cut' in r['tag'].split('_')[-1]}
        sel = [r for r in capped if r['idx'] not in prim]
    elif scope == 'followup':
        done = set()
        for fn in ('out/eyes_primary_27.json', 'out/eyes_secondary_27.json'):
            for r in json.load(open(os.path.join(HERE, fn))):
                if r['status'] == 'closed' and r.get('verify') == 'verified':
                    done.add(r['idx'])   # already proved; everything else is searched again
        v2 = [r for r in pb if r.get('C2') == 'closed' and r.get('C2p') != 'closed' and not r['w675'].startswith('closed')]
        sel = [r for r in capped if r['idx'] not in done] + v2
    elif scope == 'v2only':
        sel = [r for r in pb if r.get('C2') == 'closed' and r.get('C2p') != 'closed' and not r['w675'].startswith('closed')]
    sel_all = sel
    sel = [r for r in sel_all if r['readers'] in allowed]
    print(scope, 'eligible', len(sel_all), 'gated in', len(sel), 'sizes', sorted(allowed), flush=True)
    os.makedirs('certs', exist_ok=True); os.makedirs('certs_f2', exist_ok=True)
    jobs = [(r['idx'], rows[r['idx']], True, scope) for r in sel]
    for (idx, row, _, _s), r in zip(jobs, sel):
        assert row['tag'] == r['tag'] and row['deck'] == r['deck'] and row['frame'] == r['frame'] and row['safe'] == r['safe']
    t0 = time.time(); res = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap(job, jobs, chunksize=1)):
            res.append(r)
            if i % 10 == 9:
                print(i + 1, round(time.time() - t0, 1), flush=True)
                json.dump(res, open('out/eyes_%s_%s.json' % (scope, '-'.join(map(str, sorted(allowed)))), 'w'), indent=0)
    json.dump(res, open('out/eyes_%s_%s.json' % (scope, '-'.join(map(str, sorted(allowed)))), 'w'), indent=0)
    from collections import Counter
    print(Counter((r['status'], r.get('verify'), r.get('survives')) for r in res))
    print('done', round(time.time() - t0, 1))
