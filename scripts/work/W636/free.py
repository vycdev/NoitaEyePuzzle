"""One wheel per source after trimming shared material and rephasing at gaps."""
from collections import Counter
from itertools import groupby
from time import perf_counter
from run636 import eyes, lists, analyze, save, summary
from matched import masks
from overlap import direct
from cliques import certify
from wheels import graph


def main():
    start = perf_counter()
    packet = eyes()
    for arm,blocked in [('suffix',[set(range(24))]*9),('free',masks())]:
        runs = []
        for p,(panel,skip) in enumerate(zip(packet,blocked)):
            for keep,indices in groupby(range(len(panel)),lambda i:i not in skip):
                positions = list(indices)
                if keep:
                    runs.append((p,positions[0],positions[-1]+1))
        spans = [packet[p][a:b] for p,a,b in runs]
        answers = analyze(spans,0)
        lower = 0
        for x,rows in enumerate(lists(spans,0)):
            entry = answers[x]
            assert direct(rows)==entry['minimum']
            assert not graph(rows) or graph(rows+[[y] for y in range(83) if x!=y])
            # Independently scan the original unsplit packet by position.
            for j,(p,a,b) in enumerate(runs):
                assert rows[j] == [packet[p][i+1] for i in range(len(packet[p])-1)
                                   if a<=i<b-1 and packet[p][i]==x
                                   and not blocked[p].intersection((i,i+1))]
            lower += sum(len(certify(rows,y,n)['clique']) for y,n in Counter(entry['word']).items())
        print(arm,len(spans),sum(map(len,spans)),summary(answers),lower)
        for x,r in enumerate(answers):
            if r['extra']:
                print(x,r['obstruction'],r['extra'])
        save(arm,dict(runs=runs,answers=answers,lower=lower))
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
