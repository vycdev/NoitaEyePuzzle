from draws import *
from trails import KEYS
from collections import Counter
import math

books,counts,_=sources()
tables=running.tables_for(counts)
lens=sorted(LENGTHS)
assert (BULK/'corrected').read_bytes()==(BULK/'direct').read_bytes()
summary=[]
with (BULK/'corrected').open() as f:
    for l in ['EN','FI']:
        for band in DEVELOPMENT:
            starts=[sum(len(books[l][r])-n+1 for r in band) for n in lens]
            a,b=Counter(),Counter()
            refined,weak=[0]*9,[0]*9
            worst=[-10000]*9
            combined=None
            delays=[None,None]
            steps=0
            unresolved=[]
            for k,p in enumerate(KEYS):
                for j,q in enumerate(KEYS):
                    if j==k:continue
                    line=f.readline().split()
                    assert line[:4]==[l,str(band.stop-1),str(k),str(j)]
                    data=list(map(int,line[4:]))
                    steps+=data[0]
                    for h,hist in enumerate((a,b)):
                        values=data[1+98*h:99+98*h]
                        assert sum(values)==starts[0]
                        hist.update({i:v for i,v in enumerate(values,1) if v})
                        d,r,i=data[197+3*h:200+3*h]
                        assert d==max(t for t,x in enumerate(values,1) if x)
                        if not delays[h] or delays[h][0]<d:
                            delays[h]=(d,r,i,p,q)
                    total=0
                    for u,n in enumerate(lens):
                        m,w,v,r,i=data[203+5*u:208+5*u]
                        refined[u]+=m
                        weak[u]+=w
                        worst[u]=max(worst[u],v)
                        total+=v
                        if w:
                            x=books[l][r][i:i+n]
                            z=audit.scan(x[1:],*p,False)
                            y=audit.scan(z,*q,True)
                            def score(row,lang):
                                size=running.PALETTES[lang]
                                return math.fsum(running.term(w,size,tables[lang])
                                      for w in zip(row,row[1:],row[2:],row[3:]))
                            adv=max(score([g]+y,s) for s in tables for g in range(29))-score(x,l)
                            assert v-2*n<=adv*1e6<=v
                    combined=max(combined or (total,p,q),(total,p,q))
                    if total>-10000:unresolved.append((p,q,total))
            for h,(d,r,i,p,q) in enumerate(delays):
                x=list(books[l][r][i:i+98])
                w=audit.forward([x],(*p,x[0]))
                y=audit.invert(w,(*q,x[0]))[0]
                assert emit([x],(*p,x[0]))==emit([y],(*q,x[0]))==w
                assert d==next((t for t in range(1,98) if (y[t]>=29 if h else y[t]!=x[t])),98)
            summary.append(dict(language=l,band=list(band),starts=starts,wrong=a,bad=b,steps=steps,
                                refined=refined,weak=weak,worst=worst,combined=combined,
                                unresolved=unresolved,delays=delays))
            print(l,starts[0],delays,refined,weak,combined,len(unresolved))
    assert not f.readline()
write(OUT/'windows.json',summary)
