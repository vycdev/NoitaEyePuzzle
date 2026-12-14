"""W729 calibration (frozen 12:20 UTC): cell A = W685 cell 3 (QC FI30, 30 cuts, safe) fresh banks 96..127,
plus matched cells M(m, flag) built from the same fresh banks' readers/Q with the first m cuts and the row's flag.
cert5 search (20 s) + vcert verification (30 s); early stop when a cell can no longer pass."""
import json, os, random, sys, time
from multiprocessing import Pool
import partA
from w685lib import seeded_deck, domains, encrypt, normalize_text, alphabet, BODY_LENS

CAP, VCAP = 20.0, 30.0
CELLS_ANY = [11, 12, 13, 14, 15, 17, 21, 22, 26, 27]
CELLS_SAFE = [11, 12, 13, 15, 17, 21, 22, 26, 27]


def job(j):
    from lib5 import run
    res = run(83, j['R'], j['menu'], bool(j['safe']), j['panels'], cap=CAP, vcap=VCAP)
    out = dict(cell=j['cell'], bank=j['bank'], plant=j['plant'])
    out.update({k: v for k, v in res.items() if k != 'f'})
    if res['status'] == 'open' and j['planted_f'] is not None:
        pf = {int(k): v for k, v in j['planted_f'].items()}
        out['equals_planted_on_visited'] = all(pf[r] == a for r, a in res['f'].items())
        out['visited_readers'] = len(res['f'])
    return out


def ok_fixed(r):
    return r['status'] == 'open' and r.get('replay') and r.get('legal')


def ok_changing(r):
    return r['status'] == 'closed' and r.get('verify') == 'verified'


def run_cell(name, jobs, log):
    t0 = time.time()
    res, ff, cf, decided = [], 0, 0, None
    pool = Pool(2)
    try:
        for r in pool.imap(job, jobs, chunksize=1):
            res.append(r)
            if r['plant'] == 'fixed' and not ok_fixed(r):
                ff += 1
            if r['plant'] == 'changing' and not ok_changing(r):
                cf += 1
            if ff >= 3 or cf >= 9:
                decided = 'fail (early stop after %d packets)' % len(res)
                break
    finally:
        pool.terminate(); pool.join()
    fixed = [r for r in res if r['plant'] == 'fixed']
    chg = [r for r in res if r['plant'] == 'changing']
    false_rej = sum(1 for r in fixed if r['status'] == 'closed' and r.get('verify') == 'verified')
    nf, nc = sum(ok_fixed(r) for r in fixed), sum(ok_changing(r) for r in chg)
    if decided is None:
        decided = 'pass' if (false_rej == 0 and nf >= 30 and nc >= 24 and len(fixed) == 32 and len(chg) == 32) else 'fail'
    summ = dict(cell=name, packets_run=len(res), fixed_run=len(fixed), fixed_found_replayed=nf,
                fixed_equal_planted=sum(1 for r in fixed if r.get('equals_planted_on_visited')),
                fixed_caps=sum(1 for r in fixed if r['status'] == 'cap'), false_rejections=false_rej,
                changing_run=len(chg), changing_verified=nc,
                changing_closed_verify_timeout=sum(1 for r in chg if r['status'] == 'closed' and r.get('verify') == 'timeout'),
                changing_caps=sum(1 for r in chg if r['status'] == 'cap'),
                changing_open=sum(1 for r in chg if r['status'] == 'open'),
                max_search_sec=max([r.get('sec', 0) for r in res] or [0]),
                max_verify_wall=max([r.get('verify_wall', 0) for r in res] or [0]),
                verdict=decided, seconds=round(time.time() - t0, 1))
    print(json.dumps(summ), flush=True)
    log.append(dict(summary=summ, packets=res))
    json.dump(log, open('out/calib5.json', 'w'), indent=0)
    return decided == 'pass'


