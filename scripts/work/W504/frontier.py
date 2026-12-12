"""All-width carrier bounds. The Eye replay only compares pairs of raw spans."""
from screen import *
from controls import EulerReference,ProtectionReplay,trail_support
from itertools import groupby

MODES = ('full','residual','mixed')


def suffixes(rows,mask):
    for i,row in enumerate(rows):
        limit = len(row)
        for s in range(limit-1,23,-1):
            if s in mask[i]:
                limit = s
            yield i,s,limit-s,code(row[s:])


def frontier(rows,mask,modes,detail=False):
    # A branch with fewer than 4 panels cannot grow back to 4.
    floor = 2 if detail else 4
    best = {mode:{k:(-1,0) for k in range(floor,10)} for mode in modes}
    examples = {mode:{} for mode in modes}
    fixed = {mode:{w:(-1,0) for w in W} for mode in modes}
    active = [list(suffixes(rows,mask))]
    w = 0
    while active:
        w += 1
        child = []
        for parent in active:
            split = defaultdict(list)
            for x in parent:
                if len(x[3])>=w:
                    split[x[3][w-1]].append(x)
            for g in split.values():
                n = len({x[0] for x in g})
                if n<floor:
                    continue
                child.append(g)
                shape = g[0][3][:w]
                val = (w-1-max(shape),w)
                for mode in modes:
                    hits = g
                    if mode=='mixed' and not any(x[2]>=w for x in g):
                        continue
                    if mode=='residual':
                        hits = [x for x in g if x[2]>=w]
                        n = len({x[0] for x in hits})
                    else:
                        n = len({x[0] for x in g})
                    if not detail:
                        if n>=4 and val>best[mode][4]:
                            best[mode][4]=val
                        continue
                    if n>=4 and w in W:
                        r,c = fixed[mode][w]
                        if r<=val[0]:
                            fixed[mode][w]=(val[0],1+(c if r==val[0] else 0))
                    for k in range(2,n+1):
                        old = best[mode][k]
                        if val>old or (val==old and shape<examples[mode][k][0]):
                            best[mode][k]=val
                            examples[mode][k]=(shape,[(i,s) for i,s,_,_ in hits])
        active = child
    return best,examples,fixed


def direct(rows,masks):
    # Raw pair extensions including self-pairs, then connected components
    # at each width. No first-occurrence or previous-distance comparisons.
    starts = [(i,s) for i,row in enumerate(rows) for s in range(24,len(row))]
    events = defaultdict(list)
    for (i,s),(j,t) in combinations(starts,2):
        f,g = {},{}
        for a,b in zip(rows[i][s:],rows[j][t:]):
            if f.setdefault(a,b)!=b or g.setdefault(b,a)!=a:
                break
        else:
            events[min(len(rows[i])-s,len(rows[j])-t)].append(((i,s),(j,t)))
            continue
        # The number of distinct bindings is not the extension length.
        w = 0
        while rows[i][s+w] in f and f[rows[i][s+w]]==rows[j][t+w] and g[rows[j][t+w]]==rows[i][s+w]:
            w+=1
        events[w].append(((i,s),(j,t)))
    parent = {x:x for x in starts}

    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x

    best = {m:{k:(-1,0) for k in range(2,10)} for m in MODES}
    primary = json.loads((OUT/'screen.json').read_text())['eye']
    for w in range(max(len(row)-24 for row in rows),0,-1):
        for a,b in events[w]:
            parent[find(a)] = find(b)
        classes = defaultdict(list)
        for i,s in starts:
            if len(rows[i])-s>=w:
                classes[find((i,s))].append((i,s))
        winners = {m:[] for m in MODES[:2]}
        for hits in classes.values():
            i,s = hits[0]
            block = rows[i][s:s+w]
            reps = sum(v in block[:j] for j,v in enumerate(block))
            clean = [(p,t) for p,t in hits if not any(j in masks[1][p] for j in range(t,t+w))]
            for mode,group in zip(MODES,(hits,clean,hits if clean else [])):
                panels = len(set(p for p,t in group))
                for k in range(2,panels+1):
                    best[mode][k] = max(best[mode][k],(reps,w))
                if mode!='mixed' and group and w in W and reps>=5:
                    labels = sorted(set(block),key=block.index)
                    key = [labels.index(v) for v in block]
                    count = max(k for k in range(len(group)+1) if any(
                        all(p!=q or abs(t-u)>=w for (p,t),(q,u) in combinations(sub,2))
                        for sub in combinations(group,k)))
                    winners[mode].append((-panels,-count,key,group))
        if w in W:
            for h,m in enumerate(MODES[:2]):
                a,b,key,hits = min(winners[m],default=(0,0,[],[]))
                rec = primary[3*h+W.index(w)]
                assert [-a,-b]==rec['score'] and key==rec['shape']
                assert [f'{PANELS[i]}@{s}' for i,s in hits]==list(rec['legs'])
    return best,sum(map(len,events.values()))


def main():
    start = time.perf_counter()
    rows,atlas,masks = inputs()
    best,examples,fixed = frontier(rows,masks[1],MODES,True)
    check,n = direct(rows,masks)
    assert best==check
    for length in range(1,11):
        for bits in range(1<<length):
            hits = [(0,i) for i in range(length) if bits>>i&1]
            for w in range(1,6):
                assert score(hits,w)==dp(hits,w)
    result = dict(pair_checks=n,best=best,fixed=fixed,examples={},null={})
    for mode in MODES:
        result['examples'][mode]={}
        for k,(shape,hits) in examples[mode].items():
            rec = describe(rows,atlas,masks[int(mode=='residual')],(score(hits,len(shape)),shape,hits,{}),len(shape),0)
            result['examples'][mode][k]={x:rec[x] for x in ('shape','legs','pairs') if x!='pairs' or k<=4}
    print(best,fixed,flush=True)
    for h,arm in enumerate(ARMS):
        modes = ('full',) if h==0 else ('residual','mixed')
        ref = EulerReference(rows,masks[h],support=True)
        audit = ProtectionReplay(rows,atlas if h else {})
        result[arm+'_support'] = ref.inventory
        for law in ('','-Euler'):
            hist = {m:Counter() for m in modes}
            movement = []
            for k in range(999):
                r = rng(arm+law,k)
                if law:
                    x = tuple(map(bytes,ref.draw(r)))
                    audit.verify(x)
                else:
                    x = draw(rows,masks[h],r)
                movement.append(sum(a!=b for row,z in zip(rows,x) for a,b in zip(row,z)))
                vals = frontier(x,masks[1],modes)[0]
                for m in modes:
                    hist[m][vals[m][4]]+=1
            for m,c in hist.items():
                p = (1+sum(v for key,v in c.items() if key>=best[m][4]))/1000
                result['null'][m+law] = dict(p=p,hist={str(k):v for k,v in sorted(c.items())},
                    moved=[min(movement),sum(movement)/999,max(movement)])
                print(m+law,p,flush=True)
    for row,q in zip(result['null'].values(),holm([v['p'] for v in result['null'].values()])):
        row['holm']=q
    result['seconds']=time.perf_counter()-start
    (OUT/'frontier.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result['seconds'])


if __name__=='__main__':
    main()
