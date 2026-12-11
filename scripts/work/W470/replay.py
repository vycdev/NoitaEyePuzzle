"""Independent top-seven census, by attainable minimum count and excess budget."""
from screen import OUT, load, graphs, rng, Counter, time, json
from frequency import tape_pair, rank
from matching import solve


def count_top(rows, edges):
    freq = Counter(sum(rows,[]))
    pooled = {e:sum(freq[x] for x in e) for e in edges}
    count = 0
    for t in sorted(set(pooled.values()),reverse=True):
        high = {x for x in freq if freq[x]>t}
        # Every two high labels need at least one higher-ranked token.
        # Pairing two high labels is the only way to save one such token.
        if len(high)>12:
            break
        if len(high)-len(solve([e for e in edges if high.issuperset(e)]))>6:
            continue
        candidates = [e for e in edges if pooled[e]>=t]
        if len(solve(candidates))<7:
            continue
        # Work in descending order so that the last edge must have sum t.
        candidates.sort(key=pooled.get,reverse=True)

        def extend(start, used, chosen, higher):
            nonlocal count
            need = 7-len(chosen)
            if higher>6 or higher+(len(high-used)+1)//2>6:
                return
            if need==0:
                if pooled[chosen[-1]]==t and higher+len(high-used)<=6:
                    assert rank(rows,chosen)[0]<=7
                    count += 1
                return
            for i in range(start,len(candidates)-need+1):
                e = candidates[i]
                if used.isdisjoint(e):
                    extend(i+1,used.union(e),chosen+[e],higher+int(pooled[e]>t))
        extend(0,set(),[],0)
    return count


def main():
    start = time.monotonic()
    bodies,labels = load()
    cases = []
    for i in range(399):
        _,alt,fair,pairs,_ = tape_pair(bodies,labels,3,rng('sensitivity',i))
        record = []
        for packet in [alt,fair]:
            rows = [r[24:] for r in packet]
            edges = graphs(rows,labels)['strict']
            record.extend([count_top(rows,edges),int(set(pairs)<=set(edges) and rank(rows,pairs)[0]<=7)])
        cases.append(record)
    result = dict(cases=cases,seconds=time.monotonic()-start)
    print(Counter(tuple(r) for r in cases).most_common(10),result['seconds'])
    (OUT/'replay.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