if __name__ == '__main__':
    D, H = seeded_deck()
    t0 = time.time()
    jobs, banklog = partA.build(D, H, nbank=200)
    print('banks built', round(time.time() - t0, 1), flush=True)
    fresh = [b for b in banklog if b.get('cell') == 3 and b.get('status') == 'accepted' and b['bank'] >= 96]
    json.dump([dict(bank=b['bank'], start=b['start'], end=b['end'], draws=b['draws'], readers=b['readers'],
                    Q=b['Q'], cuts=b['cuts'], text_offset=b['text_offset']) for b in fresh if b['bank'] <= 160],
              open('out/banks5.json', 'w'))
    rej = [b for b in banklog if b.get('cell') == 3 and b.get('status') == 'rejected']
    print('cell 3 rejected banks overall', len(rej), flush=True)
    log = []
    verdicts = {}
    # cell A: exactly the queue's cell
    ja = []
    for j in jobs:
        if j['cell'] == 3 and 96 <= j['bank'] <= 127:
            D_ = j['D']
            ja.append(dict(cell='A', bank=j['bank'], plant=j['plant'], R=j['R'], menu=j['menu'], safe=1,
                           panels=[[D_.index(c) for c in w] for w in j['cards']],
                           planted_f={str(k): v for k, v in j['planted_f'].items()} if j['planted_f'] else None))
    ja.sort(key=lambda x: (x['bank'], x['plant'] != 'fixed'))
    assert len(ja) == 64
    verdicts['A'] = run_cell('A', ja, log)
    # matched cells
    fi = normalize_text('kal_fi.txt', 'FI')
    alpha = alphabet('FI')
    for flag, ms in ((0, CELLS_ANY), (1, CELLS_SAFE)):
        failed = False
        for m in ms:
            name = 'M%d%s' % (m, 'safe' if flag else 'any')
            if failed:
                verdicts[name] = False
                log.append(dict(summary=dict(cell=name, verdict='not run (smaller m failed)')))
                print(name, 'not run', flush=True)
                continue
            jm, used, examined = [], [], 0
            for b in fresh:
                if len(used) == 32:
                    break
                examined += 1
                Q, cuts, readers = b['Q'], b['cuts'][:m], b['readers']
                menu = [[Q[(j + k) % 83] for j in range(83)] for k in cuts]
                dom = domains(readers, menu, bool(flag))
                if any(not dom[r] for r in readers):
                    continue
                used.append(b['bank'])
                text = fi[20000 + 1027 * b['bank']: 20000 + 1027 * (b['bank'] + 1)]
                assert len(text) == 1027
                bodies, pos = [], 0
                for L in BODY_LENS:
                    bodies.append([alpha.index(ch) for ch in text[pos:pos + L]]); pos += L
                rng = random.Random(7290000 + 1000 * m + 500 * flag + b['bank'])
                fixed = {r: rng.choice(dom[r]) for r in readers}
                pf = [encrypt(D, readers, menu, body, lambda r: fixed[r])[0] for body in bodies]
                pc = [encrypt(D, readers, menu, body, lambda r: rng.choice(dom[r]))[0] for body in bodies]
                for plant, cards in (('fixed', pf), ('changing', pc)):
                    jm.append(dict(cell=name, bank=b['bank'], plant=plant, R=sorted(readers), menu=menu, safe=flag,
                                   panels=[[D.index(c) for c in w] for w in cards],
                                   planted_f={str(k): v for k, v in fixed.items()} if plant == 'fixed' else None))
            assert len(used) == 32, (name, len(used))
            print(name, 'banks', used[0], '..', used[-1], 'skipped', examined - 32, flush=True)
            ok = run_cell(name, jm, log)
            verdicts[name] = ok
            if not ok:
                failed = True
    json.dump(verdicts, open('out/calib5_verdicts.json', 'w'), indent=1)
    print(verdicts)
    print('done', round(time.time() - t0, 1))
