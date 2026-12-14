"""Sharp group-wise bounds on palettes contained in translated intervals."""
from math import gcd
from time import process_time, monotonic
from itertools import combinations
import json
import traces as T
from difference import bits


def length(m, vals):
    s = sorted(set(vals))
    return m+1-max(b-a for a,b in zip(s,s[1:]+[s[0]+m]))


def translations(m, vals):
    # All choices of left endpoint, no assumption that one input is at zero.
    return 1+min(max((x-j) % m for x in vals) for j in range(m))


def control():
    cases = 0
    for m in range(2, 11):
        for size in range(1, m+1):
            for vals in combinations(range(m), size):
                assert length(m,vals) == translations(m,vals)
                cases += 1
    assert length(82,[81,0,1]) == 3
    return cases


def scan(m, seq, check):
    sizes = [27,30,37] if m==82 else [13,15,18]
    by_u = {}
    for u in range(1,m//2+1):
        if gcd(m,u)!=1:
            continue
        widths = {k:length(m,[z*u % m for z in v]) for k,v in seq.items()}
        assert widths == {k:translations(m,[-z*u % m for z in v]) for k,v in check.items()}
        first = max(widths, key=widths.get)
        by_u[u] = [widths[first], *first]+[x for size in sizes for x in (
            sum(w>size for w in widths.values()),
            len({t for (_,t),w in widths.items() if w>size}))]
    summary = [min(v[j] for v in by_u.values()) for j in (0,3,4,5,6,7,8)]
    return dict(minima=summary, per_multiplier=by_u)


def check_palettes(seq, check):
    # Work directly in Z82. Translation d can absorb the affine intercept.
    families = 0
    aliases = set()
    eligible = 0
    failures = {}
    for n in range(2,38):
        for typ in ('id','spread'):
            C = T.L.colmap(typ, n)
            for u in range(1,82):
                if gcd(u,82)!=1:
                    continue
                families += 1
                col = [(u*c)%82 for c in C]
                # Canonicalize over translations.
                fingerprint = min(bits((x-a)%82 for x in col) for a in col)
                aliases.add(fingerprint)
                if fingerprint not in failures:
                    shifts = [bits((z-x)%82 for x in col) for z in range(82)]
                    for key in sorted(seq, key=lambda k:-len(seq[k])):
                        domain = T.ALL
                        for z in seq[key]:
                            domain &= shifts[z]
                        if domain == 0:
                            failures[fingerprint] = key
                            break
                    else:
                        failures[fingerprint] = None
                key = failures[fingerprint]
                if key is not None:
                    # Second proof for each individual multiplier, including aliases.
                    cols = set(col)
                    assert not any(all((z-d)%82 in cols for z in check[key]) for d in range(82))
                else:
                    eligible += 1
    return dict(settings=families, translation_classes=len(aliases), passed=eligible)


def replay_primary(wires):
    s = json.loads((T.OUT/'screen.json').read_text())
    f = json.loads((T.OUT/'first_invalid_wire.json').read_text())
    n, failed = 0, []
    for key, row in f.items():
        name, frame, o, lang, typ, word = key.split('/')
        B, stop = T.STARTS[name]
        deck = T.decks()[B]
        st = int(frame[1])
        masks = T.L.rows(stop,max(map(len,wires))-st)
        alphabet = T.L.ALPHA[lang]
        order = list(dict.fromkeys(x for x in word+alphabet if x in alphabet))
        for p,w in enumerate(wires):
            prev = 5 if st==3 else deck[0]
            for i,y in enumerate(w[st:]):
                key_d = ord(word[deck.index(prev)%len(word)])+ord(word[i%len(word)])
                a = [v for v in deck if v!=prev]
                options = set()
                for j in range(len(order)):
                    code = j if typ=='id' else 82*j//len(order)
                    z = (code+key_d)%82
                    r = masks[i][z] if o=='W' else masks[i].index(z)
                    options.add(a[r])
                if y not in options:
                    assert row[p] == i+st
                    failed.append(i)
                    break
                prev = y
            else:
                assert row[p] is None
            n += 1
    return dict(panels=n, prefixes={i:failed.count(i) for i in sorted(set(failed))},
                covered=sum(len(item['empty_groups']) for item in s['cells'].values()))


def main():
    begin, wall = process_time(), monotonic()
    report = dict(tiny=control())
    wires = T.inputs()
    report['literal_replay'] = replay_primary(wires)
    for conf in T.configs():
        ev, back = T.trace(conf,wires)
        primary = {(g,v-83+conf[1]):sorted(set(z for p,z in group))
                   for (g,v),group in T.grouped(ev).items()}
        seq = {key:z for key,z in primary.items() if len(z)>1}
        check = {}
        for panel in reversed(back):
            for t, (g,z) in enumerate(panel,conf[1]):
                check.setdefault((g,t),set()).add(z)
        check = {k:v for k,v in check.items() if len(v)>1}
        r = {m:scan(m,seq,check) for m in (82,41)}
        r['explicit'] = check_palettes(seq,check)
        report[T.label(conf)] = r
        print(T.label(conf), r[82]['minima'], r[41]['minima'], r['explicit'])
    report.update(cpu=process_time()-begin,wall=monotonic()-wall)
    print(report['literal_replay'],report['cpu'])
    T.save('spacing',report)


if __name__ == '__main__':
    main()
