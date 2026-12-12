"""Necessity of observed training tags and conditional controls."""
import random, time, json
from itertools import permutations, product, combinations
from collections import Counter
from bounds import partitions
from screen import score, eye, tags, ties, OUT, save


def shapes(g,k):
    direct = set()
    for parts in partitions(9):
        word = [next(j for j,p in enumerate(parts) if i in p) for i in range(9)]
        t = tags(word,k)
        if all((t[i]==t[j])==(g[i]==g[j]) for i,j in combinations(range(9),2)):
            direct.add(parts)
    # Construct one legal letter at a time from the cycle of its glyphs.
    def generate(left):
        if not left:
            yield ()
            return
        a = min(left)
        for size in range(1,len(left)+1):
            for others in combinations(sorted(left-{a}),size-1):
                group = (a,)+others
                seq = [g[i] for i in group]
                if len(set(seq[:k]))!=min(k,size) or seq[k:]!=seq[:-k]:
                    continue
                if set(seq).intersection(g[i] for i in left-set(group)):
                    continue
                for rest in generate(left-set(group)):
                    yield (group,)+rest
    assert direct==set(generate(set(range(9))))
    return sorted(direct)


def capacity(g,k):
    hist = Counter()
    floor = Counter()
    forced = sorted(i-28 for i in range(28,37) if g[i] in g[:28])
    pats = shapes(g,k)
    for parts in pats:
        word = [next(j for j,p in enumerate(parts) if i in p) for i in range(9)]
        floor[sum(len(p) for p in parts if len(p)>=k)] += 1
        for counts in product(*(range(1+max(0,k-len(p))) for p in parts)):
            mid = list(range(10,29))
            free = set(range(19))
            for a,z in [(0,10),(3,16)]:
                for j in [*range(a,a+k),z]:
                    mid[j] = mid[a]
                    free.remove(j)
            for letter,n in enumerate(counts):
                for _ in range(n):
                    mid[free.pop()] = letter
            s = word+mid+word
            row = score(bytes(s),g,k)
            assert not row['prefix_errors'] and row['forecast']>=6
            # A known position requires one of the first m+b occurrences
            # congruent to its own ordinal modulo k.
            bound = []
            for p,b in zip(parts,counts):
                n = len(p)+b
                bound.extend(i for j,i in enumerate(p) if (n+j)%k<n)
            assert sorted(bound)==row['potential']
            hist[len(bound)] += 1
    return dict(first_shapes=len(pats),exhausted=floor,forecasts=hist,glyph_overlap=forced)


def multiset(freq):
    if not any(freq.values()):
        yield ()
    for w in freq:
        if freq[w]:
            freq[w] -= 1
            for tail in multiset(freq):
                yield (w,)+tail
            freq[w] += 1


def conditional(g):
    out = []
    for row in json.loads((OUT/'screen.json').read_text())['detail']:
        w,*middle,_ = row['text'].split()
        orders = set(permutations(middle))
        alt = list(multiset(Counter(middle)))
        assert len(orders)==len(alt) and orders==set(alt)
        rows = [score(w+''.join(m)+w,g,row['k']) for m in orders]
        out.append(dict(word=w,k=row['k'],orders=len(rows),
                        errors=Counter(x['errors'] for x in rows),
                        trained=sum(not x['prefix_errors'] for x in rows),
                        exact=sum(not x['errors'] for x in rows),
                        maximum=max((x['forecast'] for x in rows if not x['errors']),default=0)))
    return out


def stress():
    rand = random.Random(522)
    checks = Counter()
    for k,target,trial in product([2,3],range(11),range(32)):
        if target==10:
            w = 'A'*(k+1)+'BCDEFGH'[:8-k]
            middle = 'J'*19
            expected = k+1
        else:
            w = 'ABCDEFGHI'
            order = rand.sample(w,target)
            middle = (''.join(order)*(k-1)).ljust(19,'J')
            expected = target
        s = w+middle+w
        pool = list(range(83))
        rand.shuffle(pool)
        chart = {c:[pool.pop() for _ in range(k)] for c in sorted(set(s))}
        stream = []
        for c in s:
            stream.append(chart[c][0])
            chart[c].append(chart[c].pop(0))
        row = score(s,stream,k)
        assert not row['errors'] and row['forecast']==expected
        assert sum(c in stream[:28] for c in stream[28:])==expected
        if not target:
            assert not set(stream[28:]).intersection(stream[:9])
        checks['exact'] += 1
        if expected:
            idx = next(i for i in range(28,37) if stream[i] in stream[:28])
            bad = stream.copy()
            bad[idx] = pool.pop()
            test = score(s,bad,k)
            assert test['errors'] and test['forecast']==expected
            checks['wrong_known'] += 1
        if expected<9:
            idx = next(i for i in range(28,37) if stream[i] not in stream[:28])
            bad = stream.copy()
            bad[idx] = stream[0]
            test = score(s,bad,k)
            assert test['errors'] and test['forecast']==expected
            checks['wrong_new'] += 1
    return checks


if __name__ == '__main__':
    start = time.monotonic()
    g = eye()
    out = dict(capacity=[capacity(g,k) for k in (2,3)],conditional=conditional(g),stress=stress())
    out['seconds'] = time.monotonic()-start
    print(out)
    save('forecast.json',out)
