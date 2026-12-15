"""Intervening calls and effect-size census, paired numerical routes."""
from fractions import Fraction
import json
import struct
import subprocess
import sys
import time
from run import c,permutations,states,packet

PER = c.P-1
DELAY = 65619
SIZE = 1<<22


def read(name):
    return json.loads((c.OUT/(name+'.json')).read_text())


def best(out):
    return max(Fraction(z[4],out['den'][j%2]) for j,z in enumerate(out['stats']))


class Both:
    def __init__(self):
        self.ps = [subprocess.Popen([str(c.TMP/'phase'),str(i)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
                   for i in range(2)]

    def run(self,root,n,rows,B,delay=False):
        data = struct.pack('<iii',root,n,int(delay))+packet(rows,B)
        for p in self.ps:
            p.stdin.write(data)
            p.stdin.flush()
        a,b = [p.stdout.readline().split() for p in self.ps]
        assert a[:-1]==b[:-1] and len(a)==52, (a,b)
        arr = list(map(int,a[:-1]))
        obj = dict(den=arr[:2],stats=[arr[i:i+6] for i in range(2,50,6)],
                   physical=arr[-1],times=[float(a[-1]),float(b[-1])])
        for j,s in enumerate(obj['stats']):
            b = B[j//4]
            legal = all(r[1]!=b[0] for r in rows) if j%2==0 else all(r[2]!=r[3] for r in rows)
            expected = (65536+(j>=4) if delay else n) if legal else 0
            assert s[0]==expected and s[5]<=expected
            assert (50*s[4]>=arr[j%2])==(s[5]>0)
        return obj

    def close(self):
        for p in self.ps:
            p.stdin.close()
            assert p.wait()==0


def price(x,check=False):
    # Multiplicative orbit has exactly P-1 members.
    fs = [2,3,7,11,31,151,331]
    n = PER
    for d in fs:
        assert n%d==0 and all(d%k for k in range(2,int(d**.5)+1))
        assert pow(c.G,PER//d,c.P)!=1
        while n%d==0:
            n//=d
    assert n==1 and pow(c.G,PER,c.P)==1
    result = {}
    for tag,rows,B in c.batch():
        off = c.rng('price',tag).randrange(PER)
        s = c.START*pow(c.G,off,c.P)%c.P
        obj = x.run(s,2**18,rows,B)
        result[tag] = obj
        print(tag,obj['times'],float(best(obj)),flush=True)
    wall = sum(max(v['times']) for v in result.values())
    cost = wall/(len(result)*2**18)
    budget = min(PER,int(4500/cost))
    goal = PER if budget==PER else 1<<(budget.bit_length()-1)
    if check:
        original = read('price')
        for tag,v in result.items():
            assert v['stats']==original['controls'][tag]['stats']
        c.m.dump('replay_price.json',dict(times=[v['times'] for v in result.values()],full_seconds=cost*PER))
        return
    c.m.dump('price.json',dict(controls=result,full_seconds=cost*PER,goal=goal))
    print('full seconds',cost*PER,'goal',goal)


def delay(x,target=False):
    items = [('eyes',c.W.EYES,c.BASE)] if target else c.batch()
    report = {}
    for tag,rows,B in items:
        real = x.run(c.START,DELAY,rows,B,True)
        v = best(real)
        nulls = {}
        for arm in 'HS':
            null = []
            ge = 0
            if arm=='H':
                packets = ((c.START,[[b[i] for i in p] for b in B]) for p in permutations('delay-'+tag,199))
            else:
                packets = ((s,B) for s in states('delay-'+tag,199))
            for s,decks in packets:
                draw = x.run(s,DELAY,rows,decks,True)
                w = best(draw)
                ge += w>=v
                null.append([w.numerator,w.denominator,sum(z[0] for z in draw['stats'])])
                if not target and ge==2:
                    break
            nulls[arm] = dict(ge=ge,draws=null)
        report[tag] = dict(real=real,null=nulls)
        print(tag,float(v),[(d['ge'],len(d['draws'])) for d in nulls.values()],flush=True)
    c.m.dump('delay_eyes.json' if target else 'delay_batch.json',report)


def orbit(x):
    tic = time.monotonic()
    goal = read('price')['goal']
    parts = []
    offset = 0
    while offset<PER:
        n = min(SIZE,(goal if offset<goal else PER)-offset)
        if parts and time.monotonic()-tic+max(max(t['times']) for t in parts[-4:])>=4500:
            break
        s = c.START*pow(c.G,offset,c.P)%c.P
        obj = x.run(s,n,c.W.EYES,c.BASE)
        parts.append(dict(start=offset,n=n,**obj))
        offset+=n
        elapsed = time.monotonic()-tic
        c.m.dump('orbit.json',dict(parts=parts,covered=offset,elapsed=elapsed))
        if len(parts)%8==1 or offset==PER:
            print(offset,round(elapsed,2),obj['times'],float(best(obj)),flush=True)


def replay(x,indices):
    """Recheck the recorded scope regardless of current machine speed. Do not write."""
    data = read('orbit')
    parts = data['parts']
    for i in list(map(int,indices)) or range(len(parts)):
        part = dict(parts[i])
        offset,n = part.pop('start'),part.pop('n')
        s = c.START*pow(c.G,offset,c.P)%c.P
        out = x.run(s,n,c.W.EYES,c.BASE)
        out.pop('times')
        part.pop('times')
        assert out==part
        print('matched block',i,offset,n,flush=True)


def main(step):
    tic = time.monotonic()
    x = Both()
    if step in ('price','recheck'):
        price(x,step=='recheck')
    elif step=='batch':
        delay(x)
    elif step=='eyes':
        assert len(read('delay_batch'))==16
        delay(x,True)
    elif step=='orbit':
        orbit(x)
    elif step=='replay':
        replay(x,sys.argv[2:])
    else:
        raise ValueError(step)
    x.close()
    print(step,'elapsed',time.monotonic()-tic)


if __name__=='__main__':
    main(sys.argv[1])
