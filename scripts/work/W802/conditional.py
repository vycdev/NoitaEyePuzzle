"""Condition the source and key exactly on 66,5. Counts only."""
import itertools
import math
import subprocess
import time
from fractions import Fraction
from verify import c,records,obj
from run import packet


def image(x,pair):
    i,j = pair
    return j if x==i else i if x==j else x


def weight(x,y,n,q):
    return 1-2*q/n if x==y else q/math.comb(n,2)


def toys():
    checks = 0
    for n in range(2,8):
        opts = range(1,n+1)
        choices = list(itertools.combinations(opts,2))
        for x,y in itertools.product(opts,repeat=2):
            for q in (Fraction(1,2),Fraction(1)):
                p = weight(x,y,n,q)
                for equal in (True,False):
                    w = 0
                    for pair in [(0,0)]+choices:
                        u = q/len(choices) if pair!=(0,0) else 1-q
                        for b in opts:
                            if (b==x)==equal and image(y,pair)==b:
                                w+=u if equal else u/(n-1)
                    assert w==(p if equal else (1-p)/(n-1))
                    checks+=1
    return checks


def trans(rand,q):
    return tuple(rand.sample(range(1,83),2)) if rand.random()<q else (0,0)


def conditional_key(rand,tx,size,q,x,y):
    # Probability of the second observation given first, averaged over other readers.
    p = weight(x,y,82,q)
    a,b = tx[:2]
    w = p if a==b else (1-p)/81
    if rand.random()*max(p,(1-p)/81)>=w:
        return None
    if a==b and x!=y:
        first=(x,y)
    elif a!=b and x==y:
        first=(x,rand.choice([i for i in range(1,83) if i!=x]))
    else:
        while True:
            first=trans(rand,q)
            if (image(y,first)==x)==(a==b):
                break
    forced = {a:x,b:image(y,first)}
    assert forced[a]==x and len(set(forced.values()))==len(forced)
    unused = [i for i in range(1,83) if i not in forced.values()]
    others = rand.sample(unused,size-len(forced))
    reads = [forced[k] if k in forced else others.pop() for k in range(size)]
    moves = [first if k==a else trans(rand,q) for k in range(size)]
    return reads,moves


def stream(p,law,j,lang,act,version,count):
    q = act/100
    size = len(c.W.TEXT[lang][1])
    B = c.base(j)
    f = c.CELLS[j][2]
    table = c.fixed(j//2)
    if f==1:
        deck = B.copy()
        x = deck.index(66)
        assert x>0
        deck[x],deck[0] = deck[0],deck[x]
        y = table[0][0](deck).index(5)
    rand = c.rng('conditional',law,j,lang,act,version)
    scores = []
    skipped = doubles = 0
    while len(scores)<count:
        tx,_,_ = c.W.plaintext(rand,lang,version)
        if f==1:
            K = conditional_key(rand,tx[0],size,q,x,y)
            if K is None:
                skipped+=1
                continue
            doubles+=tx[0][0]==tx[0][1]
        else:
            K = c.key(rand,size,q)
        if version=='P':
            for _,i,a,l,b,k in c.W.ATLAS:
                assert tx[i][a-1:a-1+k]==tx[l][b-1:b-1+k]
        rows = [c.encode(t[f-1:50],B,r[:f],K,table) for t,r in zip(tx,c.W.EYES)]
        assert all(r[1:3]==[66,5] and not c.V.has_double(r) for r in rows)
        assert c.W.shared_prefix(rows)==c.W.SPRE
        p.stdin.write(packet(rows,c.BASE)[:459])
        p.stdin.flush()
        scores.append(Fraction(*map(int,p.stdout.readline().split())))
    return scores,skipped,doubles


def main():
    tic = time.monotonic()
    print('toy probabilities',toys(),flush=True)
    ref = max(Fraction(*z) for z in obj('eyes')['cells'])
    batch = [Fraction(int(r['num']),int(r['den'])) for r in records('batch')]
    p = subprocess.Popen([str(c.TMP/'conditional')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(bytes(c.BASE[0]+c.BASE[1]))
    rows = []
    for j,l,a,v in itertools.product(range(12),('EN','FI'),(50,100),('N','P')):
        scores,skipped,doubles = stream(p,'ref',j,l,a,v,999)
        own,_,_ = stream(p,'own',j,l,a,v,99)
        scores.sort()
        # With 999 draws, at most 9 <= target for p <= .01.
        vals = [scores[i] for i in (0,9,499,998)]
        rows.append([j,l,a,v,skipped,doubles,*vals,sum(s<=ref for s in scores),
                     sum(x<scores[9] for x in own),sum(x<scores[9] for x in batch)])
        if len(rows)%8==0:
            print(j,round(time.monotonic()-tic,2),max(r[-3] for r in rows),sum(r[-2] for r in rows),flush=True)
    p.stdin.close()
    assert p.wait()==0
    c.m.table('conditional.tsv','cell lang act version redraws doubles min tenth median max le_eye reject_own reject_batch'.split(),rows)
    print('elapsed',time.monotonic()-tic)


if __name__=='__main__':
    main()
