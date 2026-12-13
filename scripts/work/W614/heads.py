"""Simulate head selection conditional on development coefficient separation."""
from draws import *
import certificate
from collections import Counter
import math,time

def make(starts,lang,salt):
    seed=['W614',salt,lang,starts.band[0]]
    r=rng_for(*seed,'seeds')
    a,b=r.choice(running.A),r.randint(0,7)
    for c in proposals(starts,seed):
        key=[a,b,c['plain'][0][0]]
        w=emit(c['plain'],key)
        if samples.full(w):
            packet_shape(w)
            return c['plain'],key,w,c['proposal']
    raise samples.Exhausted('Full-support cap')

def winners(text,tables,counts):
    top=-math.inf
    best=(0,1)
    exact=[]
    ties=[]
    tails=[b[1:] for b in text]
    for lang,size in running.PALETTES.items():
        fixed=[running.term(q,size,tables[lang]) for b in tails for q in zip(b,b[1:],b[2:],b[3:])]
        base=certificate.likelihood(list(map(bytes,tails)),counts[lang])
        for h in range(29):
            extra=[running.term((h,*b[:3]),size,tables[lang]) for b in tails]
            v=math.fsum(fixed+extra)/1000
            if v>top:
                top=v
                ties=[]
            if v==top:ties.append((h,lang))
            n,d=certificate.likelihood([bytes([h]+b[:3]) for b in tails],counts[lang])
            n*=base[0]
            d*=base[1]
            diff=n*best[1]-best[0]*d
            if diff>0:
                best=(n,d)
                exact=[]
            if diff>=0:exact.append((h,lang))
    return sorted(ties),sorted(exact),top

def main():
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    stats={t[0]:t for t in certificate.arguments(books)}
    report=[]
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            starts=samples.Starts(books[lang],band)
            mode=max(range(29),key=lambda h:len(starts.eligible(h,max(LENGTHS))))
            counts=Counter()
            checks={}
            disagreements=[]
            confusion=Counter()
            for i in range(1024):
                try:
                    text,key,w,attempt=make(starts,lang,'head-'+str(i))
                except samples.Exhausted:
                    counts['exhausted']+=1
                    continue
                ties,exact,top=winners(text,tables,stats)
                if ties!=exact:disagreements.append([i,ties,exact])
                counts['mode_hits']+=key[2]==mode
                counts['redraw']+=attempt>1
                counts['eligible']+=1
                if len({h for h,m in ties})!=1:result='abstain'
                else:
                    h,m=ties[0]
                    counts['lang_hits']+=m==lang
                    result='exact' if h==key[2] else 'miss'
                    confusion[str(key[2])+','+str(h)]+=1
                    if result=='miss':
                        new=[[h]+b[1:] for b in text]
                        assert w==audit.forward(text,key)==audit.forward(new,key[:2]+[h])==emit(new,key[:2]+[h])
                        assert hamming(text,new)==9
                counts[result]+=1
                if result not in checks:
                    out=running.solve(w,tables)
                    audit.verify(w,out,replay)
                    assert out['best']==top and out['winners']==[key[:2]+[h] for h in sorted({h for h,m in ties})]
                    checks[result]=[i,key,ties]
            print(lang,band.start,mode,counts,len(disagreements),flush=True)
            report.append(dict(mode=mode,counts=counts,checks=checks,confusion=confusion,disagreements=disagreements))
    write(OUT/'heads.json',dict(records=report,cpu=time.process_time()-start))

if __name__=='__main__':main()
