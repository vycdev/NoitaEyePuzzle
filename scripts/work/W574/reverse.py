"""Independent data and witness checks for reverse.cpp."""
from draws import *
import math,itertools,subprocess,resource,time

start=time.process_time()
books,counts,replay=sources()
lines=[]
for lang in ['EN','FI']:
    n,f,c=replay[lang]
    lines.append(str(n))
    def entry(q):
        return round(1e6*math.log((1+f[q])/(n+c[q[:3]])))
    lines.append(' '.join(str(entry(bytes(q))) for q in itertools.product(range(n),repeat=4)))
ref=read(OUT/'bound.json')['rows']
for record in ref:
    lang=record['language']
    band=next(s for s in DEVELOPMENT if s.start==record['band'])
    lines.append(' '.join(map(str,[int(lang=='FI'),len(band),*record['joint'][0][:5]])))
    for k in band:
        x=books[lang][k]
        lines.append(' '.join(map(str,[len(x),*x])))
raw=subprocess.check_output([BULK/'reverse'],input='\n'.join(lines),text=True)
assert len(raw.splitlines())==4
rows=[]
for record,line in zip(ref,raw.splitlines()):
    num,den,a,b,c,d,m,k,i,n,*vals=map(int,line.split())
    assert vals[:9]==[x[-1] for x in record['panel']]
    assert vals[9:]==[x[-1] for x in record['joint']]
    lang=record['language']
    runo=k+record['band']
    body=list(books[lang][runo][i:i+n])
    w=emit([body],(a,b,body[0]))
    y=audit.invert(w,(c,d,0))[0][1:]
    assert audit.forward([[0]+y],(c,d,0))==w
    tables=running.tables_for(counts)
    def terms(row,l):
        return [running.term(q,running.PALETTES[l],tables[l])
                for q in zip(row,row[1:],row[2:],row[3:])]
    v=terms(y,['EN','FI'][m])
    assert den==v.count(running.PENALTY)
    assert num==sum(round(z*1e6) for z in v if z!=running.PENALTY)-sum(
        round(z*1e6) for z in terms(body,lang))
    rows.append(dict(language=lang,band=record['band'],maxima=vals,witness=[a,b,c,d,m,runo,i,n],
                     numerator=num,denominator=den,critical=num/den/1e6))
    print(rows[-1])
r=resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'reverse.json',dict(rows=rows,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
