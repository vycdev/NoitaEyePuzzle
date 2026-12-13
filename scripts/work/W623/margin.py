"""Feed independent tables and replay each extremum with direct and strip codecs."""
from array import array
from itertools import product
from windows import *
from struct import pack


def main():
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    data=bytearray()
    for a,b in KEYS:
        for t in range(1,42):
            data.extend(audit.chart(a,b,t%41))
    for lang,n in [('EN',26),('FI',29)]:
        data.extend(array('d',(-running.term(q[::-1],n,tables[lang])
                               for q in product(range(32),repeat=4))).tobytes())
    for name,r in bands(books):
        data.append(len(r))
        for s in r.values():
            data.extend(pack('i',len(s))+s)
    proc=subprocess.Popen([BULK/'margin'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    proc.stdin.write(data)
    proc.stdin.close()
    out={}
    for name,r in bands(books):
        line=proc.stdout.readline().decode().split()
        assert line[0]=='B' and int(line[2])==4032*sum(len(s)-97 for s in r.values())
        cases=[]
        for size in LENGTHS:
            g,*indices=proc.stdout.readline().decode().split()
            p,q,l,j,i=map(int,indices)
            if p==-1:
                assert float(g)==150
                cases.append(None)
                continue
            src=list(r.values())[j][i:i+size]
            wire=emit([src],(*KEYS[p],src[0]))
            assert audit.forward([src],(*KEYS[p],src[0]))==wire
            dst=audit.invert(wire,(*KEYS[q],0))[0][1:]
            assert running.restore(running.ranks(wire)[0],KEYS[q])==dst
            assert emit([[0]+dst],(*KEYS[q],0))==wire
            def value(t,lang):
                n,f,c=replay[lang]
                t=bytes(t)
                return running.math.fsum(running.math.log((f[t[i:i+4]]+1)/(c[t[i:i+3]]+n))
                    if max(t[i:i+4])<n else running.PENALTY for i in range(len(t)-3))
            gap=value(src,name[:2])-value(dst,['EN','FI'][l])
            assert abs(gap-float(g))<1e-6
            cases.append([gap,p,q,l,list(r)[j],i])
        out[name]=dict(checks=int(line[2]),evaluated=int(line[3]),cpu=float(line[4]),cases=cases)
        print(name,line,min((x[0] for x in cases if x),default=150),flush=True)
    assert proc.wait()==0
    write(OUT/'margin.json',dict(cpu=time.process_time()-start,results=out))


if __name__=='__main__': main()
