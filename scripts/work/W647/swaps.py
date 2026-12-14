"""Re-create selected packets and give legal exchange witnesses."""
import time
from trial import old, inputs, rng, departures, erase, save
from power647 import read


def connect(s,t,budget):
    w = list(s)
    trace = []
    visited = {tuple(w)}
    while w!=t:
        wrong = [i for i in range(len(s)) if w[i]!=t[i]]
        improve = [(i,j) for i in wrong for j in wrong if w[j]==t[i]]
        improve.sort(key=lambda pair:w[pair[0]]!=t[pair[1]])
        other = [(i,j) for i in wrong for j in range(1,len(s)-1) if w[i]!=w[j]]
        for i,j in improve+other:
            budget[0] += 1
            assert budget[0]<=10000
            w[i],w[j] = w[j],w[i]
            if tuple(w) not in visited and all(x!=y for x,y in zip(w,w[1:])):
                visited.add(tuple(w))
                trace.append((i,j))
                break
            w[i],w[j] = w[j],w[i]
        else:
            raise RuntimeError('no legal detour')
    return trace


def main():
    start = time.monotonic()
    _,draw,runs = inputs()
    records = []
    for case,row in enumerate(read('controls')['pos']):
        base = draw(rng('base',case))
        g = rng('pick',case)
        budget = [0]
        all_swaps = []
        for j,s in enumerate(base):
            sampler = old.EulerSampler(s)
            groups = {}
            bank = []
            for n in range(64):
                z = sampler.draw(g)
                assert sorted(zip(s,s[1:]))==sorted(zip(z,z[1:]))
                path = departures(z)
                assert path==erase(z)
                groups.setdefault(len(path),[]).append(n)
                bank.append(z)
            options = groups[min(groups)]
            idx = options[g.randrange(len(options))]
            assert row['choices'][j]==[idx,len(options),min(groups),max(groups)]
            t = bank[idx]
            assert departures(t)==row['paths'][j]
            swaps = connect(s,t,budget)
            w = list(s)
            for i,k in swaps:
                assert 0<i<len(s)-1 and 0<k<len(s)-1
                w[i],w[k] = w[k],w[i]
                assert all(w[a-1]!=w[a] for a in range(1,len(w)))
            assert w==t and w[0]==s[0] and w[-1]==s[-1]
            all_swaps.append(swaps)
        records.append(dict(attempts=budget[0],swaps=all_swaps))
    print(sum(len(s) for r in records for s in r['swaps']),max(r['attempts'] for r in records))
    save('swaps',dict(cases=records,seconds=time.monotonic()-start))


if __name__ == '__main__':
    main()
