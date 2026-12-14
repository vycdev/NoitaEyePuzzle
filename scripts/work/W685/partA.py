"""Part A: synthetic filter. Banks from the continuing seeded stream, paired fixed/changing plants,
checkers R1 (relaxed), C (consistency), C' (independent physical)."""
import json, random, sys, time
from multiprocessing import Pool
from w685lib import (Gen, seeded_deck, make_bank, domains, normalize_text, alphabet, encrypt,
                     check_C, check_Cphys, check_R1_panel, replay, BODY_LENS)

CELLS = [('F5', 27, 'EN'), ('F5', 30, 'FI'), ('QC', 27, 'EN'), ('QC', 30, 'FI')]
NBANK = 32
OFFSET = 20000


def build(D, H, nbank=NBANK):
    texts = {'EN': normalize_text('kal_en.txt', 'EN'), 'FI': normalize_text('kal_fi.txt', 'FI')}
    jobs, banklog = [], []
    for ci, (kind, A, lang) in enumerate(CELLS):
        g = Gen(H)
        alpha = alphabet(lang)
        assert len(alpha) == A
        rejected = 0
        b = 0
        while b < nbank:
            bank = make_bank(g, A, kind)
            dom = domains(bank['readers'], bank['menu'], True)
            if any(not dom[r] for r in bank['readers']):
                rejected += 1
                banklog.append(dict(cell=ci, kind=kind, A=A, status='rejected', start=bank['start'],
                                    end=bank['end'], draws=bank['draws']))
                continue
            text = texts[lang][OFFSET + 1027 * b: OFFSET + 1027 * (b + 1)]
            assert len(text) == 1027
            bodies, pos = [], 0
            for L in BODY_LENS:
                bodies.append([alpha.index(ch) for ch in text[pos:pos + L]])
                pos += L
            rng = random.Random(685000 + 1000 * ci + b)
            fixed = {r: rng.choice(dom[r]) for r in bank['readers']}
            pf = [encrypt(D, bank['readers'], bank['menu'], body, lambda r: fixed[r]) for body in bodies]
            pc = [encrypt(D, bank['readers'], bank['menu'], body, lambda r: rng.choice(dom[r])) for body in bodies]
            # did the changing plant ever actually use two different actions for one reader?
            seen = {}
            changed = 0
            for (cards, acts), body in zip(pc, bodies):
                for a, act in zip(body, acts):
                    r = bank['readers'][a]
                    if r in seen and seen[r] != act:
                        changed += 1
                    seen.setdefault(r, act)
            entry = dict(cell=ci, kind=kind, A=A, lang=lang, bank=b, status='accepted', start=bank['start'],
                         end=bank['end'], draws=bank['draws'], readers=bank['readers'],
                         dom_sizes=[len(dom[r]) for r in bank['readers']],
                         text_offset=OFFSET + 1027 * b, changed_visits=changed)
            if kind == 'QC':
                entry.update(Q=bank['Q'], cuts=bank['cuts'])
            else:
                entry.update(menu=bank['menu'])
            banklog.append(entry)
            for plant, panels in (('fixed', pf), ('changing', pc)):
                cards = [c for c, _ in panels]
                # checker input: only D, reader set, menu, restriction, ciphertexts
                jobs.append(dict(cell=ci, bank=b, plant=plant, D=D, R=sorted(bank['readers']),
                                 menu=bank['menu'], cards=cards, planted_f=fixed if plant == 'fixed' else None))
            b += 1
        banklog.append(dict(cell=ci, summary=True, accepted=nbank, rejected=rejected, end_state=g.s, draws=g.draws))
    return jobs, banklog


def run_job(job):
    D = job['D']
    R, menu = job['R'], job['menu']
    dom = domains(R, menu, True)
    norm = [[D.index(c) for c in w] for w in job['cards']]
    out = dict(cell=job['cell'], bank=job['bank'], plant=job['plant'])
    t = time.perf_counter()
    r1 = [check_R1_panel(w, R, menu, dom) for w in norm]
    out['R1'] = [s for s, _ in r1]
    out['R1_nodes'] = sum(n for _, n in r1)
    out['R1_sec'] = round(time.perf_counter() - t, 3)
    t = time.perf_counter()
    c, f, nodes = check_C(norm, R, menu, dom)
    out.update(C=c, C_nodes=nodes, C_sec=round(time.perf_counter() - t, 3))
    if c == 'open':
        fd = {r: a for r, a in enumerate(f) if a >= 0}
        out['C_replay'] = replay(norm, R, menu, fd) is not None
        if job['planted_f'] is not None:
            pf = job['planted_f']
            out['C_equals_planted_on_visited'] = all(pf[r] == a for r, a in fd.items())
    if c != 'open':
        t = time.perf_counter()
        cp, fp, nodes2 = check_Cphys(norm, R, menu, dom)
        out.update(Cp=cp, Cp_nodes=nodes2, Cp_sec=round(time.perf_counter() - t, 3))
        if cp == 'open':
            out['Cp_replay'] = replay(norm, R, menu, fp) is not None
    return out


if __name__ == '__main__':
    D, H = seeded_deck()
    jobs, banklog = build(D, H)
    json.dump(banklog, open('out/banks.json', 'w'))
    print('jobs', len(jobs), 'rejected', [x['rejected'] for x in banklog if x.get('summary')], flush=True)
    t0 = time.time()
    with Pool(2) as pool:
        res = []
        for i, r in enumerate(pool.imap(run_job, jobs, chunksize=1)):
            res.append(r)
            if i % 16 == 15:
                print(i + 1, round(time.time() - t0, 1), flush=True)
    json.dump(res, open('out/partA.json', 'w'), indent=0)
    print('done', round(time.time() - t0, 1))
