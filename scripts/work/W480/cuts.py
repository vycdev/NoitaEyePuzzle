"""Follow-up 4. Orientation-specific local obstructions for reversed strips and general merges."""
from order import test, permutations, OUT, perf_counter, json, np
from screen import read, trie, windows
from itertools import product


def lex_witness(values,cut):
    words = [np.base_repr(x,5).zfill(3) for x in values]
    out = []
    for order in permutations(range(3)):
        edges = {}
        for i,j in product(range(len(words)),repeat=2):
            if i>=j or (cut is not None and i<cut<=j):
                continue
            k = next(k for k in order if words[i][k]!=words[j][k])
            edges.setdefault((k,words[i][k],words[j][k]),(i,j))
        found = []
        for width in range(2,6):
            for chain in permutations('01234',width):
                for k in range(3):
                    path = [(k,a,b) for a,b in zip(chain,chain[1:]+chain[:1])]
                    if all(edge in edges for edge in path):
                        found = [k,''.join(chain),[edges[edge] for edge in path]]
                        break
                if found:
                    break
            if found:
                break
        out.append(found)
    return out


def checks(a,b,mode):
    result = []
    seq = a+b if mode=='free' else [x for pair in zip(a,b) for x in pair]
    for o in (0,1):
        cut = sum(u==o for _,u in a) if mode=='free' else None
        values = [v for v,u in seq if u==o]
        r = test(values,cut)
        r['cycles'] = lex_witness(values,cut)
        assert [not c for c in r['cycles']]==[n>0 for n in r['lex']]
        result.append(r)
    return result


def main():
    start = perf_counter()
    good = [(x,x//2%2) for x in range(24)]
    for a,b in [(good[::2],good[1::2]),(good[::2],good[1::2][::-1]),
                (good[:12],good[12:])]:
        if a==good[::2]:
            if b[0][0]>b[1][0]:
                b = b[::-1]
            assert all(r['lex'][0] for r in checks(a,b,'alternate'))
        assert all(r['lex'][0] for r in checks(a,b,'free'))
    t = read()
    result = {}
    seen = set()
    for key,rows in windows(t,trie(t)):
        if key[0]!='F':
            continue
        for label,w in rows.items():
            pair = tuple(sorted(label.split('-')))
            if len(set(w))<24 or pair in seen:
                continue
            seen.add(pair)
            for s in (1,-1):
                a,b = w[::2],w[1::2][::s]
                for mode in ('free','AB','BA'):
                    r = checks(b,a,mode) if mode=='BA' else checks(a,b,mode)
                    print(label,s,mode,[(u['compatible'],u['lex'],u['core']) for u in r])
                    result[f'{label}.{s}.{mode}'] = r
                    if mode=='free':
                        assert any(all(u['cycles']) for u in r)
    (OUT/'cuts.json').write_text(json.dumps(result)+'\n')
    print(perf_counter()-start)


if __name__=='__main__':
    main()
