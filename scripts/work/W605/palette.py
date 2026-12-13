"""Bounds independent of the assignment of names to plaintext ranks."""
import json, time
from trial import A, MENU, OUT, books, eyes, replay, save


def tails(counts):
    result = []
    for size in (30,53):
        mass = sum(sorted(counts,reverse=True)[size:])
        assert mass==sum(max(0,sum(c>=h for c in counts)-size) for h in range(1,max(counts)+1))
        result.append(mass)
    return [sum(c>0 for c in counts),*result]


def counts(m,y):
    # Push partitions of starting slots.
    word,d,s,h = m
    slots = range(len(word))
    bins = [[0]*83 for i in slots]
    parts = {i:[i] for i in slots}
    suffix = [0]*83
    for t,v in enumerate(y):
        after = {}
        for i,starts in parts.items():
            x = (v-t-s*(ord(word[::d][i])-64))%83
            if len(parts)==1:
                suffix[x] += 1
            for start in starts:
                bins[start][x] += 1
            j = (i+1+(x if h=='x' else v))%len(word)
            after.setdefault(j,[]).extend(starts)
        parts = after
    # Pull future counts back to the start.
    back = [[0]*83 for i in slots]
    table = replay.transitions(m)
    for t in reversed(range(len(y))):
        before = []
        for row in table[t%83]:
            x,j = row[y[t]]
            b = back[j].copy()
            b[x] += 1
            before.append(b)
        back = before
    assert back==bins
    low = list(map(min,zip(*bins)))
    assert all(a<=b for a,b in zip(suffix,low))
    return bins[0],suffix,low,list(map(min,zip(*map(tails,bins))))


def main():
    start = time.perf_counter()
    actual = json.loads((OUT/'actual.json').read_text())
    times = json.loads((OUT/'sync.json').read_text())['eyes']
    packet = eyes()[2]
    plants = [[A.index(c) for c in texts[0][:135]] for lang,texts in books()]
    out = []
    for j,m in enumerate(MENU):
        for x in plants+[list(range(83))]:
            c = counts(m,replay.forward(m,x))[0]
            assert c==[x.count(i) for i in range(83)]
            assert tails(c)[1:]==([0,0] if len(x)==135 else [53,30])
        rows = [counts(m,y) for y in packet]
        for b,(baseline,fixed,lo,relaxed) in enumerate(rows):
            assert baseline==[actual[j][2][b].count(c) for c in A]
            assert sum(fixed)==len(packet[b])-(times[j][b][0] or len(packet[b]))
        summaries = [tails(list(map(sum,zip(*col)))) for col in list(zip(*rows))[:3]]
        local = [r[3] for r in rows]
        summaries.append([max(r[0] for r in local),*map(sum,list(zip(*local))[1:])])
        print(j,summaries)
        out.append([summaries,local])
    save('palette.json',out)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
