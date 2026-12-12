"""Independent assessment of segment gains and omitted term bounds."""
import math,itertools,subprocess,resource,time
from draws import *

start=time.process_time()
books,counts,replay=sources()
tables=running.tables_for(counts)
lines=[]
for lang,n in running.PALETTES.items():
    lines.append(str(n))
    lines.append(' '.join(str(round(running.term(q,n,tables[lang])*1e6))
                          for q in itertools.product(range(n),repeat=4)))
ref=read(OUT/'splice.json')
for row in ref['rows']:
    lang=row['language']
    band=next(s for s in DEVELOPMENT if s.start==row['band'])
    lines.append(f'{int(lang=="FI")} {len(band)}')
    for k in band:
        x=books[lang][k]
        lines.append(' '.join(map(str,[len(x),*x])))
    lines.append(str(ref['worst'][lang]))
raw=subprocess.check_output([BULK/'tight'],input='\n'.join(lines),text=True)
stream=iter(raw.splitlines())
extremes=[list(map(int,next(stream).split())) for _ in range(4)]
rows=[]
for row in ref['rows']:
    gains=[list(map(int,next(stream).split())) for _ in range(98)]
    for i,name in enumerate(['any','cut24','cut25','arbitrary25']):
        assert gains[2*i][0]==row['results'][name]['value'],(name,gains[2*i],row['results'][name])
    bounds={z:gains[z] for z in range(1,98,2)}
    length=max(z for z,g in bounds.items() if g[0]<-2000)
    print(row['language'],row['band'],length,bounds[25],bounds[length])
    rows.append(dict(language=row['language'],band=row['band'],bounds=bounds,guaranteed=length))
assert next(stream,None) is None
r=resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'tight.json',dict(rows=rows,extremes=extremes,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
