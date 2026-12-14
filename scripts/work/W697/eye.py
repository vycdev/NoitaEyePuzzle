"""W697 eye run: decode all nine bodies under every bank (poro arithmetic), frames c1 and c3, plus the
random-cursor null (descriptive). Renders every prefix >= 20 and every complete panel."""
import json, os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w697lib as L

t0 = time.time()
msgs = L.messages()
D, _ = L.deal('poro', True)
banks = json.load(open(os.path.join(L.HERE, 'banks.json')))
rows = []
render = []
for key, bl in banks.items():
    mode, v = key.split('|')
    if mode != 'poro':
        continue
    for b in bl:
        if b.get('capped'):
            rows.append(dict(variant=v, A=b['A'], mixed=b['mixed'], kind=b['kind'], status='UNKNOWN_cap'))
            continue
        for start in (1, 3):
            pref = []; full = 0
            for k, msg in enumerate(msgs):
                ct = msg[start:]
                o1, ok1 = L.decode_phys(D, b['read'], b['qs'], ct)
                o2, ok2 = L.decode_inv(D, b['read'], b['qs'], ct)
                assert o1 == o2 and ok1 == ok2
                # independent forward check of the decoded prefix
                assert L.encode(D, b['read'], b['qs'], o1) == ct[:len(o1)]
                pref.append(len(o1)); full += ok1
                if ok1 or len(o1) >= 20:
                    for book in L.BOOKS[b['A']]:
                        render.append(dict(variant=v, A=b['A'], mixed=b['mixed'], kind=b['kind'], start=start,
                                           panel=L.LABELS[k], complete=ok1, book=repr(book),
                                           text=''.join(book[a] for a in o1)))
            # first-letter / short prefixes rendered for the record (space last), E1 only
            o, _ = L.decode_phys(D, b['read'], b['qs'], msgs[0][start:])
            rows.append(dict(variant=v, A=b['A'], mixed=b['mixed'], kind=b['kind'], start='c%d' % start,
                             prefixes=pref, complete_panels=full, max_prefix=max(pref),
                             E1_prefix_space_last=''.join(L.BOOKS[b['A']][0][a] for a in o)))
print('eye rows', len(rows), 'render', len(render), time.time() - t0)

# null: V1 constructor (poro) from 200 random cursors, same decoding; descriptive only
rng = random.Random(697)
null = []
for t in range(200):
    cur = rng.randrange(1, L.P)
    bl = L.build_banks('poro', 'V1_all', start_state=cur)
    best = 0; tot = 0; n = 0; capped = 0
    for b in bl:
        if b.get('capped'):
            capped += 1; continue
        for start in (1, 3):
            for msg in msgs:
                o, ok = L.decode_phys(D, b['read'], b['qs'], msg[start:])
                best = max(best, len(o)); tot += len(o); n += 1
    null.append(dict(cursor=cur, max_prefix=best, mean_prefix=tot / n, capped=capped))
print('null done', time.time() - t0)

main = [r for r in rows if r['variant'] != 'V0_none_control' and 'max_prefix' in r]
ctrl = [r for r in rows if r['variant'] == 'V0_none_control' and 'max_prefix' in r]
summ = dict(
    settings_primary=len(main), message_trials_primary=9 * len(main),
    settings_control=len(ctrl), message_trials_control=9 * len(ctrl),
    complete_panels_primary=sum(r['complete_panels'] for r in main),
    complete_panels_control=sum(r['complete_panels'] for r in ctrl),
    max_prefix_primary=max(r['max_prefix'] for r in main),
    max_prefix_control=max(r['max_prefix'] for r in ctrl),
    mean_prefix_primary=sum(sum(r['prefixes']) for r in main) / (9 * len(main)),
    caps=sum(1 for r in rows if r.get('status') == 'UNKNOWN_cap'),
    prefix_histogram_primary={},
    by_variant={},
    null_max_prefix_distribution={},
    null_mean_prefix=sum(x['mean_prefix'] for x in null) / len(null),
    null_capped_banks=sum(x['capped'] for x in null),
    rendered=len(render),
    seconds=round(time.time() - t0, 1))
for r in main:
    for x in r['prefixes']:
        summ['prefix_histogram_primary'][x] = summ['prefix_histogram_primary'].get(x, 0) + 1
summ['prefix_histogram_primary'] = dict(sorted(summ['prefix_histogram_primary'].items()))
for v in L.VARIANTS:
    rv = [r for r in rows if r['variant'] == v and 'max_prefix' in r]
    summ['by_variant'][v] = dict(settings=len(rv), max_prefix=max(r['max_prefix'] for r in rv),
                                 mean=round(sum(sum(r['prefixes']) for r in rv) / (9 * len(rv)), 3),
                                 complete=sum(r['complete_panels'] for r in rv))
for x in null:
    summ['null_max_prefix_distribution'][x['max_prefix']] = summ['null_max_prefix_distribution'].get(x['max_prefix'], 0) + 1
summ['null_max_prefix_distribution'] = dict(sorted(summ['null_max_prefix_distribution'].items()))
mp = summ['max_prefix_primary']
summ['null_fraction_with_max_ge_eye'] = (1 + sum(x['max_prefix'] >= mp for x in null)) / (1 + len(null))
json.dump(dict(summary=summ, rows=rows), open(os.path.join(L.HERE, 'eye.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
json.dump(render, open(os.path.join(L.HERE, 'render.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
json.dump(null, open(os.path.join(L.HERE, 'null.json'), 'w'))
print(json.dumps(summ, indent=1, ensure_ascii=False))
