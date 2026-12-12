"""Bound the gain from any one cut using even natural segments."""
import itertools,math,time,resource,subprocess
from draws import *

start=time.process_time()
books,counts,replay=sources()
lines=[]
worst={}
for lang in ['EN','FI']:
    n,f,c=replay[lang]
    lines.append(str(n))
    worst[lang]=math.ceil(math.log(max(c.values())+n)*1e6)
    def entry(q):
        return round(1e6*math.log((1+f[q])/(n+c[q[:3]])))
    lines.append(' '.join(str(entry(bytes(q))) for q in itertools.product(range(n),repeat=4)))
labels=[]
for idx,lang in enumerate(['EN','FI']):
    for band in DEVELOPMENT:
        labels.append((lang,band))
        lines.append(f'{idx} {len(band)}')
        for k in band:
            row=books[lang][k]
            lines.append(' '.join(map(str,[len(row),*row])))
raw=subprocess.check_output([BULK/'splice'],input='\n'.join(lines),text=True)
stream=iter(raw.splitlines())
maps=int(next(stream))
assert maps==910
tables=running.tables_for(counts)
rows=[]
for lang,band in labels:
    results={}
    for _ in range(maps*2):
        a,b,c,d,m,*vals=map(int,next(stream).split())
        key=(a,b,c,d,m)
        pieces=[(0,0,0)]*2+[tuple(vals[i:i+3]) for i in range(0,len(vals),3)]
        assert len(pieces)==68
        def combine(n,cut,arbitrary=False):
            # Pairs at clocks (1,2), ... . cut is first index on the right.
            left=0 if arbitrary else max(0,(cut-1)//2)
            right=(n-1)//2-cut//2
            assert right>=0
            remaining=n-3-max(0,2*left-3)-max(0,2*right-3)
            return (pieces[left][0]+pieces[right][0]+worst[lang]*remaining,cut,left,right)
        arms=[
            [max(combine(n,i) for i in range(1,n)) for n in LENGTHS],
            [combine(n,24) for n in LENGTHS],
            [combine(n,25) for n in LENGTHS],
            [max(combine(n,i,True) for i in range(1,26)) for n in LENGTHS]]
        for name,panels in zip(['any','cut24','cut25','arbitrary25'],arms):
            value=sum(p[0] for p in panels)
            if name not in results or value>results[name]['value']:
                used={k:pieces[k] for p in panels for k in p[2:] if k>=2}
                results[name]=dict(key=key,value=value,panels=panels,used=used)
    for record in results.values():
        a,b,c,d,m=record['key']
        for k,(v,j,i) in record['used'].items():
            x=list(books[lang][band[j]][i:i+2*k])
            w=emit([[0]+x],(a,b,0))
            y=audit.invert(w,(c,d,0))[0][1:]
            assert emit([[0]+y],(c,d,0))==w
            def score(row,l):
                return sum(round(running.term(q,running.PALETTES[l],tables[l])*1e6)
                           for q in zip(row,row[1:],row[2:],row[3:]))
            assert score(y,['EN','FI'][m])-score(x,lang)==v
    print(lang,band,{k:v['value'] for k,v in results.items()})
    rows.append(dict(language=lang,band=band.start,results=results))
assert next(stream,None) is None
r=resource.getrusage(resource.RUSAGE_CHILDREN)
write(OUT/'splice.json',dict(rows=rows,worst=worst,cpu=time.process_time()-start+r.ru_utime+r.ru_stime))
