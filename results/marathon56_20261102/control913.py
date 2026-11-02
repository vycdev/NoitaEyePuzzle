"""Frozen RW_HEADER/I_ARC control with mandatory ciphertext map transport."""
from runtime913 import *
import copy
from source901 import build, null, normalize
from observe901 import source, observe, cm, windows, pack, Hit, NAT
from keys901 import key, encode

REFERENCE95 = [0.02254914907981826, 0.0295514366520679]
EVENTS = ['MAPW', 'LATE5', 'CMm5', 'JOINT51', 'legacy_joint',
          'cm_joint', 'all_source_isomorphic', 'all_source_passages_transported', 'joint']


def discover(ct):
    a, _ = pack(ct)
    hits = (Hit * 2000)()
    n = NAT.discover(a, hits, 2000)
    assert n >= 0, 'discovery cap'
    return [dict(i=h.i, j=h.j, start=h.s, end=h.t, offset=h.d,
                 length=h.n, rich=h.rich, literal=h.literal) for h in hits[:n]]


def isomorphic(a, b):
    forward, backward = {}, {}
    for x, y in zip(a, b):
        if (x in forward and forward[x] != y) or (y in backward and backward[y] != x):
            return False
        forward[x] = y
        backward[y] = x
    return len(a) == len(b)


def transport(pt, ct):
    ws = windows(pt)
    hs = discover(ct)
    raw = covered = 0
    failures = []
    for i, j, s, u, n in ws:
        iso = isomorphic(ct[i][s:s+n], ct[j][u:u+n])
        found = any(h['i'] == i and h['j'] == j and h['offset'] == u-s and
                    h['start'] <= s and s+n <= h['end'] for h in hs)
        raw += iso
        covered += found
        if not found:
            failures.append([i, j, s, u, n, iso])
    return dict(source_passages=len(ws), raw_isomorphic=raw,
                qualifying_transported=covered, ciphertext_passages=len(hs),
                all_source_isomorphic=bool(ws) and raw == len(ws),
                all_source_passages_transported=bool(ws) and covered == len(ws),
                failed_passages=failures)


def row(pt, ct, pid):
    r = observe(ct)
    r.update(source(pt))
    r.update(transport(pt, ct))
    r['CMm5'] = cm(ct, r)
    r['legacy_joint'] = bool(r['MAPW'] and r['LATE5'])
    r['cm_joint'] = bool(r['legacy_joint'] and r['CMm5'])
    r['joint'] = bool(r['cm_joint'] and r['all_source_passages_transported'])
    r.update(packet_id=pid, map_packet_id=pid, late_packet_id=pid)
    return r


def final_label(rows, nullrows, errors=()):
    if errors:
        return 'FAILED_CONTROL'
    k = sum(r['joint'] for r in rows)
    nk = sum(r['joint'] for r in nullrows)
    return 'PASS' if len(rows) == 1024 and REFERENCE95[0] <= k/1024 <= REFERENCE95[1] and nk <= 2 else 'FAILED_CONTROL'


def integrity(p):
    r = p['row']
    errors = []
    if not r['packet_id'] == r['map_packet_id'] == r['late_packet_id']:
        errors.append('CROSS_PACKET_JOINT')
    if r['bins'] != [sum(r['lag'][a-1:b]) for a, b in BINS]:
        errors.append('LAG_BIN')
    want = bool(r['MAPW'] and r['LATE5'] and r['CMm5'] and r['all_source_passages_transported'])
    if r['joint'] != want:
        errors.append('JOINT_FLAG')
    if r['doubles']:
        errors.append('ADJACENT_DOUBLE')
    return errors


def summarize(rs):
    n = len(rs)
    ev = {e: sum(bool(r[e]) for r in rs) for e in EVENTS}
    return dict(n=n, events=ev, joint_rate=ev['joint']/n,
                joint95=interval(ev['joint'], n), cm_joint95=interval(ev['cm_joint'], n),
                legacy_joint95=interval(ev['legacy_joint'], n),
                floor=floor(ev['MAPW'], n, 'I_ARC'),
                no_double_packets=sum(not r['doubles'] for r in rs),
                source_passages=sum(r['source_passages'] for r in rs),
                raw_isomorphic=sum(r['raw_isomorphic'] for r in rs),
                qualifying_transported=sum(r['qualifying_transported'] for r in rs))


