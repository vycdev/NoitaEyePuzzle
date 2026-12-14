"""W729 eye rows (frozen 12:17 UTC): the 34 W685-capped, W675-open, D skip, 30-reader cut rows of trie0.in.
Contradiction checks only (cert5 30 s + vcert 45 s). Gated by out/calib5_verdicts.json. An open row stops the run
and is reported only as 'survives'; no key is printed, named, rendered or decoded."""
import hashlib, json, os, sys, time
from multiprocessing import Pool
from partB import parse
from w685lib import seeded_deck, NAMES

CAP, VCAP = 30.0, 45.0
TRIE = r'C:/Users/Vycto/eyeopus/W729/w675root/generated/work_W675/trie0.in'
ROWS = [48, 50, 52, 72, 74, 76, 78, 138, 140, 142, 144, 148, 150, 152, 154, 166, 168, 174, 176, 214, 216, 218, 220,
        224, 226, 228, 230, 258, 260, 262, 274, 276, 278, 280]


def job(arg):
    from lib5 import run
    idx, row = arg
    res = run(83, row['R'], row['menu'], bool(row['safe']), row['panels'], cap=CAP, vcap=VCAP,
              keep=os.path.join('certs', 'row%03d.sk' % idx))
    out = dict(idx=idx, tag=row['tag'], safe=row['safe'], readers=len(row['R']), actions=len(row['menu']))
    for k, v in res.items():
        if k != 'f':
            out[k] = v
    if res['status'] == 'open':
        out['survives'] = bool(res['replay'] and res['legal'])
    return out


if __name__ == '__main__':
    raw = open(TRIE, 'rb').read().replace(b'\r\n', b'\n')
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == '3c545de26c26be59b97cfaa1e560926441468d4a1e574d26292482981f274b3d', sha
    rows = parse(TRIE)
    pb = json.load(open('../src/results/work/W685/partB.json'))
    capped = [r for r in pb if r.get('C2') == 'cap' and not r['w675'].startswith('closed')]
    assert len(capped) == 137
    sel = [r for r in capped if r['deck'] == 'D' and r['frame'] == 'skip' and 'cut' in r['tag'].split('_')[-1]
           and r['readers'] == 30]
    assert [r['idx'] for r in sel] == ROWS, [r['idx'] for r in sel]
    for r in sel:
        row = rows[r['idx']]
        assert (row['tag'], row['deck'], row['frame'], row['safe'], len(row['R']), len(row['menu'])) == \
               (r['tag'], r['deck'], r['frame'], r['safe'], r['readers'], r['actions'])
    D, H = seeded_deck()
    msgs = json.load(open('../src/data/derived/messages.json'))['messages']
    md = msgs if isinstance(msgs, dict) else {str(i): x for i, x in enumerate(msgs)}
    byname = {('E' if m['side'] == 'east' else 'W') + str(m['ordinal']): m['values'] for m in md.values()}
    ref = [[D.index(c) for c in byname[nm][1:]] for nm in NAMES]
    nskip = 0
    for row in rows:
        if row['deck'] == 'D' and row['frame'] == 'skip':
            assert row['panels'] == ref
            nskip += 1
    print('D skip panels rebuilt independently:', nskip, flush=True)
    if '--check' in sys.argv:
        print('input checks passed; 34 rows selected:', [r['idx'] for r in sel]); sys.exit(0)
    ver = json.load(open('out/calib5_verdicts.json'))
    if ver.get('A'):
        gated = list(sel)
    else:
        gated = [r for r in sel if ver.get('M%d%s' % (r['actions'], 'safe' if r['safe'] else 'any'))]
    print('rows', len(sel), 'gated in', len(gated), [r['idx'] for r in gated], flush=True)
    os.makedirs('certs', exist_ok=True)
    jobs = [(r['idx'], rows[r['idx']]) for r in gated]
    t0 = time.time(); res = []
    pool = Pool(2)
    stopped = None
    try:
        for r in pool.imap(job, jobs, chunksize=1):
            res.append(r)
            print(json.dumps({k: r.get(k) for k in ('idx', 'tag', 'safe', 'actions', 'status', 'nodes', 'sec', 'verify', 'verify_wall', 'survives')}), flush=True)
            json.dump(res, open('out/eyes5.json', 'w'), indent=0)
            if r['status'] == 'open':
                stopped = 'complete consistent branch at row %d; run stopped' % r['idx']
                break
    finally:
        pool.terminate(); pool.join()
    json.dump(dict(rows=res, stopped=stopped, gated=[r['idx'] for r in gated],
                   not_gated=[r['idx'] for r in sel if r not in gated]), open('out/eyes5.json', 'w'), indent=0)
    from collections import Counter
    print(Counter((r['status'], r.get('verify'), r.get('survives')) for r in res), stopped)
    print('done', round(time.time() - t0, 1))
