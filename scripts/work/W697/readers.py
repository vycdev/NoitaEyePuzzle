"""Where the first body cards' D-slots fall in the reader shuffle (readers = first A entries), and the
rendered longest prefixes (>= 4 letters) of the eye run, both namings."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w697lib as L
msgs = L.messages(); D, _ = L.deal('poro', True)
out = {}
for name, cur in (('after singleton deal 1914101305', L.H83), ('after 82-draw deal 278659395', L.H82)):
    for low in (0, 1):
        sh = L.Stream(cur, 'poro').shuffle(L.I83, low)
        out['%s loop_to_%d' % (name, low)] = {'c1 card 66 at D slot 54: index in reader shuffle': sh.index(54),
                                              'c3 card 48 at D slot 49': sh.index(49),
                                              'c3 card 49 at D slot 6': sh.index(6), 'first30': sh[:30]}
print(json.dumps(out, indent=1))
banks = json.load(open(os.path.join(L.HERE, 'banks.json')))
lines = []
for key, bl in banks.items():
    mode, v = key.split('|')
    if mode != 'poro': continue
    for b in bl:
        for start in (1, 3):
            seen = set()
            for k, m in enumerate(msgs):
                o, ok = L.decode_phys(D, b['read'], b['qs'], m[start:])
                if len(o) >= 4 and tuple(o) not in seen:
                    seen.add(tuple(o))
                    lines.append('%s A=%d %s %s c%d %s len %d: %s' % (v, b['A'], 'mixed' if b['mixed'] else 'plain', b['kind'], start, L.LABELS[k], len(o),
                                 ' | '.join(repr(''.join(bk[a] for a in o)) for bk in L.BOOKS[b['A']])))
print('\n'.join(lines))
json.dump(dict(reader_index=out, prefixes_ge4=lines), open(os.path.join(L.HERE, 'readers.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
