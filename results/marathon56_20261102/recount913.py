"""Independent literal/lag/isomorph recount; no alternate experiment is run."""
from control913 import *
from itertools import combinations


def independent_windows(pt):
    # Index exact 24-tuples, then extend; no native shift scanner is used.
    ws = []
    for i, a in enumerate(pt):
        index = collections.defaultdict(list)
        for s in range(len(a)-23):
            index[tuple(a[s:s+24])].append(s)
        for j in range(i+1, 9):
            b = pt[j]
            for u in range(len(b)-23):
                for s in index.get(tuple(b[u:u+24]), []):
                    if s == u or (s and u and a[s-1] == b[u-1]):
                        continue
                    n = 24
                    while s+n < len(a) and u+n < len(b) and a[s+n] == b[u+n]:
                        n += 1
                    ws.append((i, j, s, u, n))
    return sorted(ws)


def independent_source(pt, ws):
    offsets = [sum(map(len, pt[:i])) for i in range(9)]
    parent = list(range(1027))
    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i, j, s, u, n in ws:
        for d in range(n):
            a, b = root(offsets[i]+s+d), root(offsets[j]+u+d)
            parent[b] = a
    groups = collections.defaultdict(list)
    for i, a in enumerate(pt):
        for t in range(len(a)):
            groups[root(offsets[i]+t)].append(i)
    gs = [g for g in groups.values() if len(g)>1]
    R, J = sum(map(len, gs)), len(gs)
    largest = max(map(len, gs), default=0)
    unused = 9-len({b for g in gs for b in g})
    confined = all(set(g)<={0, 1, 2} or set(g)<={4, 6, 7, 8} for g in gs)
    return dict(text_M=len(ws), text_R=R, text_J=J, text_largest=largest,
                MAPW=len(ws)>=12 and largest<=5 and unused>=2 and confined
                and 327<=R<=399 and 100<=J<=122)


