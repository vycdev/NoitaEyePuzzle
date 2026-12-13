from history import graph,matching,build
from draws import *
from windows import stream
import subprocess


def trial(x,i,j,graphs):
    p,q=running.PAIRS[i],running.PAIRS[j]
    u=audit.scan(x,*p,False)
    v=audit.scan(x,*q,False)
    pairs=sorted(set(zip(u,v)))
    if len(set(u))!=len(pairs) or len(set(v))!=len(pairs): return None
    match=matching([graphs[i][1][a]&graphs[j][1][b] for a,b in pairs])
    if match is None: return None
    left=build(graphs[i][0],{a:match[k] for k,(a,b) in enumerate(pairs)})
    right=build(graphs[j][0],{b:match[k] for k,(a,b) in enumerate(pairs)})
    assert running.mix(left+x,p)[-len(x):]==running.mix(right+x,q)[-len(x):]
    return left,right


def main():
    books=samples.audit_books()
    result=[]
    for sec in read(OUT/'signature.json'):
        lang=sec['language']
        book=books[lang]
        band=next(b for b in DEVELOPMENT if b.start==sec['band'])
        size=samples.PALETTES[lang]
        graphs=[graph(p,size) for p in running.PAIRS]
        raw=subprocess.check_output([BULK/'first'],input=str(size)+'\n'+stream(book,band),text=True)
        curve=[]
        for line in raw.splitlines():
            if line.startswith('peak'):
                k,r,s,i,j=map(int,line.split()[1:])
                x=list(book[r][s:s+k+1])
                witness=trial(x[:-1],i,j,graphs)
                assert witness is not None and trial(x,i,j,graphs) is None
                best=[k,r,s,i,j,witness]
            elif line.startswith('cpu'):
                cpu=float(line.split()[1])
            else:
                k,m,t=map(int,line.split())
                assert t==2016*sum(len(book[r])-k+1 for r in band)
                curve.append(m)
        for a,b in zip(*sec['data']):
            assert a['pairs']<=curve[a['length']-1]<=b['pairs']
        for k,r in read(OUT/'history.json')['results'][len(result)].items():
            assert curve[sec['data'][1][int(k)]['length']-1]==r['passed']
        print(lang,band.start,best[:5],curve[134],cpu,flush=True)
        result.append(dict(cpu=cpu,peak=best,curve=curve))
    write(OUT/'first.json',result)


if __name__=='__main__':
    main()
