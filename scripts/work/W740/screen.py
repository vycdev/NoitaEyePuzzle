"""Literal inversion and exact membership tests. No language model or key estimation."""
from collections import Counter
from hashlib import sha256
from core import (G, P, KEYWORDS, CODES, STOPS, LABELS, alphabet, Clock, variants,
                  check_deal, construct, save, traces)


def shifts(word, n, seed):
    result = []
    for t in range(n):
        inc = 0
        if seed:
            seed = G*seed%P
            inc = (81*seed+P//2)//P
        result.append((ord(word[t%len(word)])+inc)%82)
    return bytes(result)


def literals(rev, wire, use_z, initial, decoding):
    r = initial
    out = bytearray()
    for y,mapping in zip(wire,decoding):
        z = rev[r][y]
        j = mapping[z]
        if j==255:
            break
        out.append(j)
        r = z if use_z else y
    return bytes(out)


def forward_prefix(q, B, frame, body, use_z, initial, forward, text):
    # Physical deletion. Check every good event and prove that none of
    # the current keyed ranks can emit the first impossible glyph.
    prev = B[0] if len(frame)==1 else frame[-1]
    row = initial
    for t,j in enumerate(text):
        z = forward[t][j]
        y = q[row][z]
        slot = y+(y>=B.index(prev))
        prev = B[slot]
        assert prev == body[t]
        row = z if use_z else y
    t = len(text)
    if t<len(body):
        s = B.index(body[t])
        need = s-(s>B.index(prev))
        assert all(q[row][z]!=need for z in forward[t])


def maps(code, key):
    reverse,forward = [],[]
    for k in key:
        image = bytes((z+k)%82 for z in code)
        inv = bytearray([255]*82)
        for j,z in enumerate(image):
            inv[z]=j
        reverse.append(bytes(inv))
        forward.append(image)
    return reverse,forward


def literal_screen(banks, glyphs, streams):
    budget = Clock()
    decks = check_deal()
    length = max(map(len,glyphs))
    hist, panel_hist = Counter(), Counter()
    cells, full, record = {}, [], {}
    longest = -1
    count = 0
    digest = sha256()
    for (deck, start),ys in streams.items():
        menu = []
        B = decks[deck]
        # Independent addressing by direct powers for the second shift calculation.
        for seed in (0,)+STOPS[deck]:
            for word in KEYWORDS:
                k = shifts(word,length,seed)
                other = [(ord(word[t%len(word)])+round(81*(seed*pow(G,t+1,P)%P)/P))%82
                         for t in range(length)]
                assert list(k)==other
                for i,code in enumerate(CODES):
                    cell = f'{deck}/c{start}/{seed}/{LABELS[i]}'
                    cells.setdefault(cell,Counter())
                    menu.append((cell,word,i,*maps(code,k)))
        assert len({tuple(m[-1]) for m in menu})==len(menu)
        for idx,q,b in variants(banks):
            for use_z in [False,True]:
                for cell,word,i,decoder,forward in menu:
                    lengths = []
                    for panel,wire in enumerate(ys):
                        text = literals(b,wire,use_z,0,decoder)
                        msg = glyphs[panel]
                        forward_prefix(q,B,msg[:start],msg[start:],use_z,0,forward,text)
                        size = len(text)
                        if size>longest:
                            longest = size
                            record = [idx, use_z,cell,word,panel]
                        panel_hist[size]+=1
                        lengths.append(size)
                        if size==len(wire):
                            chars = alphabet(len(CODES[i]),word)
                            full.append([idx,use_z,cell,word,panel,''.join(chars[j] for j in text)])
                    digest.update(bytes(lengths))
                    hist[min(lengths)]+=1
                    cells[cell][min(lengths)]+=1
                    count+=1
                budget.check()
    assert count==167*8*5*2*8*4 and sum(panel_hist.values())==9*count
    out = dict(settings=count,panels=9*count,first_bad_t=hist,panel_first_bad_t=panel_hist,
               first_longest=record,complete=full,by_cell=cells,
               lengths_sha256=digest.hexdigest(),timing=budget.check())
    save('literal',out)
    print({k:v for k,v in out.items() if k!='by_cell'},flush=True)
    return full


def allowed(code, n):
    return [sum(1<<((z-x)%n) for x in code) for z in range(n)]


def columns(paths):
    return tuple(tuple(path[t] if t<len(path) else None for path in paths)
                 for t in range(max(map(len,paths))))


def decision(b, ys, use_z, masks, runs, all_initial=True, reset=0):
    """First bad clock per initial row. Runs reference panels 0 and 1 while active.

    Each layer merges exactly equal entering row tuples. Each tuple carries
    a bit for each initial row reaching it, even after a copy-only failure.
    After the last requested copy and all column failures we can stop.
    """
    n = len(b)
    length = len(ys)
    first = [[length]*n for _ in range(len(masks)+len(runs))]
    active = (1<<n)-1 if all_initial else 1<<reset
    pending = [active]*len(first)
    last = max((max(run) for run in runs),default=-1)
    groups = {(i,)*len(ys[0]):1<<i for i in range(n) if active>>i&1}
    visits = 0
    for t, col in enumerate(ys):
        if not any(pending[:len(masks)]) and (t>last or not any(pending[len(masks):])):
            break
        future = {}
        for rows,origin in groups.items():
            visits+=1
            z = tuple(b[r][y] if y is not None else None for r,y in zip(rows,col))
            live = [v for v in z if v is not None]
            for i,mask in enumerate(masks):
                todo = origin & pending[i]
                if not todo:
                    continue
                choices = mask[live[0]]
                for v in live[1:]:
                    choices &= mask[v]
                    if not choices:
                        pending[i] ^= todo
                        while todo:
                            bit = todo & -todo
                            first[i][bit.bit_length()-1]=t
                            todo -= bit
                        break
            for i,run in enumerate(runs,len(masks)):
                if t in run and z[0]!=z[1]:
                    todo = origin & pending[i]
                    pending[i] ^= todo
                    while todo:
                        bit = todo & -todo
                        first[i][bit.bit_length()-1]=t
                        todo -= bit
            key = z if use_z else col
            future[key] = future.get(key,0)|origin
        groups = future
    return first,visits


def forward_masks(n, codes):
    # For every k enumerate forward columns C(x)+k and their images in
    # the identity row. Re-index by y for every actual row below.
    masks = []
    for code in codes:
        data = [0]*n
        for k in range(n):
            for j in code:
                data[(j+k)%n] |= 1<<k
        masks.append(data)
    return masks


def verify(q, paths, use_z, codes, runs, expected):
    """Independent literal loop over all resets and clocks, without path merging.

    For a given y, legal shifts are precisely those in the precomputed
    forward output sets for that row. For z feedback locate y by linear scan.
    """
    n = len(q)
    forward = forward_masks(n,codes)
    tables = []
    for row in q:
        gates = [[0]*n for _ in codes]
        for z,y in enumerate(row):
            for i,mask in enumerate(forward):
                gates[i][y] = mask[z]
        tables.append(gates)
    L = max(map(len,paths))
    checks = [set() for _ in range(L)]
    for i,run in enumerate(runs,len(codes)):
        for t in run:
            checks[t].add(i)
    for init in range(n):
        rows = [init]*len(paths)
        remaining = list(range(len(codes)))
        want = [f[init] for f in expected]
        got = [L]*len(want)
        end = max((max(run) for run in runs),default=-1)
        for t in range(L):
            if not remaining and t>end:
                break
            for i in remaining[:]:
                common = (1<<n)-1
                for a,p in enumerate(paths):
                    if t<len(p):
                        common &= tables[rows[a]][i][p[t]]
                        if common==0:
                            got[i] = t
                            remaining.remove(i)
                            break
            if checks[t]:
                # Compare by pairing the two physical rows column by column.
                y0,y1 = paths[0][t],paths[1][t]
                equal = q[rows[1]][q[rows[0]].index(y0)]==y1
                if not equal:
                    for i in checks[t]:
                        got[i] = min(got[i], t)
            if t<end or remaining:
                for a,p in enumerate(paths):
                    if t<len(p):
                        y = p[t]
                        rows[a] = q[rows[a]].index(y) if use_z else y
        assert got==want,(got,want,init)


def universal(banks, streams, replay=False):
    budget = Clock()
    masks = [allowed(c,82) for c in CODES]
    digest = sha256()
    counts = {}
    aliases = Counter()
    total = visits = 0
    for (deck,start), paths in streams.items():
        ys = columns(paths)
        runs = [range(i-start,j-start+1) for i,j in [(29,32),(37,49)]]
        for use_z in [False,True]:
            cell = f'{deck}/c{start}/'+('z' if use_z else 'y')
            fields = LABELS+['R4','R13','both']+[label+'+both' for label in LABELS]
            hist = {name:Counter() for name in fields}
            for idx,q,b in variants(banks):
                first,w = decision(b,ys,use_z,masks,runs)
                if replay:
                    verify(q,paths,use_z,CODES,runs,first)
                visits+=w
                total+=82
                for row in first:
                    digest.update(bytes(row))
                both = list(map(min,*first[-2:]))
                measures = first+[both]+[list(map(min,row,both)) for row in first[:4]]
                for name,row in zip(fields,measures):
                    hist[name].update(('pass' if t==len(ys) else t+start) for t in row)
                aliases[cell]+=len(set(zip(*first)))
                budget.check()
            counts[cell]=hist
            print(cell,[(name,max((v for v in h if v!='pass'),default=None),h['pass'])
                        for name,h in hist.items()],budget.check(),flush=True)
    assert total==167*4*4*2*82
    out = dict(structural=total,settings=4*total,first_failure_c=counts,
               merged_visits=visits,distinct_failure_vectors_within_tables=aliases,
               failure_sha256=digest.hexdigest(),timing=budget.check())
    if replay:
        import json
        from core import OUT
        assert out['failure_sha256']==json.loads((OUT/'decision.json').read_text())['failure_sha256']
        out.pop('first_failure_c')
    save('independent' if replay else 'decision',out)
    print({k:v for k,v in out.items() if k!='first_failure_c'})


if __name__=='__main__':
    import sys
    mode, = sys.argv[1:]
    banks,_ = construct()
    glyphs,streams = traces()
    if mode=='literal':
        literal_screen(banks,glyphs,streams)
    else:
        from core import OUT
        import json
        assert mode in ('decision','independent')
        assert not json.loads((OUT/'literal.json').read_text())['complete']
        universal(banks,streams,mode=='independent')