def precheck():
    clock('STAGE0_PRECHECK_BEFORE')
    t = time.monotonic()
    pins = json.loads((P/'PINS.json').read_text())
    checks = []
    for x in pins['frozen_copies']:
        p = ROOT/x.get('copy', x.get('dependency'))
        checks.append(dict(path=str(p.relative_to(ROOT)), ok=sha(p) == x['sha256']))
    assert all(c['ok'] for c in checks)
    # 64 fresh full-size known-key round trips. encode verifies each body with
    # the independent inverse-location implementation from 907.
    import random
    n = 0
    for i in range(64):
        rng = random.Random(seed(f'913|precheck|plaintext|{i}'))
        pt = [[rng.randrange(27) for _ in range(l)] for l in L]
        k = key(f'913|precheck|key|{i}', 27, 'I_ARC')
        ct, guards = encode(pt, k)
        assert [len(x) for x in ct] == L and guards == [0, 0]
        n += 9
    r = dict(passed=True, hash_checks=checks, fresh_key_roundtrips=64,
             independent_inverse_bodies=n, seconds=charge('precheck', t))
    save('PRECHECK.json', r)
    clock('STAGE0_PRECHECK_CHECKPOINT')


def control():
    clock('STAGE0_CONTROL_BEFORE')
    t = time.monotonic()
    assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds() < 1200
    bkpath = ROOT/'data/reference_texts/newton_ms28_english_tablet.txt'
    assert sha(bkpath) == 'c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19'
    book = dict(label='U1', lang='en', words=normalize(bkpath.read_text(), 'en').split(), A=27)
    rows, nullrows = [], []
    fixture = None
    folder = G/'control'
    folder.mkdir(exist_ok=False)
    rejections = collections.Counter()
    null_attempts = 0
    with (folder/'packets.jsonl').open('w') as pf, (folder/'rows.jsonl').open('w') as rf:
        for i in range(1024):
            s = build(book, 'HDR_I', f'913|control|source|{i}')
            q, nr = null(s, book, f'913|control|null|{i}')
            rejections.update(s['rejections'])
            null_attempts += nr['attempts']
            assert windows(s['pt']) == windows(q)
            k = key(f'913|control|key|{i}', 27, 'I_ARC')
            for isnull, pt in [(False, s['pt']), (True, q)]:
                ct, guards = encode(pt, k)
                assert guards == [0, 0]
                pid = f'913|control|{i}|{isnull}'
                r = row(pt, ct, pid)
                r.update(index=i, is_null=isnull, machine='I_ARC')
                p = dict(pt=pt, ct=ct, key=k, row=r)
                if not isnull:
                    p.update(source=s, null_pt=q, null_receipt=nr)
                assert not integrity(p), integrity(p)
                (nullrows if isnull else rows).append(r)
                pf.write(canonical(p)+'\n')
                rf.write(canonical(r)+'\n')
                if fixture is None and not isnull:
                    fixture = p
            if i%128 == 127:
                clock('STAGE0_CONTROL_PROGRESS', packets=i+1)
    faults = {}
    for name in ['cross_packet_conjunction', 'wrong_joint_flag']:
        p = copy.deepcopy(fixture)
        if name == 'cross_packet_conjunction':
            p['row']['late_packet_id'] = 'different_packet'
        else:
            p['row']['joint'] = not p['row']['joint']
        errs = integrity(p)
        faults[name] = dict(errors=errs, final_label=final_label(rows, nullrows, errs))
        assert errs and faults[name]['final_label'] == 'FAILED_CONTROL'
    parent, pairednull = summarize(rows), summarize(nullrows)
    result = dict(status=final_label(rows, nullrows), parent=parent, null=pairednull,
                  reference903=dict(n=8192, joint=212, joint95=REFERENCE95, required_count=[24, 30]),
                  paired={e:paired([r[e] for r in rows], [r[e] for r in nullrows])
                          for e in ['joint', 'cm_joint', 'legacy_joint', 'CMm5']},
                  faults=faults, rejections=dict(rejections), null_attempts=null_attempts,
                  independent_inverse_bodies=18432, rows_path=str((folder/'rows.jsonl').relative_to(ROOT)),
                  packets_path=str((folder/'packets.jsonl').relative_to(ROOT)),
                  seconds=charge('control', t))
    save('CONTROLS.json', result)
    clock('STAGE0_CHECKPOINT', status=result['status'], joint=parent['events']['joint'],
          cm_joint=parent['events']['cm_joint'], legacy_joint=parent['events']['legacy_joint'])
    return result


if __name__ == '__main__':
    precheck()
    print(canonical(control()))
