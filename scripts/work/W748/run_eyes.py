"""W748 Eye runs. Usage: python -B run_eyes.py <arms comma list> <cells comma list or 'all'> <cap seconds> <out name>
Order: D gather c1, D gather c3, D scatter c3, then the remaining cells in W725 order."""
import hashlib
import json
import sys
import time

import w748data as d
from w748lib import eye_instance, GEN
from check import replay_witness

ORDER = ['D-g-c1-m3', 'D-g-c3-m3', 'D-s-c3-m3']


def ordered_cells():
    cells = {c.name: c for c in d.cells(3)}
    w725 = [c.name for c in d.cells(3)]  # D9, D, D1 x g, s x c1, c3
    names = ORDER + [n for n in w725 if n not in ORDER]
    return [cells[n] for n in names]


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def main():
    arms = sys.argv[1].split(',')
    pick = sys.argv[2]
    cap_s = float(sys.argv[3])
    out = GEN / f'eyes_{sys.argv[4]}.json'
    rows = []
    for c in ordered_cells():
        if pick != 'all' and c.name not in pick.split(','):
            continue
        for arm in arms:
            inst = eye_instance(c, arm)
            cert = str(GEN / f'cert_{c.name}_{arm}.txt')
            t0 = time.time()
            res = inst.run(10**12, cap_s, cert)
            row = dict(cell=c.name, arm=arm, status={0: 'EMPTY', 1: 'WITNESS', -1: 'CAPPED'}[res['status']],
                       nodes=res['nodes'], cap_leaves=res['cap_leaves'], copy_leaves=res['copy_leaves'],
                       max_depth=res['max_depth'], cpu=res['cpu'], wall=round(time.time() - t0, 2),
                       queries=sum(len(w) for w in inst.wires))
            if res['status'] == 1:
                bits = {r: b for r, b in enumerate(res['bits']) if b >= 0}
                ranks, used = replay_witness(inst.phys, inst.wires, inst.copies, bits, inst.cap)
                row['used'] = used
                row['bits'] = bits
                row['ranks'] = ranks
            if res['status'] in (0, 1):
                row['cert_sha256'] = sha(cert)
                row['cert_lines'] = sum(1 for _ in open(cert))
            print(json.dumps({k: v for k, v in row.items() if k not in ('bits', 'ranks')}), flush=True)
            rows.append(row)
            out.write_text(json.dumps(rows) + '\n')


if __name__ == '__main__':
    main()
