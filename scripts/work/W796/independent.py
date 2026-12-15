"""Replay every primary Eye null draw independently from CSV and integer seeds.

No W796 or W777 helpers. Compare hashes of the complete ordered numerator
stream, each observed fraction, the sorted ranks and per-cell crossing counts.
"""
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import time

OUT = Path('results/work/W796')
N = 83
MASK = (1<<64)-1


def mt(seed):
    # Scalar MT19937-64, advancing a single state word at a time.
    state = [seed]
    for i in range(1,312):
        z=state[-1]
        state.append((6364136223846793005*(z^(z>>62))+i)&MASK)
    i=0
    while True:
        y=(state[i]&0xffffffff80000000)+(state[(i+1)%312]&0x7fffffff)
        u=state[(i+156)%312]^(y>>1)
        if y%2:
            u ^= 0xb5026f5aa96619e9
        state[i]=u
        i=(i+1)%312
        u ^= (u>>29)&0x5555555555555555
        u ^= (u<<17)&0x71d67fffeda60000
        u ^= (u<<37)&0xfff7eee000000000
        yield u^(u>>43)


def perm(n,words):
    p=list(range(N))
    for j in range(n,1,-1):
        u=next(words)
        while u<(1<<64)%j:
            u=next(words)
        k=u%j
        p[k],p[j-1]=p[j-1],p[k]
    return p


def rounded(start,n):
    p=list(range(N))
    for i in range(n):
        state=234899046*pow(16807,start+i+1,2147483647)%2147483647
        j=82-i
        k=(2*state*j//2147483647+1)//2
        p[k],p[j]=p[j],p[k]
    return p


def cycles(S):
    where = {}
    for i in S:
        if i not in where:
            a=[]
            j=i
            while j not in where:
                where[j]=(a,len(a))
                a.append(j)
                j=S[j]
            assert j==i
    return where


def windows():
    rows = {side+str(i):[] for i in range(1,6) for side in ('east','west') if i<5 or side=='east'}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            v=rows[record['message']]
            assert int(record['index'])==len(v)
            a,b,c=map(int,record['digits_base5'])
            v.append(25*a+5*b+c)
    result=[]
    for f in (1,3):
        batches = []
        prev = 0
        den = 0
        for t in range(48):
            cur = {tuple(r[f:f+t+1]) for r in rows.values()}
            den+=prev*len(cur)
            prev+=len(cur)
            batches.append(sorted(cur))
        result.append((batches,den))
    return result


def prepared(w,B):
    # Record the signed walk before taking each branch, independently
    # inheriting parity and low/high running counts on literal prefixes.
    pos={x:i for i,x in enumerate(B)}
    out=[]
    for batches,den in w:
        clocks=[]
        prefix={(): (0,0)}
        for t,batch in enumerate(batches):
            obs=[]
            for word in batch:
                x=pos[word[-1]]
                h,g=prefix[word[:-1]]
                obs.append((x,h,g,t))
                prefix[word]=(h+(-1 if x&1 else 1),g+(1 if x<41 else -1))
            clocks.append(obs)
        out.append(clocks)
    return out


def evaluate(w,bases,moves):
    frames=[prepared(w,B) for B in bases]
    v=[0]*36
    for j,S in enumerate(moves):
        cycle=cycles(S)
        for f,clocks in enumerate(frames[j!=0]):
            hist=[[0]*N for _ in range(6)]
            sub=[0]*6
            for batch in clocks:
                tied=[[0]*N for _ in range(6)]
                for x,h,g,t in batch:
                    a,k=cycle[x]
                    n=len(a)
                    for d,dh in enumerate((h,-h,g,-g,t,-t)):
                        r=a[(k-dh)%n]
                        hist[d][r]+=1
                        sub[d]+=tied[d][r]
                        tied[d][r]+=1
            for d,counts in enumerate(hist):
                i=8*j+2*d+f if d<4 else 24+4*j+2*(d-4)+f
                v[i]=sum(n*(n-1)//2 for n in counts)-sub[d]
    return v


def main():
    start=time.monotonic()
    assert next(mt(5489))==14514284786278117030
    w=windows()
    den=[v[1] for v in w]
    A=[rounded(0,j) for j in (9,82)]
    original=[rounded(j,82) for j in (9,82,83)]
    o=json.loads((OUT/'eyes.json').read_text())
    obs=evaluate(w,A,original)
    assert o['den']==den and o['counts']==obs
    for key,arm in zip(('head','triple'),o['arms']):
        seed=random.Random('796/eyes/'+key).getrandbits(64)
        words=mt(seed)
        freq=[0]*36
        dig=hashlib.sha256()
        for i in range(1999):
            if key=='head':
                pi=perm(74,words)
                bases=[[r[x] for x in pi] for r in A]
                moves=original
            else:
                bases=A
                moves=[perm(N,words) for _ in range(3)]
            vals=evaluate(w,bases,moves)
            dig.update((' '.join(map(str,vals))+' \n').encode())
            for j,x in enumerate(vals):
                freq[j]+=x>=obs[j]
            for a,(u,v) in enumerate(((0,24),(24,36))):
                assert arm['maxima'][a][i]==max(vals[j]*den[1-j%2] for j in range(u,v))
        assert freq==arm['per'] and dig.hexdigest()==arm['digest']
        for a,(u,v) in enumerate(((0,24),(24,36))):
            score=max(Fraction(obs[j],den[j%2]) for j in range(u,v))
            rank=1+sum(Fraction(x,den[0]*den[1])>=score for x in arm['maxima'][a])
            print(key,a,rank,dig.hexdigest(),round(time.monotonic()-start,3),flush=True)


if __name__=='__main__':
    main()
