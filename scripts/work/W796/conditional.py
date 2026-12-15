"""Follow-up 1. Condition the signed model on the observed header and seam."""
import bisect
import csv
import itertools
import json
from pathlib import Path
import sys
import time
from run import Screen
import core as c

# W777's forced bank counter uses model.cycles only.
p = Path('scripts/work/W777/conditional.py')
part = 'def forced('+p.read_text().split('def forced(')[1].split('def small(')[0]
m = c.m
exec(compile(part,str(p),'exec'))


def toy():
    checks = total = 0
    for S in ([1,2,3,4,0],[1,2,3,4,5,0],[1,2,3,4,5,6,0],[1,2,3,4,0,6,7,5],
              [1,2,3,0,5,4,6],[1,2,0,4,5,6,3]):
        n = len(S)
        inv = m.H.inv(S)
        for A in range(2,n//2+1):
            C = n*(n-1)//2-2*A
            for x,y in itertools.permutations(range(n),2):
                if len({x,y,S[x],S[y]})!=4 or S[x]==inv[x]:
                    continue
                z,zy = forced(S,A,{x}),forced(S,A,{x,y})
                banks = [set(r) for r in itertools.combinations(range(n),A)
                         if x in r and set(r).isdisjoint(S[v] for v in r)]
                assert len(banks)==z and sum(y in r for r in banks)==zy
                for gather in (S,inv):
                    hits = [0,0]
                    legal = 0
                    for R in banks:
                        for i,j in itertools.combinations(range(n),2):
                            T = list(range(n))
                            T[i],T[j] = j,i
                            total += 1
                            if any(x in (S[T[r]],inv[T[r]]) for r in R):
                                continue
                            legal += 1
                            for b in R:
                                if gather[T[b]]==gather[y]:
                                    hits[b!=x] += 1
                    assert legal==z*C
                    assert hits==[z, z*(A-1)+zy*(C-(n-3)-1)]
                    checks+=1
    return checks,total


class Header:
    def __init__(self,l,act,cell):
        self.lang,self.act = l,act
        j,d,self.f = c.CELLS[cell]
        self.S,self.B,self.d = c.MOVES[j],c.BASE[j!=0],d
        self.A = A = len(c.W.TEXT[l][1])
        self.bank = m.banks(tuple(self.S),A)
        x = self.x = self.B.index(66)
        z = self.B.index(5)
        S = self.S
        y = self.y = S.index(z) if c.plus(x,d) else S[z]
        assert len({x,y,S[x],S[y]})==4 and S[x]!=S.index(x)
        assert forced(S,A,set())==self.bank.total
        self.z,self.zy = forced(S,A,{x}),forced(S,A,{x,y})
        assert self.z>=self.zy>0
        self.C = 3403-2*A
        self.fix = 100*self.C-80*act
        self.base = act*(A-1)*self.z
        self.extra = (self.fix-act)*self.zy
        self.total = self.base+self.extra

    def draw(self,rng,verify):
        tries = 0
        while True:
            tries+=1
            text,_,_ = c.W.plaintext(rng,self.lang,'N')
            a,b = text[0][:2]
            if self.f==3 or a!=b or rng.randrange(self.total)<self.base:
                break
        if self.f==1:
            required = {a:self.x}
            if a!=b and rng.randrange(self.total)<self.extra:
                required[b] = self.y
            while True:
                slots = self.bank.unrank(rng.randrange(self.bank.total))
                if all(v in slots for v in required.values()):
                    break
            for v in required.values():
                slots.remove(v)
            rng.shuffle(slots)
            R = [required[i] if i in required else slots.pop() for i in range(self.A)]
        else:
            starters = {t[2] for t in text}
            assert len(starters)==2
            while True:
                R=self.bank.draw(rng)
                if all(self.B[R[i]]!=5 for i in starters):
                    break
        assert len(set(R))==self.A and set(R).isdisjoint(self.S[r] for r in R)
        swaps = []
        moved = self.f==1 and R[b]!=self.y
        for i,r in enumerate(R):
            first = self.f==1 and i==a
            pair = None
            if first and moved:
                pair = R[b],self.y
                on = False
            elif first:
                on = rng.randrange(self.fix)<self.act*(self.C-80)
            else:
                on = rng.randrange(100)<self.act
            if on:
                while True:
                    u,v = rng.sample(c.I,2)
                    if first and self.y in (u,v):
                        continue
                    landed = {v if x==u else u if x==v else x for x in
                              (self.S[r],self.S.index(r))}
                    if landed.isdisjoint(R):
                        pair = u,v
                        break
            swaps.append(pair)
        K = R,swaps,c.actions(self.S,R,swaps)
        rows = []
        for i,plain in enumerate(text):
            segment = plain[self.f-1:None if verify else 50]
            g,end,_ = c.encode(segment,self.B,self.d,K)
            if verify:
                assert c.physical(segment,self.B,self.d,self.S,K)==(g,end)
            rows.append([m.TAIL[i],66,5][:self.f]+g)
        assert all(r[1:3]==[66,5] and not c.V.has_double(r[1:]) for r in rows)
        assert c.W.shared_prefix(rows)==c.W.SPRE
        return rows,tries,moved


def generate():
    start = time.monotonic()
    toy_checks = toy()
    print('toy',toy_checks,flush=True)
    stats = []
    screen = Screen()
    for lang,q in c.STRATA:
        for i,label in enumerate(c.LABELS[:24]):
            h = Header(lang,q,i)
            tries = moved = 0
            values = []
            for phase,n in [('ref',1999),('check',199)]:
                rand = c.rng('header',lang,q,label,phase)
                v = []
                for k in range(n):
                    rows,nt,swap = h.draw(rand,k%100==0)
                    o = screen.run('conditional',rows,c.BASE,n=0)
                    assert o['den']==[50918,56134]
                    tries+=nt
                    moved+=swap
                    v.append(max(o['scaled'][:24]))
                values.append(sorted(v))
            ref,own = values
            # Only the lower tail through rank 20 is needed for decisions.
            stats.append([lang,q,label,tries,moved,sum(bisect.bisect_right(ref,x)<20 for x in own),
                         ref[0],ref[19],ref[99],ref[999],ref[-1],ref[:20]])
            if len(stats)%4==0:
                print(len(stats),round(time.monotonic()-start,1),flush=True)
    screen.close()
    m.dump('conditional.json',dict(toys=toy_checks,rows=stats))
    print('elapsed',time.monotonic()-start)


def evaluate():
    stats = json.loads((c.OUT/'conditional.json').read_text())['rows']
    obs = json.loads((c.OUT/'eyes.json').read_text())
    target = max(obs['scaled'][:24])
    def rejected(v):
        return all(v<r[7] for r in stats)
    for name in ['batch','power']:
        with (c.OUT/(name+'.tsv')).open() as f:
            obs = [int(r['num'])*(50918*56134//int(r['den'])) for r in csv.DictReader(f,delimiter='\t')
                   if name=='batch' or r['tag'].startswith('U')]
        print(name,len(obs),sum(map(rejected,obs)))
    print('target maximum rank (21 means >20)',max(1+bisect.bisect_right(r[-1],target) for r in stats),
          'own',sum(r[5] for r in stats),'attempts',sum(r[3] for r in stats),
          'moved',sum(r[4] for r in stats))
    for lang,q in c.STRATA:
        part = [r for r in stats if r[:2]==[lang,q]]
        scale = 50918*56134
        print(lang,q,sum(r[5] for r in part),min(r[6] for r in part)/scale,
              min(r[9] for r in part)/scale,max(r[9] for r in part)/scale)


if __name__=='__main__':
    {'generate':generate,'evaluate':evaluate}[sys.argv[1]]()
