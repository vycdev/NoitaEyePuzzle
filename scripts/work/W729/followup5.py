"""Declared follow-up (12:37 UTC): re-verify saved certificates of gated rows that closed with verification timeout.
vcert with a 600 s cap on the regenerated row input; no new search."""
import json, os, subprocess, sys, time
from multiprocessing import Pool
from partB import parse
from lib5 import write_input
TRIE = r'C:/Users/Vycto/eyeopus/W729/w675root/generated/work_W675/trie0.in'

def one(idx):
    rows = parse(TRIE)
    row = rows[idx]
    inp = 'tmp/fu_%03d.txt' % idx
    write_input(inp, 83, row['R'], row['menu'], bool(row['safe']), row['panels'], 30.0)
    t = time.perf_counter()
    v = subprocess.run(['./vcert.exe', inp, 'certs/row%03d.sk' % idx, '1' if row['safe'] else '0', '600'],
                       capture_output=True, text=True)
    return dict(idx=idx, tag=row['tag'], safe=row['safe'], verify=v.stdout.split()[0], detail=v.stdout.strip(),
                verify_wall=round(time.perf_counter() - t, 2))

if __name__ == '__main__':
    res = json.load(open('out/eyes5.json'))['rows']
    todo = [r['idx'] for r in res if r['status'] == 'closed' and r.get('verify') == 'timeout']
    print('re-verify', todo, flush=True)
    out = []
    with Pool(2) as pool:
        for r in pool.imap(one, todo):
            print(json.dumps(r), flush=True); out.append(r)
    json.dump(out, open('out/followup5.json', 'w'), indent=1)
    print('done')
