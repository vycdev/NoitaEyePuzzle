"""W706 calibration with cert3 + vcert on the W685 QC generator (cells 2 = QC EN27, 3 = QC FI30)."""
import json, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'src'))

def job(j):
    from lib3 import run
    D = j['D']
    norm = [[D.index(c) for c in w] for w in j['cards']]
    res = run(83, j['R'], j['menu'], True, norm, cap=10.0, vcap=10.0)
    out = dict(cell=j['cell'], bank=j['bank'], plant=j['plant'])
    out.update({k: v for k, v in res.items() if k != 'f'})
    if res['status'] == 'open' and j['planted_f'] is not None:
        out['equals_planted_on_visited'] = all(j['planted_f'][r] == a for r, a in res['f'].items())
        out['visited_readers'] = len(res['f'])
    return out

if __name__ == '__main__':
    lo, hi, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    os.chdir(os.path.join(HERE, 'src'))
    import partA
    from w685lib import seeded_deck
    D, H = seeded_deck()
    jobs, banklog = partA.build(D, H, nbank=hi + 1)
    jobs = [j for j in jobs if j['cell'] in (2, 3) and lo <= j['bank'] <= hi]
    banks = [b for b in banklog if b.get('cell') in (2, 3) and (b.get('summary') or lo <= b.get('bank', -1) <= hi)]
    os.chdir(HERE)
    json.dump(banks, open('out/banks_%s.json' % tag, 'w'))
    print('jobs', len(jobs), flush=True)
    t0 = time.time(); res = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap(job, jobs, chunksize=1)):
            res.append(r)
            if i % 16 == 15:
                print(i + 1, round(time.time() - t0, 1), flush=True)
                json.dump(res, open('out/calib3_%s.json' % tag, 'w'), indent=0)
    json.dump(res, open('out/calib3_%s.json' % tag, 'w'), indent=0)
    from collections import Counter
    c = Counter((r['cell'], r['plant'], r['status'], r.get('verify'), r.get('replay')) for r in res)
    for k, v in sorted(c.items(), key=str): print(k, v)
    print('done', round(time.time() - t0, 1))
