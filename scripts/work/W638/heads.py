"""Supplied-weight head-only challenge, disjoint development seeds."""
from draws import *
import certificate
from collections import Counter
import time,math


def draw(starts,lang,salt):
    seed=['W638',salt,lang,starts.band[0]]
    r=rng_for(*seed,'seeds')
    a,b=r.choice(running.A),r.randint(1,8)
    for c in proposals(starts,seed):
        key=[a,b,c['plain'][0][0]]
        w=emit(c['plain'],key)
        if samples.full(w):
            packet_shape(w)
            return c['plain'],key,c['proposal']
    raise samples.Exhausted('Full-support cap')


def select(plain,tables,stats,full):
    best=-math.inf
    top=[]
    tails=[b[1:] for b in plain]
    for l,n in running.PALETTES.items():
        fixed=[running.term(q,n,tables[l]) for b in tails for q in zip(b,b[1:],b[2:],b[3:])]
        for h in range(29):
            extra=[running.term((h,*b[:3]),n,tables[l]) for b in tails]
            v=math.fsum(fixed+extra)/1000
            if v>best:top=[];best=v
            if v==best:top.append((l,h))
    lang=top[0][0]
    full=full or len(top)>1
    best=(0,1)
    exact=[]
    for table in stats:
        if not full and table[0]!=lang:continue
        n,d=certificate.likelihood(list(map(bytes,tails)),table) if full else (1,1)
        for h in range(29):
            x,y=certificate.likelihood([bytes([h]+b[:3]) for b in tails],table)
            x*=n;y*=d
            delta=x*best[1]-y*best[0]
            if delta>0:exact=[];best=x,y
            if delta>=0:exact.append((table[0],h))
    return top,full,top==exact


def main():
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    stats=list(certificate.arguments(books))
    results=[]
    for lang in ('EN','FI'):
        for band in DEVELOPMENT:
            starts=samples.Starts(books[lang],band)
            hist=Counter()
            confusion=Counter()
            examples={}
            for j in range(1024):
                try:
                    plain,key,n=draw(starts,lang,'head-risk-'+str(j))
                except samples.Exhausted as e:
                    hist['exhausted']+=1
                    examples.setdefault('exhausted',[j,str(e)])
                    continue
                hist['proposals']+=n
                top,full,ok=select(plain,tables,stats,j<16)
                hist['full_checks']+=full
                hist['disagree']+=not ok
                hist['language_change']+=top[0][0]!=lang
                heads=sorted({h for l,h in top})
                state='tie' if len(heads)>1 else 'exact' if heads==[key[-1]] else 'wrong'
                hist[state]+=1
                confusion[str((key[-1],state))]+=1
                examples.setdefault(state,[j,key,top])
            print(lang,band.start,hist,flush=True)
            results.append(dict(lang=lang,start=band.start,hist=hist,confusion=confusion,examples=examples))
    write(OUT/'heads.json',dict(cpu=time.process_time()-start,data=results))


if __name__=='__main__':main()