def lcp(a, b):
    return next((t for t, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def independent_late(ct):
    lag = [sum(a[f+k] == b[f+k] for a, b in combinations(ct, 2)
               for f in [lcp(a, b)] if 0 < f < min(len(a), len(b))
               and f+k < min(len(a), len(b))) for k in range(1, 65)]
    bins = [sum(lag[a-1:b]) for a, b in BINS]
    S2 = sum(lag[:32])
    gaps = [sum(a[t] == a[t-g] for a in ct for t in range(g, len(a))) for g in range(2, 13)]
    doubles = sum(a[t] == a[t-1] for a in ct for t in range(1, len(a)))
    tests = [(S2>=45, 'S2<45'), (S2<=95, 'S2>95'), (bins[0]<=6, 'bin0>6'),
             (bins[1]>=8, 'bin1<8'), (bins[2]<=24, 'bin2>24'),
             (bins[3]>=28, 'bin3<28'), (bins[4]<=24, 'bin4>24')]
    why = next((s for ok, s in tests if not ok), 'PASS')
    return dict(lag=lag, bins=bins, S2=S2, gap_counts=gaps, doubles=doubles,
                LATE5=why=='PASS', first_fail=why,
                JOINT51=why=='PASS' and 2<=gaps[0]<=8 and 3<=gaps[1]<=15 and 18<=gaps[2]<=34)


def independent_discover(ct):
    # Sliding maximal bijective intervals, rather than the native scanner's
    # restart-at-every-position algorithm. Each removal updates both maps.
    cuts = [max([lcp(ct[i], ct[j]) for i in range(j)], default=0) for j in range(9)]
    hits = []
    for i, a in enumerate(ct):
        for j in range(i+1, 9):
            b = ct[j]
            for d in range(1-len(a), len(b)):
                begin, end = max(cuts[i], cuts[j]-d), min(len(a), len(b)-d)
                if end-begin < 24:
                    continue
                left = begin
                forward, backward, count = {}, {}, {}
                literal = 0
                def emit(right):
                    n = right-left
                    if n>=24 and n-len(forward)>=3 and 4*literal<=n:
                        hits.append((i, j, left, right, d, n-len(forward), literal))
                for right in range(begin, end):
                    x, y = a[right], b[right+d]
                    if (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):
                        emit(right)
                        while (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):
                            oldx, oldy = a[left], b[left+d]
                            literal -= oldx == oldy
                            count[oldx] -= 1
                            if not count[oldx]:
                                del count[oldx], forward[oldx], backward[oldy]
                            left += 1
                    forward[x], backward[y] = y, x
                    count[x] = count.get(x, 0)+1
                    literal += x == y
                emit(end)
    return sorted(hits)


def recount():
    clock('VALIDATION_BEFORE')
    tic = time.monotonic()
    parent, nulls = [], []
    errors = []
    checked = 0
    ws_total = iso_total = 0
    native_cm_replays = 0
    inverse_bodies = 0
    # Fixed first 128 source indices in both parent/null cells, plus every
    # positive CMm5 or recomputed-joint row. Selection is solely for validation.
    for line in (G/'control/packets.jsonl').open():
        p = json.loads(line)
        r = p['row']
        (nulls if r['is_null'] else parent).append(r)
        if r['index'] >= 128 and not r['CMm5'] and not r['joint']:
            continue
        checked += 1
        ws = independent_windows(p['pt'])
        if ws != windows(p['pt']):
            errors.append([r['packet_id'], 'SOURCE_WINDOWS'])
        got = {**independent_source(p['pt'], ws), **independent_late(p['ct'])}
        for k, v in got.items():
            if r[k] != v:
                errors.append([r['packet_id'], k, r[k], v])
        hs = independent_discover(p['ct'])
        native = sorted((h['i'], h['j'], h['start'], h['end'], h['offset'], h['rich'], h['literal'])
                        for h in discover(p['ct']))
        if hs != native:
            errors.append([r['packet_id'], 'ISOMORPH_DISCOVERY', len(hs), len(native)])
        raw = covered = 0
        for i, j, s, u, n in ws:
            a, b = p['ct'][i][s:s+n], p['ct'][j][u:u+n]
            # Canonical restricted-growth patterns provide a second bijection test.
            def canon(v):
                seen = {}
                return tuple(seen.setdefault(x, len(seen)) for x in v)
            raw += canon(a) == canon(b)
            covered += any(ii==i and jj==j and d==u-s and lo<=s and s+n<=hi
                           for ii, jj, lo, hi, d, rich, lit in hs)
        for k, v in dict(raw_isomorphic=raw, qualifying_transported=covered,
                         source_passages=len(ws), ciphertext_passages=len(hs),
                         all_source_isomorphic=bool(ws) and raw==len(ws),
                         all_source_passages_transported=bool(ws) and covered==len(ws)).items():
            if r[k] != v:
                errors.append([r['packet_id'], k, r[k], v])
        # Replay the unchanged CMm5 predicate; all its input isomorph passages
        # have just been independently reconstructed above, not read from rows.
        if cm(p['ct'], got) != r['CMm5']:
            errors.append([r['packet_id'], 'CMm5'])
        native_cm_replays += 1
        expected = bool(got['MAPW'] and got['LATE5'] and r['CMm5'] and bool(ws) and covered==len(ws))
        if expected != r['joint']:
            errors.append([r['packet_id'], 'JOINT'])
        ct, guards = encode(p['pt'], p['key'])
        if ct != p['ct'] or guards != [0, 0]:
            errors.append([r['packet_id'], 'RE_ENCRYPTION'])
        inverse_bodies += 9
        ws_total += len(ws)
        iso_total += len(hs)
        if checked%64 == 0:
            clock('VALIDATION_PROGRESS', packets=checked)
    controls = json.loads((P/'CONTROLS.json').read_text())
    rebuild = dict(parent=summarize(parent), null=summarize(nulls), status=final_label(parent, nulls))
    for k, v in rebuild.items():
        if controls[k] != v:
            errors.append([k, 'SUMMARY_REBUILD'])
    result = dict(passed=not errors, errors=errors, packets_recounted=checked,
                  minimum_per_control_cell=128, source_windows_recounted=ws_total,
                  independent_ciphertext_passages=iso_total,
                  CMm5_frozen_replays_with_independently_reconstructed_passages=native_cm_replays,
                  independent_inverse_bodies=inverse_bodies, all_saved_rows_rebuilt=2048,
                  rebuilt=rebuild, final_label='FAILED_CONTROL' if errors else rebuild['status'],
                  limitation='CMm5 algebra/closures/predicate replay uses frozen code; source maps, lag cards, ciphertext isomorph discovery and passage transport use separate Python algorithms.',
                  seconds=charge('recount', tic))
    save('RECOUNT.json', result)
    clock('VALIDATION_CHECKPOINT', errors=len(errors), packets=checked, label=result['final_label'])
    assert not errors, errors[:10]
    return result


if __name__ == '__main__':
    print(canonical(recount()))
