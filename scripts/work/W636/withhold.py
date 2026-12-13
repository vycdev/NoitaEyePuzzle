"""Last-exit reconstruction using only the other local observations."""
from collections import Counter
from itertools import chain
from time import perf_counter

from ambiguity import assemblies, maximal
from overlap import direct
from run636 import lists, eyes, planted, save
from wheels import graph


def trials(packet,t,plant=False):
    for x,rows in enumerate(lists(packet,t)):
        for p,row in enumerate(rows):
            if len(row)<2:
                continue
            training = rows[:]
            training[p] = row[:-1]
            labels = sorted(set(chain.from_iterable(training)))
            target = row[-1]
            d = len(labels)
            k = direct(training)
            if plant:
                assert k==d
            options = []
            for y in labels:
                extension = training[:]
                extension[p] = training[p]+[y]
                if k==d:
                    fits = not graph(extension)
                else:
                    fits = direct(extension)==k
                if fits:
                    options.append(y)
            assert options
            if not plant:
                words = assemblies(maximal(training),k,float('inf'))
                candidates = set()
                for w in words:
                    long = w*(len(row)//k+2)
                    for i in range(k):
                        if long[i:i+len(row)-1]==bytes(row[:-1]):
                            candidates.add(long[i+len(row)-1])
                assert sorted(candidates)==options
            if target not in labels:
                category = 'novel'
            elif target not in options:
                category = 'miss'
                assert not plant
            elif len(options)==1:
                category = 'forced'
            else:
                category = 'ambiguous'
            yield dict(source=x,panel=p,target=target,category=category,
                       support=d,minimum=k,options=options)


def main():
    start = perf_counter()
    for t in (0,1):
        controls = [Counter(r['category'] for r in trials(planted(i),t,True)) for i in range(24)]
        print(t,'plant',sum(controls,Counter()),perf_counter()-start)
        data = list(trials(eyes(),t))
        print(t,Counter(r['category'] for r in data),
              Counter(r['category'] for r in data if len(r['options'])==1),
              [(r['source'],r['panel']) for r in data if r['category']=='forced'])
        save('withhold'+str(t),dict(data=data,controls=controls))
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
