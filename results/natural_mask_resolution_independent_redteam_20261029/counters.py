"""Step 321 independent first-divergence equality instruments; no historical code."""

def direct(a, b):
    n = min(len(a), len(b))
    eq = [a[i] == b[i] for i in range(n)]
    d = next((i for i, x in enumerate(eq) if not x), None)
    eligible = d is not None and d > 0
    mask_eligible = eligible and d + 24 < n
    mask = bool(mask_eligible and eq[d:d+25] == [False]*4 + [True]*4 + [False]*4 + [True]*13)
    runs = []
    if eligible:
        end = min(n, d+65)
        i = d+1
        while i < end:
            if not eq[i]:
                i += 1
                continue
            j = i+1
            while j < end and eq[j]:
                j += 1
            runs.append((i, j-i, j == end, 'body' if j == end and end == n else 'window' if j == end else None))
            i = j
        opportunities = end-(d+1)
    else:
        opportunities = 0
    return {'d':d, 'eligible':eligible, 'mask_eligible':bool(mask_eligible), 'mask':mask,
            'd24':d == 24, 'opportunities':opportunities, 'runs':runs,
            'any13':any(r[1]>=13 for r in runs), 'n4':sum(r[1]>=4 for r in runs),
            'n8':sum(r[1]>=8 for r in runs), 'equal':sum(r[1] for r in runs),
            'repeated_equal':sum(r[1] for r in runs if r[1]>=2),
            'lag_opportunities':[int(eligible and d+k<n) for k in range(1,65)],
            'lag_matches':[int(eligible and d+k<n and eq[d+k]) for k in range(1,65)]}

def stream(a, b):
    d = None; window = []; runs = []; active = None; n = min(len(a),len(b))
    for i, (x,y) in enumerate(zip(a,b)):
        same = x == y
        if d is None:
            if not same: d = i
            continue
        if d == 0 or i > d+64: continue
        window.append(same)
        if same and active is None: active = i
        if not same and active is not None:
            runs.append((active,i-active,False,None)); active=None
    if active is not None:
        end=min(n,d+65)
        runs.append((active,end-active,True,'body' if end == n else 'window'))
    eligible=d is not None and d>0
    me=eligible and n-d>=25
    # window excludes first mismatch; explicitly demand the remaining 24 bits.
    mask=bool(me and window[:24] == [False]*3+[True]*4+[False]*4+[True]*13)
    return {'d':d,'eligible':eligible,'mask_eligible':bool(me),'mask':mask,
            'd24':d==24,'opportunities':len(window),'runs':runs,
            'any13':any(size>=13 for _,size,_,_ in runs),
            'n4':sum(size>=4 for _,size,_,_ in runs),'n8':sum(size>=8 for _,size,_,_ in runs),
            'equal':sum(size for _,size,_,_ in runs),
            'repeated_equal':sum(size for _,size,_,_ in runs if size>=2),
            'lag_opportunities':[int(k<=len(window)) for k in range(1,65)],
            'lag_matches':[int(k<=len(window) and window[k-1]) for k in range(1,65)]}
