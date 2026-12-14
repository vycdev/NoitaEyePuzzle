"""Part A v2: checkers C2 / C2' on fresh banks 32-63 (primary) and on banks 0-31 (development)."""
import json, sys, time
from multiprocessing import Pool
import partA
from w685lib import seeded_deck, domains, check_C2, check_C2phys, check_R1_panel, replay


def run_job2(job):
    D = job['D']
    R, menu = job['R'], job['menu']
    dom = domains(R, menu, True)
    norm = [[D.index(c) for c in w] for w in job['cards']]
    out = dict(cell=job['cell'], bank=job['bank'], plant=job['plant'])
    r1 = [check_R1_panel(w, R, menu, dom) for w in norm]
    out['R1'] = [s for s, _ in r1]
    t = time.perf_counter()
    c, f, nodes = check_C2(norm, R, menu, dom)
    out.update(C2=c, C2_nodes=nodes, C2_sec=round(time.perf_counter() - t, 3))
    if c == 'open':
        fd = {r: a for r, a in enumerate(f) if a >= 0}
        out['C2_replay'] = replay(norm, R, menu, fd) is not None
        if job['planted_f'] is not None:
            out['C2_equals_planted_on_visited'] = all(job['planted_f'][r] == a for r, a in fd.items())
    else:
        t = time.perf_counter()
        cp, fp, n2 = check_C2phys(norm, R, menu, dom)
        out.update(C2p=cp, C2p_nodes=n2, C2p_sec=round(time.perf_counter() - t, 3))
        if cp == 'open':
            out['C2p_replay'] = replay(norm, R, menu, fp) is not None
    return out


if __name__ == '__main__':
    D, H = seeded_deck()
    jobs, banklog = partA.build(D, H, nbank=64)
    json.dump(banklog, open('out/banks64.json', 'w'))
    fresh = [j for j in jobs if j['bank'] >= 32]
    dev = [j for j in jobs if j['bank'] < 32]
    print('fresh', len(fresh), 'dev', len(dev), flush=True)
    t0 = time.time()
    res = {'fresh': [], 'dev': []}
    with Pool(2) as pool:
        for name, js in (('fresh', fresh), ('dev', dev)):
            for i, r in enumerate(pool.imap(run_job2, js, chunksize=1)):
                res[name].append(r)
                if i % 32 == 31:
                    print(name, i + 1, round(time.time() - t0, 1), flush=True)
            json.dump(res, open('out/partA2.json', 'w'), indent=0)
    print('done', round(time.time() - t0, 1))
