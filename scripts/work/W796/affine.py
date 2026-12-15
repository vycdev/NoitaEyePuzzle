"""Follow-up 3. Affine sign masks, practice sensitivity and three nulls."""
import csv
from fractions import Fraction
import json
import statistics
import struct
import subprocess
import sys
import time
import core as c

RULES = [(a,b,flip) for a in range(1,42) for b in range(83) for flip in range(2)]


def mask(a,b,flip):
    return tuple(((a*x+b)%83<41)^flip for x in c.I)


def masks():
    seen = {mask(*p):p for p in RULES}
    assert len(seen)==len(RULES)
    assert all(mask(83-a,40-b,flip)==k for k,(a,b,flip) in seen.items())
    return [seen[tuple(c.plus(x,d) for x in c.I)] for d in range(4)]


def generate(lang,q,i):
    rand = c.rng('affine','plants',lang,q,i)
    j,f = rand.randrange(3),rand.choice((1,3))
    rule = rand.choice(RULES)
    sign = mask(*rule)
    B,S = c.BASE[j!=0],c.MOVES[j]
    num,den = verify_cell(rand,lang,q,f,B,S,sign,c.m.banks(tuple(S),len(c.W.TEXT[lang][1])))
    return [lang,q,j,f,*rule,num,den]


def verify_cell(rand,lang,q,f,B,S,sign,bank):
    inv,pos = c.m.H.inv(S),c.m.H.inv(B)
    A = len(c.W.TEXT[lang][1])
    R,swaps,U = c.key(rand,S,bank,q)
    tx,_,_ = c.W.plaintext(rand,lang,'N')
    seen = set()
    hits = [0]*83
    site = [[] for _ in range(48)]
    for plain in tx:
        deck,clean,loc = B,B,pos
        seq = []
        h = 0
        for t,a in enumerate(plain[f-1:f+47]):
            x = deck[R[a]]
            assert loc[x]==R[a]
            seq.append(x)
            seqkey = tuple(seq)
            if seqkey not in seen:
                seen.add(seqkey)
                r = pos[x]
                for _ in range(abs(h)):
                    r = (inv if h>0 else S)[r]
                assert clean[r]==x
                site[t].append(r)
            e = sign[pos[x]]
            h += 2*e-1
            deck = U[e][a](deck)
            step,back = (S,inv) if e else (inv,S)
            clean = [clean[y] for y in step]
            loc = [back[y] for y in loc]
            if swaps[a] is not None:
                u,v = swaps[a]
                k,l = loc.index(u),loc.index(v)
                loc[k],loc[l] = v,u
        assert list(deck)==c.m.H.inv(loc)
    num = den = 0
    for group in site:
        num += sum(hits[r] for r in group)
        den += len(group)*sum(hits)
        for r in group:
            hits[r]+=1
    assert den=={1:50918,3:56134}[f]
    return num,den


def plants():
    tic = time.monotonic()
    print('original cuts',masks(),flush=True)
    records = []
    for lang,q in c.STRATA:
        sub = [generate(lang,q,i) for i in range(999)]
        v = [r[-2]/r[-1] for r in sub]
        print(lang,q,sum(x>.02 for x in v),min(v),statistics.median(v),time.monotonic()-tic,flush=True)
        records.extend(sub)
    c.m.table('affine_plants.tsv','lang q stop frame a b flip num den'.split(),records)


def scan():
    tic = time.monotonic()
    p = subprocess.Popen([str(c.TMP/'affine')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(b''.join(map(bytes,c.MOVES)))
    def read():
        r = list(map(int,p.stdout.readline().split()))
        assert len(r)==7
        return r
    results = {}
    packets = list(c.batch())+[('eyes',c.W.EYES,c.BASE)]
    for tag,rows,bases in packets:
        first = None
        arms = []
        for arm in range(3):
            stop = 1000 if tag=='eyes' else 10
            p.stdin.write(struct.pack('<BQii',arm,c.seed('affine',tag,arm),999,stop))
            p.stdin.write(b''.join(bytes(r[:51]) for r in rows)+b''.join(map(bytes,bases)))
            p.stdin.flush()
            obs = read()
            if first is None:
                first = obs
            assert first==obs
            top = Fraction(*obs[:2])
            ge = 0
            draws = []
            for i in range(999):
                v = read()
                draws.append(v)
                ge += Fraction(*v[:2])>=top
                if ge==stop:
                    break
            arms.append(dict(ge=ge,draws=draws))
        print(tag,first,[len(a['draws']) for a in arms],[a['ge'] for a in arms],
              round(time.monotonic()-tic,2),flush=True)
        results[tag]=dict(real=first,arms=arms)
    p.stdin.close()
    assert p.wait()==0
    c.m.dump('affine.json',results)


if __name__=='__main__':
    {'plants':plants,'scan':scan}[sys.argv[1]]()
