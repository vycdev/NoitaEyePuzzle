from draws import *
import subprocess
import time
from collections import Counter

start=time.process_time()
books=sources()[0]
data=''.join(f"{l} {i} "+''.join(chr(65+x) for x in t[i])+'\n'
             for l,t in books.items() for i in range(17,26))
lines=subprocess.check_output([BULK/'windows'],input=data,text=True).splitlines()
summary={}
for line in lines:
    tag,*values=line.split()
    if tag=='cpu':
        cpu=float(values[0])
        break
    assert tag in ('worst','pair')
    mode,band,*v=map(int,values)
    lang=['EN','FI'][band//2]
    band_id=DEVELOPMENT[band%2]
    key=lang+str(band_id.start)+('order','wire')[mode]
    if tag=='worst':
        d,r,k,a,b=v
        row=books[lang][r][k:k+98]
        order=[]
        for weight in [a,b]:
            t=[]
            z=audit.scan(row[1:],1,weight,False,t)
            order.append(z if mode else t[1:])
        assert next(i for i,(x,y) in enumerate(zip(*order),1) if x!=y)==d
        for tie in range(1,9):
            old,new=[emit([row],(tie,w,row[0]))[0] for w in [a,b]]
            if mode:
                assert old[:d]==new[:d] and old[d]!=new[d]
        summary[key]=dict(worst=v,pairs={},starts=[sum(len(books[lang][i])-n+1 for i in band_id)
                                                  for n in LENGTHS])
    else:
        a,b,*counts=v
        assert not any(counts[:10])
        assert sum(counts[9:])==summary[key]['starts'][0]
        summary[key]['pairs'][str((a,b))]=counts[9:]
for k,v in summary.items():
    assert len(v['pairs'])==28
    hist=list(map(sum,zip(*v['pairs'].values())))
    assert max(i for i,c in enumerate(hist) if c)==v['worst'][0]
    v['quantiles']=[next(i for i in range(len(hist)) if sum(hist[:i+1])>=p*sum(hist))
                    for p in [.5,.9,.99,.999]]
    print(k,v['starts'][0],sum(v['starts']),v['quantiles'],v['worst'])
write(OUT/'windows.json',dict(data=summary,cpu=cpu,driver_cpu=time.process_time()-start))
