"""Drive sat_one.py jobs with a hard wall-clock kill.  Run: .venv python -X utf8 sat_drive.py plants|eye SECS WORKERS"""
import json
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import w738lib as L

PY = sys.executable


def run(job, secs):
    t = time.time()
    try:
        p = subprocess.run([PY, '-X', 'utf8', 'sat_one.py', json.dumps(job)], capture_output=True, text=True,
                           timeout=secs)
        r = json.loads(p.stdout) if p.returncode == 0 else dict(status='ERROR', err=p.stderr[-500:])
    except subprocess.TimeoutExpired:
        r = dict(status='TIMEOUT')
    r['wall'] = round(time.time() - t, 2)
    return dict(job=job, res=r)


def main():
    mode, secs, workers = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    jobs = []
    if mode == 'plants':
        seed = 738000
        for cell in L.CELLS:
            q = cell[3]
            for lang in (['EN'] if q == 3 else ['EN', 'FI']):
                for kind in ('letter', 'rank'):
                    for enc in 'AB':
                        jobs.append(dict(what='plant', cell=cell, lang=lang, seed=seed, kind=kind, enc=enc))
                    seed += 1
    else:
        for cell in L.CELLS:
            for enc in 'AB':
                jobs.append(dict(what='eye', cell=cell, enc=enc))
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda j: run(j, secs), jobs))
    json.dump(res, open(f'sat_{mode}.json', 'w'), indent=0)
    c = Counter()
    for r in res:
        j, x = r['job'], r['res']
        c[f"{j.get('kind', 'eye')}_{j['enc']}_{x['status']}_{(x.get('verified') or ['-'])[0]}"] += 1
    print(json.dumps(c))
    for r in res:
        j, x = r['job'], r['res']
        print(L.cell_key(tuple(j['cell'])), j.get('lang', ''), j.get('kind', ''), j['enc'], x['status'],
              x.get('verified'), x['wall'], x.get('conflicts'))


if __name__ == '__main__':
    main()
