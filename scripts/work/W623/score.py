"""Generate conservative score costs for both scorers."""
import math
from itertools import product
from windows import *


def costs(replay):
    for lang in ['EN','FI']:
        size,freq,ctx=replay[lang]
        for q in product(range(29),repeat=4):
            w=bytes(q)
            p=(1+freq[w])/(size+ctx[w[:3]]) if max(q)<size else 1e-9
            yield math.floor(-math.log(p)*1e6)


def make_input(rows):
    return b''.join(bytes(c+65 for c in r)+b'\n' for r in rows.values())


def main():
    start=time.process_time()
    books,_,replay=sources()
    data=(' '.join(map(str,costs(replay)))+'\n').encode()
    report={}
    for name,r in bands(books):
        raw=subprocess.check_output([BULK/'score',str(int(name.startswith('FI')))],
                                     input=data+make_input(r))
        lines=raw.decode().splitlines()
        assert lines[-1].startswith('END')
        fields=lines[-1].split()
        checked,refined,possible,worst,p,q,j,i,length,l,head=map(int,fields[1:-1])
        assert checked==4032*sum(len(s)-97 for s in r.values())
        src=list(r.values())[j][i:i+length]
        assert src[0]==head
        dst=bytes(audit.scan(audit.scan(src[1:],*KEYS[p],False),*KEYS[q],True))
        def value(t,lang):
            n,f,c=replay[lang]
            return sum(math.log((f[t[i:i+4]]+1)/(c[t[i:i+3]]+n)) if max(t[i:i+4])<n
                       else math.log(1e-9) for i in range(len(t)-3))
        diff=value(dst,['EN','FI'][l])-value(src,name[:2])
        assert worst/1e6-0.00028<=diff<=worst/1e6+1e-9
        row=dict(checked=checked,refined=refined,possible=possible,worst=worst,
                 example=[p,q,list(r)[j],i,length,l,head],actual=diff,unresolved=len(lines)-1,
                 cases=lines[:min(100,len(lines)-1)],native_cpu=float(fields[-1]))
        print(name,row,flush=True)
        report[name]=row
    write(OUT/'score.json',dict(cpu=time.process_time()-start,results=report))


if __name__=='__main__': main()
