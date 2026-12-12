"""Prove a sufficient condition for all admissible development packets."""
import itertools,math,time,resource,subprocess
from draws import *

start = time.process_time()
books,counts,replay = sources()
tables = running.tables_for(counts)
lines = []
for lang,n in running.PALETTES.items():
    lines.append(str(n))
    lines.append(' '.join(str(round(running.term(q,n,tables[lang])*1e6))
                          for q in itertools.product(range(n),repeat=4)))
labels = []
for idx,lang in enumerate(['EN','FI']):
    for band in DEVELOPMENT:
        labels.append((lang,band))
        lines.append(f'{idx} {len(band)}')
        for k in band:
            row = books[lang][k]
            lines.append(' '.join(map(str,[len(row),*row])))
raw = subprocess.check_output([BULK/'bound'],input='\n'.join(lines),text=True)
stream = iter(raw.splitlines())
maps = int(next(stream))
assert maps==len({tuple(running.restore(running.mix([1,0,0,1],p),q))
                 for p in running.PAIRS for q in running.PAIRS if p!=q})
rows = []
for lang,band in labels:
    allmaps = {}
    for j in range(2*maps):
        a,b,c,d,m,*values = map(int,next(stream).split())
        key = a,b,c,d,m
        tag = tuple(running.restore(running.mix([1,0,0,1],(a,b)),(c,d))),m
        assert tag not in allmaps and len(values)==36
        allmaps[tag] = (key,[values[i:i+4] for i in range(0,36,4)])
    def verify(z,r):
        (a,b,c,d,m),vs = r
        gain,ub,k,i = vs[z]
        text = list(books[lang][band[k]][i:i+LENGTHS[z]])
        wire = emit([text],(a,b,text[0]))
        v = audit.invert(wire,(c,d,0))[0]
        assert audit.forward([v],(c,d,0))==wire
        def terms(row,l):
            size,freq,ctx = replay[l]
            t = bytes(row)
            for s in range(len(t)-3):
                q = t[s:s+4]
                yield math.log((freq[q]+1)/(ctx[q[:3]]+size) if max(q)<size else 1e-9)
        rival = list(terms(v[1:],['EN','FI'][m]))
        true = list(terms(text,lang))
        assert gain==sum(round(x*1e6) for x in rival)-sum(round(x*1e6) for x in true)
        assert abs(gain/1e6-(math.fsum(rival)-math.fsum(true)))<.00014
        assert gain<=ub
        return [a,b,c,d,m,band[k],i,gain]
    best = max(allmaps.values(),key=lambda r:sum(x[0] for x in r[1]))
    weak = max(sum(x[1] for x in v) for _,v in allmaps.values())
    panels = [verify(z,max(allmaps.values(),key=lambda r:r[1][z][0])) for z in range(9)]
    joint = [verify(z,best) for z in range(9)]
    rows.append(dict(language=lang,band=band.start,panel=panels,joint=joint,
                     high=sum(v[-1] for v in joint),loose=weak,
                     digest=digest(dumps(list(allmaps.values())))))
    print(lang,band,maps,rows[-1]['high'],weak,[v[-1] for v in panels])
assert next(stream,None) is None
r = resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'bound.json',dict(maps=maps,rows=rows,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
