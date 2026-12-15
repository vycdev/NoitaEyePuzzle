"""W824. Run from repository root with python3 -B. No phase selection."""
from collections import Counter
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import signal
import sys
import time
import types

OLD = Path('scripts/work/W802')
HISTORY = Path('results/work/W802')
OUT = Path('results/work/W824')
P, G, SEED = 2147483647, 16807, 234899046
END, LO, BLOCK, WINDOW = P-1, 1518338048, 1 << 22, 1 << 18
MASK = (1 << 64)-1
DEN = [50918, 56134]


def module(name, changes=()):
    path = OLD/(name+'.py')
    src = path.read_text()
    for before, after in changes:
        assert src.count(before) == 1
        src = src.replace(before, after)
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(src, str(path), 'exec'), vars(mod))
    return mod


# Redirect the W777 loader's output and links. Keep W802's control
# permutations exactly, but use the W824 seed for all new draws.
c = module('common', [("'work/W802'", "'work/W824'"),
                      ("'work_W802'", "'work_W824'"), ('(802,)', '(824,)')])
run, phase, verify, effect = [module(m) for m in ('run', 'phase', 'verify', 'effect')]
assert c.OUT == OUT and c.TMP == Path('generated/work_W824').resolve()
assert (c.P, c.G, c.START, phase.PER, phase.SIZE) == (P, G, SEED, END, BLOCK)
assert __debug__ and sys.flags.dont_write_bytecode


def batch():
    import random
    for kind in ('body', 'deck'):
        for index in range(8):
            tag = kind + str(index)
            r = random.Random(random.Random('802/'+tag).getrandbits(64))
            if kind == 'body':
                perm = r.sample(range(83), 83)
                yield tag, [[a[0]] + [perm[g] for g in a[1:]] for a in c.W.EYES], c.BASE
            else:
                perm = r.sample(range(74), 74) + list(range(74, 83))
                yield tag, c.W.EYES, [[b[j] for j in perm] for b in c.BASE]


def state(i):
    return SEED*pow(G, i, P) % P


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs():
    pins = c.m.check_input()
    for p in [OLD/name for name in ('common.py', 'run.py', 'core.hpp', 'phase.py',
                                     'phase.cpp', 'effect.py', 'verify.py')] + [
            HISTORY/'orbit.json', HISTORY/'price.json',
            Path('scripts/work/W777/model.py'), Path('scripts/work/W735/w735lib.py')]:
        pins[str(p)] = sha(p)
    assert c.machine.load_trigrams() == c.machine.load_messages() == c.W.EYES
    assert all(not c.V.has_double(r) for r in c.W.EYES)
    assert [state(i) for i in (9,82,83)] == [1465118639,278659395,1914101305]
    assert all(c.machine.shuffle(i)[0] == b for i,b in zip([9,82,83], c.BASE+[c.BASE[1]]))
    assert {k: len(v[1]) for k,v in c.W.TEXT.items()} == {'EN':27, 'FI':30}
    assert math.gcd(SEED, P) == 1 and all(P % k for k in range(2,math.isqrt(P)+1))
    factors = []
    n = END
    for q in range(2,math.isqrt(END)+1):
        while n % q == 0:
            factors.append(q)
            n //= q
    if n > 1:
        factors.append(n)
    assert math.prod(factors) == END and state(END) == SEED
    assert all(state(END//q) != SEED for q in set(factors))
    return dict(inputs=pins, factors=factors, order=END, glyphs=sum(c.W.LENS))


def shape(rows, f):
    # Sorted adjacent prefix changes count the distinct observations per length.
    strings = sorted(bytes(r[f:f+48]) for r in rows)
    cuts = [next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),48)
            for a,b in zip(strings, strings[1:])]
    widths = [1+sum(k<=t for k in cuts) for t in range(48)]
    return dict(nodes=sum(widths), pairs=sum(a*b for a,b in combinations(widths,2)),
                widths=widths)


