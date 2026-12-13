"""Small standalone W615 check, standard library and derived CSV only."""
import csv
from collections import Counter

panels = {k: [] for k in 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()}
for row in csv.DictReader(open('data/derived/trigrams.csv')):
    k = row['message'][0].upper() + row['message'][-1]
    if int(row['index']) >= 2:
        panels[k].append(int(row['digits_base5'], 5))

# A predicts the second IS at B positions 0/1, 31/30 or 30/31.
tracks = [x[j:j+43] for x in panels.values() for j in range(len(x)-42)]
tracks += [panels['E'+k][:11]+panels['W'+k][-32:] for k in '1234']
assert len(tracks) == 644
for y in tracks:
    for i, j in [(0, 1), (31, 30), (30, 31)]:
        assert (y[4], y[5]) != (y[11+i], y[11+j])

# Remove every untested slot, keep ties only. A fixed sequence of rank
# requests embeds iff its greedy leftmost scan succeeds. While a letter is
# unknown let it consume any one cell. This can only make the scan easier.
words = 'IS NO LONGER EXACTLY LIKE WHAT IS BELOW'.split()
chosen = [2,3,4,5,6,8,14,15,17,20,24,28,29,30]
letters = ''.join(words)
chunks = []
i = 0
for word in words:
    chunks.append(list(range(i,i+len(word))))
    i += len(word)


def fits(t, y):
    order = [v for v, _ in Counter(t).most_common()]
    occurrences = Counter(y)
    def visit(known):
        start = 0
        for v in t:
            if v in known:
                try:
                    start = y.index(known[v], start)
                except ValueError:
                    return False
            start += 1
            if start > len(y):
                return False
        if len(known) == len(order):
            return True
        v = order[len(known)]
        return any(visit({**known, v:z}) for z,n in occurrences.items() if n>=t.count(v))
    return visit({})


for route in (range(32), reversed(range(32)), sum(chunks[::-1], [])):
    pattern = ''.join(letters[j] for j in route if j in chosen)
    assert fits(pattern, list(pattern))
    assert not any(fits(pattern, y) for y in panels.values())
    print(pattern, 'excluded in all nine payloads')
print('Second IS fails in all', len(tracks)*3, 'primary trials')
