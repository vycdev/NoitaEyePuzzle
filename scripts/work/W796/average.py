"""Follow-up 7, projection statistic integrated over all common permutations."""
import bisect
import csv
from fractions import Fraction
import itertools
import math
import struct
import subprocess
import sys
import time
import core as c

LABELS = ['D9.even','D9.low','D.even','D.low']


def tiny():
    checks = 0
    for n in range(2,8):
        I = list(range(n))
        totals = [[0]*n for _ in range(2*n+2)]
        for S in itertools.permutations(I):
            j = 0
            for freq in totals:
                freq[j]+=1
                j=S[j]
        for gap,freq in enumerate(totals):
            d = sum(gap%k==0 for k in range(1,n+1))
            for j,hits in enumerate(freq):
                assert hits==math.factorial(n-2)*(d*(n-1) if j==0 else n-d)
                checks+=1
    return checks


def direct(rows,bases):
    # Literal terminal events by prefix, enumerate all clock pairs.
    totals = []
    divisors = [sum(i%k==0 for k in range(1,84)) for i in range(273)]
    for B in bases:
        for positive in [B[0::2],B[:41]]:
            for f,start in [(1,1),(3,3),(3,51)]:
                prev = []
                z = n = 0
                for t in range(start,max(map(len,rows))):
                    cur = []
                    for word in {tuple(r[f:t+1]) for r in rows if t<len(r)}:
                        g = word[-1]
                        h = sum(1 if w in positive else -1 for w in word[:-1])
                        cur.append((h,g))
                        for y,x in prev:
                            d = divisors[abs(h-y)]
                            z+=82*d if x==g else 83-d
                        n+=len(prev)
                    prev.extend(cur)
                totals.append((z,n))
    return totals


class Mean:
    def __init__(self):
        self.p = subprocess.Popen([str(c.TMP/'mean')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)

    def test(self,tag,rows,bases,n=199):
        p = self.p
        p.stdin.write(struct.pack('<iQQ',n,*[c.seed('mean',tag,arm) for arm in ['H','L']]))
        p.stdin.write(b''.join(map(bytes,bases))+b''.join(bytes(r)+bytes([255])*(137-len(r)) for r in rows))
        p.stdin.flush()
        line = list(map(int,p.stdout.readline().split()))
        assert len(line)==15
        den,a = line[:3],line[3:]
        if tag=='eyes':
            assert list(zip(a,den*4))==direct(c.m.scalar.load_trigrams(),bases)
        def scaled(v):
            return [max(v[i]*den[1],v[i+1]*den[0]) for i in range(0,12,3)],v[2::3]
        full,late = scaled(a)
        ranks = []
        records = []
        for arm in ['H','L']:
            s,t = [],[]
            for _ in range(n):
                vals = list(map(int,p.stdout.readline().split()))
                assert len(vals)==12
                u,v = scaled(vals)
                s.append(max(u))
                t.append(max(v))
            s.sort()
            t.sort()
            rank = [[1+n-bisect.bisect_left(q,x) for x in z] for q,z in [(s,full),(t,late)]]
            ranks.append(rank)
            records.append([s,t])
        threshold = (n+1)//100
        passed = [[max(arm[i][j] for arm in ranks)<=threshold for j in range(4)] for i in (0,1)]
        summary = [tag,*den,*a]+[v for pair in ranks for row in pair for v in row]+[
            int(any(passed[0])),int(any(passed[1])),int(any(x and y for x,y in zip(*passed)))]
        if tag=='eyes':
            c.m.dump('average.json',dict(labels=LABELS,den=den,nums=a,ranks=ranks,nulls=records))
            print(tag,den,ranks)
            print('rates', [float(Fraction(z,6806*d)) for z,d in zip(a,den*4)])
        return summary

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def main():
    start = time.monotonic()
    print('toy',tiny(),flush=True)
    records = []
    engine = Mean()
    for tag,lang,q,i,fixed in c.cases():
        j,d,f = c.CELLS[i]
        if fixed:
            flip = (int(tag[1:])//4)%2
            i = 24+4*j+2*flip+int(f==3)
        packet,active,redraws = c.packet('mean-'+tag,lang,q,i,True)
        a = engine.test(tag,packet,c.BASE)
        records.append([lang,q,i,active,redraws]+a)
        if len(records)%100==0 or len(records)==5:
            print(len(records),round(time.monotonic()-start,2),flush=True)
        if time.monotonic()-start>880:
            engine.close()
            raise TimeoutError('mean controls')
    for tag,rows,bases in c.batch():
        records.append(['-']*5+engine.test(tag,rows,bases))
    summary = {}
    for group in ['T0','T1','T2','T3','U','body','deck']:
        sub = [r for r in records if r[5].startswith(group)]
        summary[group] = [len(sub)]+[sum(r[i] for r in sub) for i in (-3,-2,-1)]
    print(summary,'elapsed',time.monotonic()-start,flush=True)
    c.m.table('average.tsv',['lang','act','cell','active','retries','tag','den1','den3','late']+
              [label+'.'+f for label in LABELS for f in ('c1','c3','late')]+
              [arm+'.'+h+'.'+label for arm in ('H','L') for h in ('full','late') for label in LABELS]+
              ['hit_full','hit_late','hit_both'],records)
    assert time.monotonic()-start<880
    engine.test('eyes',c.W.EYES,c.BASE,1999)
    engine.close()
    print('elapsed',time.monotonic()-start)


if __name__=='__main__':
    main()