def literal(rows, base, s, j):
    # Apply the tail swaps directly to the cards, reversing the list for
    # inverse gather. No position map or sliding window is used here.
    f = 1+2*(j%2)
    decks = [list(base[j//4]) for _ in rows]
    if f == 3:
        for deck,row in zip(decks,rows):
            k = deck.index(row[2])
            deck[0],deck[k] = deck[k],deck[0]
    by_rank = [[] for _ in range(82)]
    for t in range(48):
        group = {}
        for deck,row in zip(decks,rows):
            slot = deck.index(row[f+t])
            if not slot:
                return -1
            key = bytes(row[f:f+t+1])
            assert group.setdefault(key,slot-1)==slot-1
            deck[slot],deck[0] = deck[0],deck[slot]
        for x in group.values():
            by_rank[x].append(t)
        if t==47:
            break
        swaps = []
        for i in range(81,0,-1):
            s = (s*16807) % 2147483647
            a,b = divmod(s*i,2147483647)
            swaps.append((i+1, 1+a+(2*b>2147483647)))
        if j & 2:
            swaps.reverse()
        for deck in decks:
            for a,b in swaps:
                deck[a],deck[b] = deck[b],deck[a]
    return sum(t!=u for times in by_rank for t,u in combinations(times,2))


def edges(pair, start, n, rows, base):
    for i in (start, start+n-1):
        s = state(i)
        one = pair.run(s,1,rows,base)
        assert [x[4] for x in one['stats']] == [literal(rows,base,s,j) for j in range(8)]


def validate(obj, n, rows, base):
    assert obj['den'] == [shape(rows,f)['pairs'] for f in (1,3)]
    assert len(obj['stats']) == 8 and len(obj['times'])==2 and min(obj['times'])>0
    assert all(not c.V.has_double(r[1:]) for r in rows)
    for j,(count,total,sq,check,mx,hits) in enumerate(obj['stats']):
        top = base[j//4][0]
        legal = j%2 or all(r[1]!=top for r in rows)
        if not legal:
            assert obj['stats'][j] == [0,0,0,0,-1,0]
            continue
        den = obj['den'][j%2]
        assert count==n and 0<=hits<=n and 0<=mx<=den
        assert (hits>0) == (50*mx>=den)
        assert mx<=total<=n*mx and mx*mx<=sq<=total*mx and total**2<=n*sq
        assert 0<check<=min(MASK,total*END)
    # First, last and middle in each internal chunk (all have >=3 here).
    cnt = 3*math.ceil(n/(81*1024))
    assert cnt<=obj['physical']<=cnt+sum(s[5] for s in obj['stats'])


def aggregate(parts):
    stats = []
    for cells in zip(*(z['stats'] for z in parts)):
        row = [sum(x) for x in zip(*cells)]
        row[3] &= MASK
        row[4] = max(x[4] for x in cells)
        stats.append(row)
    return dict(blocks=len(parts), states=sum(z['n'] for z in parts),
                scores=sum(z[0] for z in stats), crossings=sum(z[5] for z in stats),
                physical_per_route=sum(z['physical'] for z in parts),stats=stats)


def history():
    data = read(HISTORY/'orbit.json')
    parts = data['parts']
    assert len(parts)==362 and data['covered']==len(parts)*BLOCK==LO
    for i,obj in enumerate(parts):
        assert obj['start']==BLOCK*i and obj['n']==BLOCK and obj['den']==DEN
        validate(obj,BLOCK,c.W.EYES,c.BASE)
    return parts


def practice(pair):
    results = {}
    for lang in ('EN','FI'):
        for act in (50,100):
            label = f'N-{lang}-{act}'
            freq, redraw, totals = [0]*8, 0, [0,0]
            pairs = Counter()
            for i in range(128):
                tag = label+'-'+str(i)
                j = c.rng(tag,'cell').randrange(8)
                off = c.rng(tag,'phase').randrange(LO,END)
                alt = c.rng(tag,'other').randrange(LO,END-1)
                alt += alt>=off
                freq[j]+=1
                tx, heads, key, skips = c.draw_packet(tag,lang,act/100,j,'N')
                redraw+=skips
                root = state(off-c.CELLS[j][0])
                qs = c.moves(j,root)
                table = c.ops(qs)
                B = c.base(j)
                rows = [c.encode(t,B,h,key,table) for t,h in zip(tx,heads)]
                assert all(not c.V.has_double(r) for r in rows)
                assert [len(r) for r in rows] == c.W.LENS and c.W.shared_prefix(rows)==c.W.SPRE
                f = c.CELLS[j][2]
                den = shape(rows,f)['pairs']
                pairs[den]+=1
                for arm,k in enumerate((off,alt)):
                    if arm:
                        qs = c.moves(j,state(k-c.CELLS[j][0]),length=48)
                        table = c.ops(qs)
                    a,b = effect.supplied(rows,B,j,qs,table)
                    obj = pair.run(state(k),1,rows,c.BASE)
                    assert b==den==obj['den'][j%2]
                    assert a==obj['stats'][j][4]==literal(rows,c.BASE,state(k),j)
                    totals[arm] += 50*a>=b
            results[label] = dict(cells=freq, redraws=redraw, true=totals[0], other=totals[1],
                                  denominators=dict(pairs))
            print(label,results[label],flush=True)
    return results


def controls(pair):
    t = time.monotonic()
    report = inputs()
    report['shape'] = [shape(c.W.EYES,f) for f in (1,3)]
    assert [z['pairs'] for z in report['shape']] == DEN
    old = history()
    report['prior'] = aggregate(old)
    price = read(HISTORY/'price.json')['controls']
    assert list(price)==[tag for tag,_,_ in batch()]
    report['audit_seconds'] = time.monotonic()-t
    t = time.monotonic()
    report['practice'] = practice(pair)
    report['practice_seconds'] = time.monotonic()-t
    t = time.monotonic()
    summaries = {}
    for tag,rows,base in batch():
        validate(price[tag], WINDOW, rows, base)
        off = c.rng('interval',tag).randrange(LO,END-WINDOW+1)
        obj = pair.run(state(off),WINDOW,rows,base)
        validate(obj,WINDOW,rows,base)
        assert [x[0] for x in obj['stats']]==[x[0] for x in price[tag]['stats']]
        edges(pair,off,WINDOW,rows,base)
        summaries[tag] = dict(n=WINDOW, **obj)
    report['comparisons'] = {kind:aggregate([z for tag,z in summaries.items() if tag.startswith(kind)])
                             for kind in ('body','deck')}
    report['barred_at_zero'] = {tag:[j for j,x in enumerate(z['stats']) if x[0]==0]
                                for tag,z in summaries.items() if any(x[0]==0 for x in z['stats'])}
    report['comparison_seconds'] = time.monotonic()-t
    t = time.monotonic()
    part = old[-1]
    result = pair.run(state(LO-BLOCK),BLOCK,c.W.EYES,c.BASE)
    for k in ('den','stats','physical'):
        assert result[k]==part[k]
    edges(pair,LO-BLOCK,BLOCK,c.W.EYES,c.BASE)
    report['seam_seconds'] = time.monotonic()-t
    report['seam_matched'] = True
    c.m.dump('checks.json',report)
    print('checks passed',report['comparisons'],flush=True)


def expired(*args):
    raise TimeoutError('paired sweep cap')


def sweep(pair):
    report = read(OUT/'checks.json')
    assert report['seam_matched'] and inputs()['inputs']==report['inputs']
    old = history()
    assert aggregate(old)==report['prior']
    assert len(report['comparisons'])==2 and len(report['practice'])==4
    sensitivity = all(v['true']>=122 for v in report['practice'].values())
    parts = []
    digest = hashlib.sha256()
    t = time.monotonic()
    wall = time.time()
    signal.signal(signal.SIGALRM,expired)
    signal.setitimer(signal.ITIMER_REAL,3600)
    try:
        for i in range(LO,END,BLOCK):
            n = min(BLOCK,END-i)
            result = pair.run(state(i),n,c.W.EYES,c.BASE)
            validate(result,n,c.W.EYES,c.BASE)
            edges(pair,i,n,c.W.EYES,c.BASE)
            assert result['den']==DEN and all(x[0]==n for x in result['stats'])
            elapsed = max(time.monotonic()-t,time.time()-wall)
            if elapsed>=3600:
                expired()
            parts.append(dict(n=n,**result))
            digest.update(json.dumps([n,result['stats'],result['physical']]).encode())
            full = aggregate(old+parts)
            assert full['states']==i+n and full['scores']==8*(i+n)
            verdict = 'NOTHING' if sensitivity and full['crossings']==0 and i+n==END else 'UNCLEAR'
            rec = dict(remainder=aggregate(parts),combined=full,sensitive=sensitivity,seconds=elapsed,
                       blocks_sha256=digest.hexdigest(),verdict=verdict)
            c.m.dump('part.tmp',rec)
            (OUT/'part.tmp').replace(OUT/'sweep.json')
            if len(parts)%5==1 or i+n==END:
                print(len(parts),full['states'],round(elapsed,2),flush=True)
    except TimeoutError:
        print('cap reached, unchecked remainder UNKNOWN',flush=True)
        for p in pair.ps:
            if p.poll() is None:
                p.kill()
            p.wait()
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)


if __name__ == '__main__':
    action, = sys.argv[1:]
    pair = phase.Both()
    try:
        {'controls':controls,'sweep':sweep}[action](pair)
    finally:
        if all(p.poll() is None for p in pair.ps):
            pair.close()
