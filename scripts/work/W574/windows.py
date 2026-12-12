"""Feed development runos and check witnesses using both physical codecs."""
import subprocess,time,resource
from draws import *

start = time.process_time()
books,_,_ = sources()
lines,labels = [],[]
for lang,size in [('EN',26),('FI',29)]:
    for band in DEVELOPMENT:
        lines.append(f'{len(band)} {size}')
        for k in band:
            row = books[lang][k]
            lines.append(' '.join(map(str,[len(row),*row])))
        labels.extend([(lang,band)]*(1+(size==26)))
output = subprocess.check_output([BULK/'windows'],input='\n'.join(lines),text=True)
print(output)
assert len(output.splitlines())==len(labels)
rows = []
for (lang,band),line in zip(labels,output.splitlines()):
    lim,n12,z12,n48,z48,longest,fewest,*rest = map(int,line.split())
    for n,total in [(24,n12),(96,n48)]:
        assert total==4032*sum(len(books[lang][k])-n for k in band)
    witnesses = []
    for length,bad,fields in [(longest,0,rest[:6]),(48,fewest,rest[6:])]:
        k,i,a,b,c,d = fields
        row = list(books[lang][band[k]][i-1:i+2*length])
        assert len(row)==1+2*length
        wire = emit([row],(a,b,row[0]))
        other = audit.invert(wire,(c,d,row[0]))
        assert audit.forward(other,(c,d,row[0]))==wire
        assert running.restore(running.ranks(wire)[0],(c,d))==other[0][1:]
        assert sum(max(x,y)>=lim for x,y in zip(other[0][1::2],other[0][2::2]))==bad
        witnesses.append([band[k],i,a,b,c,d])
    rows.append(dict(language=lang,band=band.start,limit=lim,n12=n12,amb12=z12,n48=n48,
                     amb48=z48,longest=longest,fewest=fewest,witnesses=witnesses))
r = resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'windows.json',dict(rows=rows,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
