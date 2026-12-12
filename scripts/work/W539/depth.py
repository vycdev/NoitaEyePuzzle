"""Transfer the no-triple proof to larger decks by bounding pile depth."""
from screen import OUT, eyes, it, json, time


def bound(selection):
    # First bit marks the anchor itself. Every disjoint selected triple
    # requires a B. The minimum B count is attained with F run endpoints.
    return sum(selection)-1-sum(len(list(seg))//3 for active,seg in
                                it.groupby(selection) if active)


def dp(selection):
    values = {'F':0}
    for selected in selection[1:]:
        nxt = {}
        for prefix,total in values.items():
            for side in 'FB':
                word = prefix+side
                if word in ('FFF','BBB'):
                    continue
                score = total+int(selected and side=='F')
                nxt[word[-2:]] = max(nxt.get(word[-2:],-1),score)
        values = nxt
    return max(values.values())


def tiny():
    count = 0
    for n in range(1,11):
        legal = ['F'+''.join(v) for v in it.product('FB',repeat=n-1)]
        legal = [w for w in legal if 'FFF' not in w and 'BBB' not in w]
        for bits in it.product((0,1),repeat=n-1):
            selected = (1,)+bits
            brute = max(sum(b for b,s in zip(bits,w[1:]) if s=='F') for w in legal)
            assert brute==bound(selected)==dp(selected)
            count += 1
    return count


def panel_bounds(x,prefix):
    trial = json.loads((OUT/(prefix+'runs0.json')).read_text())
    replay = json.loads((OUT/(prefix+'runs1.json')).read_text())
    assert trial['counts']==replay['counts']
    if not trial['stop']:
        return None
    l,r = trial['counts'][trial['stop']-1][:2]
    witnesses = []
    for i,row in enumerate(x):
        last = {}
        for t in range(l,min(len(row),r+2)):
            g = row[t]
            if g in last:
                a = last[g]
                active = set(last.values())
                selected = [j in active for j in range(a,t)]
                depth = bound(selected)
                assert depth==dp(selected)
                witnesses.append([depth,i,a,t])
            last[g] = t
    return dict(insertion_slice=[l,r+1],returns=len(witnesses),maximum=max(witnesses))


if __name__=='__main__':
    start = time.perf_counter()
    cases = tiny()
    x = eyes()
    data = [panel_bounds(x,p) for p in ('','suffix_')]
    print(cases,data)
    (OUT/'depth.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
                                tiny=cases,data=data))+'\n')
