"""Fixed menu, inclusive maximum tails, full calibration first."""
import csv
from collections import Counter
from fractions import Fraction
import json
import struct
import subprocess
import sys
import time
import common as c


def permutations(tag,n):
    r = c.rng(tag,'head')
    for _ in range(n):
        yield r.sample(range(74),74)+c.I[74:]


def states(tag,n):
    r = c.rng(tag,'state')
    return [r.randrange(1,c.P) for _ in range(n)]


def packet(rows,B):
    assert len(rows)==9 and all(len(r)>=51 and not c.V.has_double(r[1:]) for r in rows)
    return b''.join(bytes(r[:51]) for r in rows)+bytes(B[0]+B[1])


class Screen:
    def __init__(self):
        self.p = subprocess.Popen([str(c.TMP/'screen')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.p.stdin.write(b''.join(bytes(p) for j in range(0,12,2) for p in c.by_power(j,length=48)))

    def run(self,tag,rows,B,n):
        self.p.stdin.write(struct.pack('<I',n)+packet(rows,B))
        self.p.stdin.write(b''.join(bytes(pi) for pi in permutations(tag,n)))
        self.p.stdin.write(struct.pack(f'<{n}I',*states(tag,n)))
        self.p.stdin.flush()
        o = json.loads(self.p.stdout.readline())
        ge = [o[s]['ge'] for s in 'HS']
        best = max(Fraction(*v) for v in o['cells'])
        ties = [j for j,v in enumerate(o['cells']) if Fraction(*v)==best]
        assert best>=0
        for s in 'HS':
            assert o[s]['ge']==min(o[s]['adjusted']) and o[s]['valid']==n
        o.update(winners=ties,draws=n,hit=int(100*(1+max(ge))<=n+1))
        return o

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def brief(o):
    return [o['draws'],*o['nodes'],*o['cells'][o['winners'][0]],','.join(map(str,o['winners'])),
            sum(a<0 for a,b in o['cells']),sum(o['H']['illegal']),sum(o['S']['illegal']),
            o['H']['ge'],o['S']['ge'],o['hit']]


FIELDS = 'draws n1 n3 num den winners illegal badH badS geH geS hit'.split()


def power(x,tic):
    results = []
    hits = Counter()
    for lang in ['EN','FI']:
        for act in [50,100]:
            for i in range(200):
                j = i%12
                tag = f'main-{lang}-{act}-{i}'
                for arm,rows,active,skips in c.pair(tag,lang,act/100,j):
                    o = x.run(tag+arm,rows,c.BASE,199)
                    given = Fraction(*o['cells'][j])
                    assert given>=0
                    hits[lang,act,arm] += o['hit']
                    rank = 1+sum(Fraction(*v)>given for v in o['cells'])
                    results.append([tag+arm,lang,act,i,j,arm,active,skips]+brief(o)+o['cells'][j]+[rank])
                if i%50==49 or i==0:
                    print(tag,dict(hits),round(time.monotonic()-tic,2),flush=True)
    c.m.table('power.tsv','tag lang act i cell arm active skips'.split()+FIELDS+
              ['given_num','given_den','rank'],results)
    print('powered',all(hits[l,a,'T']>=160 and hits[l,a,'U']<=4 for l in ['EN','FI'] for a in [50,100]))


def main(step):
    tic = time.monotonic()
    x = Screen()
    if step=='power':
        power(x,tic)
    elif step=='batch':
        results = []
        for tag,rows,B in c.batch():
            o = x.run(tag,rows,B,1999)
            results.append([tag]+brief(o))
            print(tag,brief(o),flush=True)
        c.m.table('batch.tsv',['tag']+FIELDS,results)
    elif step=='eyes':
        for name,n in [('power',1600),('forks',16),('batch',16)]:
            with (c.OUT/(name+'.tsv')).open() as f:
                assert len(list(csv.DictReader(f,delimiter='\t')))==n
        o = x.run('eyes',c.W.EYES,c.BASE,1999)
        print(o)
        c.m.dump('eyes.json',dict(o,labels=c.LABELS))
    else:
        raise ValueError(step)
    x.close()
    print(step,'elapsed',time.monotonic()-tic)


if __name__=='__main__':
    main(sys.argv[1])
