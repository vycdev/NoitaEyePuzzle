"""Both saturated and sparsely observed duplicate-slot plants."""
from collections import Counter
from time import perf_counter
from run636 import lists, save, prior, analyze, rng
from overlap import direct


def plant(arm,i):
    rand = rng(arm,i)
    if arm=='saturated':
        labels = rand.sample([x for x in range(83) if x!=66],3+i)
        hub = [labels[0]]*(1+i%6)+labels
        wheels = [hub if x==66 else [66] for x in range(83)]
    else:
        wheels = []
        for x in range(83):
            w = rand.sample([v for v in range(83) if v!=x],(3,5,8)[i%3])
            w.insert(rand.randrange(len(w)+1),w[0])
            wheels.append(w)
    packet = []
    for n in prior.LENGTHS:
        offsets = [rand.randrange(len(w)) for w in wheels]
        panel = [66]
        for j in range(1,n):
            x = panel[-1]
            w = wheels[x]
            panel.append(w[offsets[x]%len(w)])
            offsets[x] += 1
        packet.append(panel)
    return wheels,packet


def main():
    start = perf_counter()
    out = {}
    for arm in ('saturated','sparse'):
        data = []
        for i in range(12):
            wheels,packet = plant(arm,i)
            pair = []
            for t in (0,1):
                stats = Counter()
                for x,(rows,r) in enumerate(zip(lists(packet,t),analyze(packet,t))):
                    w = wheels[x]
                    assert direct(rows)==r['minimum']<=len(w)
                    if arm=='saturated' and x==66:
                        assert min(map(len,rows))>=2*len(w)
                        assert r['minimum']==len(w) and Counter(w)==Counter(r['word'])
                        assert bytes(r['word']) in bytes(w+w)
                    if r['exits']:
                        stats['active']+=1
                        stats['proved']+=int(r['extra']>0)
                        stats['full']+=int(r['minimum']==len(w))
                        stats['support_covered']+=int(r['support']==len(set(w)))
                pair.append(stats)
            data.append(pair)
        out[arm] = data
        for t in (0,1):
            print(arm,t,sum((v[t] for v in data),Counter()))
    save('duplicates',out)
    print(perf_counter()-start)


if __name__=='__main__':
    main()
