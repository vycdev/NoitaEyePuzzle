"""Supply anonymous contexts to the two arbitrary-layout cover traversals."""
from collections import Counter
import json
from itertools import product, combinations, permutations
import subprocess
import time
import sys
import model as m
from practice import plant, texts
from screen import packets

FIXED = "--fixed" in sys.argv
VARIANT = "four" if "--four" in sys.argv else "fixed" if FIXED else "cover"
ORD = list(permutations(range(3)))


class Check:
    def __init__(self):
        self.p = subprocess.Popen([str(m.ROOT/'generated/work_W786'/VARIANT)], text=True,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=1)
        print(*((20,80) if FIXED else (4,180)),file=self.p.stdin)

    def test(self, ys, j, sig, n=82, supplied=None):
        rows = [r for t,p,a,b,c in m.events(ys,j) for r in (b,c,a,ORD.index(sig[t]))]
        print(n,len(rows)//4,*(supplied or [-1]*n),*rows,file=self.p.stdin)
        out = self.p.stdout.readline().split()
        assert len(out)==10
        a,b = list(map(int,out[:4])),list(map(int,out[5:9]))
        self.spent = [float(out[4]),float(out[9])]
        if min(a[0],b[0])>=0:
            assert a[:2]==b[:2], (a,b)
        return a,b

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def oracle(ys,j,sig,n):
    # Enumerate unordered partitions into one group of four and optionally
    # a group of three, then all tag allocations in these groups.
    for a in combinations(range(n),4):
        if FIXED and n-1 not in a:
            continue
        b = tuple(x for x in range(n) if x not in a)
        owner = [int(x in b) for x in range(n)]
        for tags4 in product(range(3),repeat=4):
            if len(set(tags4))<3:
                continue
            if FIXED and len(set(tags4[:3]))!=3:
                continue
            for tags3 in (ORD if b else [()]):
                tags = dict(zip(a+b,tags4+tags3))
                H = {}
                good = True
                for row in ys:
                    for t in range(j+1,len(row)):
                        z = owner[row[t-j]],owner[row[t-j-1]]
                        h = sig[t].index(tags[row[t]])
                        if H.setdefault(z,h)!=h:
                            good=False
                            break
                    if not good:
                        break
                if good:
                    return True
    return False


def controls(pair):
    stats = Counter()
    for i in range(120):
        g = m.rng('covertiny', i)
        n = 4+3*(i%2)
        j = i//2%2+1
        sig = [g.choice(ORD) for _ in range(8)]
        ys = [[g.randrange(n) for _ in range(8)] for _ in range(3)]
        if i%4>=2:
            pool = [x//3 for x in range(n-1)]
            xs = [[g.choice(pool) for _ in range(8)] for _ in range(3)]
            ys,_,_ = plant(g, xs, j, sig, pool, False)
            perm = g.sample(range(n-1),n-1)+[n-1] if FIXED else g.sample(range(n),n)
            ys = [[perm[x] for x in y] for y in ys]
        sat = oracle(ys,j,sig,n)
        checks = pair.test(ys,j,sig,n)
        assert all(row[0]==sat for row in checks), (i,checks,sat)
        stats['tiny_yes' if sat else 'tiny_no']+=1
    wires, decks = m.inputs()
    for lang,book in m.books().items():
        for i,(name,rule,j) in enumerate(product(decks,m.w.RULES,m.v.JS)):
            g = m.rng('coverfull',lang,i)
            pool = g.sample(list(range(27))*3,81)
            sig = m.layout(0 if name=='D9' else 1+i%2, i//2%2, 0, 'WI'[i//4%2])[1]
            xs = texts(g,book,wires,m.w.start_of(rule))
            ys,tags,d = plant(g,xs,j,sig,pool,True)
            move = g.sample(range(81),81)+[81] if FIXED else g.sample(range(82),82)
            supplied = [None]*82
            # The four-member traversal must be free to choose either twin
            # first, so supply pool membership including the fourth rank.
            for r,x in enumerate(pool+[pool[d] if VARIANT in ("four","audit") else 27]):
                supplied[move[r]]=x
            yy = [[move[x] for x in row] for row in ys]
            checks = pair.test(yy,j,sig,supplied=supplied)
            assert all(row[0]==1 for row in checks),(lang,i,checks,pair.spent)
            stats[lang]+=1
    return stats


def main():
    before=time.process_time()
    pair=Check()
    try:
        stats=dict(controls=controls(pair),cases={})
        print(stats,pair.spent,flush=True)
        batch={name:(wires,decks) for name,wires,decks in packets(*m.inputs())}
        cases=json.loads((m.OUT/'arbitrary.json').read_text())['tests']
        todo=[(name,key) for name,rows in cases.items() for key in rows]
        for kind in ['labels','heads','eyes']:
            choice=next(x for x in todo if x[0].startswith(kind))
            todo.remove(choice)
            todo.insert(['labels','heads','eyes'].index(kind),choice)
        for name,key in todo:
            stop,reader,mix,j,direction=key.split('/')
            stop,mix,j=map(int,(stop,mix,j))
            wires,decks=batch[name]
            rule=next(rule for rule in m.w.RULES if rule[1]==reader)
            ys=m.read(decks[m.STOPS[stop][0]],wires,rule)
            sig=m.layout(stop,mix,0,direction)[1]
            row=pair.test(ys,j,sig)
            stats['cases'][name+'/'+key]=row
            stats.update(native=pair.spent,driver_cpu=time.process_time()-before)
            print(name,key,row,pair.spent,flush=True)
            (m.OUT/(VARIANT+'.json')).write_text(json.dumps(stats,indent=1)+'\n')
    finally:
        pair.close()


if __name__=='__main__':
    main()
