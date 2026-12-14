"""Driver for two complete free-clock decision procedures. No witnesses on disk."""
from collections import Counter
import json
from itertools import product
import subprocess
import time
import model as m
from screen import packets
from free_controls import enumerate_free
from practice import plant, texts

BIN = m.ROOT/'generated/work_W786/clocks'


class Pair:
    def __init__(self, binary=BIN, limit=400):
        self.proc = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, bufsize=1)
        print(limit, file=self.proc.stdin)

    def test(self, ys, j, late, pool, d=-1):
        packet = [len(pool), j, late, len(ys), d, *pool]
        for y in ys:
            packet.extend([len(y), *y])
        print(*packet, file=self.proc.stdin)
        line = self.proc.stdout.readline().strip().split()
        assert len(line)==6, line
        self.spent = list(map(float, line[4:]))
        return list(map(int, line[:4]))

    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait() == 0


def qualification(pair):
    stats = Counter()
    for size in (1, 2):
        for i in range(120):
            g = m.rng('complete-tiny', size, i)
            pool = g.sample(list(range(size))*3, 3*size)
            j = g.randint(1,2)
            ys = [[g.randrange(3*size+1) for _ in range(7)] for p in range(4)]
            if i%2:
                xs = [[g.randrange(size) for _ in range(7)] for p in range(4)]
                ys, _, _ = plant(g, xs, j, [g.choice(m.w.PERMS) for _ in range(7)], pool, False)
            any_ok = False
            for d in range(3*size):
                ok = enumerate_free(ys, j, pool, d)
                assert pair.test(ys, j, 0, pool, d)[0] == ok
                stats['tiny_ok' if ok else 'tiny_no'] += 1
                any_ok |= ok
            assert pair.test(ys, j, 0, pool)[0] == any_ok
            stats['tiny_any'] += 1
    wires, decks = m.inputs()
    for lang, book in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('complete-full', lang, i)
            st = m.w.start_of(rule)
            pool = m.layout(0 if name=='D9' else 1+i%2, (i//2)%2, (i//3)%2, 'W')[0]
            sig = [g.choice(m.w.PERMS) for _ in range(160)]
            xs = texts(g, book, wires, st)
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            m.check(ys, j, sig, pool, 'group', tags, d)
            for late in [0, 25-st]:
                row = pair.test(ys, j, late, pool, d)
                assert row[0] == 1, (lang, i, late, row, pair.spent)
                stats[lang+'/yes'] += 1
    return stats


def run(pair, name, wires, decks):
    cache = set()
    traces = {}
    counts = Counter()
    eyes = {}
    for stop, rule, mix, stride, j, direction in m.menus():
        bn = m.STOPS[stop][0]
        if (bn, rule) not in traces:
            traces[bn, rule] = m.read(decks[bn], wires, rule)
        ys = traces[bn, rule]
        pool = m.layout(stop, mix, stride, direction)[0]
        ident = (bn, rule, pool, j)
        if ident in cache:
            continue
        cache.add(ident)
        for arm, late in [('full', 0), ('late', 25-m.w.start_of(rule))]:
            key = '/'.join(map(str, (arm, stop, rule[1], mix, stride, j)))
            if ys is None:
                counts[arm+'/barred'] += 1
                continue
            row = pair.test(ys, j, late, pool)
            status = {-1:'unknown',0:'no',1:'yes'}[row[0]]
            counts[arm+'/'+status] += 1
            if row[1] > 1:
                counts[arm+'/split'] += 1
            counts[arm+'/imply'] += row[2]
            counts[arm+'/explicit'] += row[3]
            if name == 'eyes':
                eyes[key] = row
    assert len(cache)==360
    return counts, eyes


def main():
    before = time.process_time()
    pair = Pair()
    try:
        stats = dict(controls=qualification(pair), controls_native=pair.spent, packets={})
        print(stats, flush=True)
        for name, wires, decks in packets(*m.inputs()):
            counts, eyes = run(pair, name, wires, decks)
            stats['packets'][name] = counts
            stats.update(native=pair.spent, driver_cpu=time.process_time()-before)
            print(name, counts, pair.spent, flush=True)
            if eyes:
                (m.OUT/'complete_cells.json').write_text(json.dumps(eyes, separators=(',',':'))+'\n')
            (m.OUT/'complete.json').write_text(json.dumps(stats, indent=1)+'\n')
    finally:
        pair.close()


if __name__ == '__main__':
    main()
