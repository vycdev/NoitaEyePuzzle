"""Recount via replay594, relax all lengths to 136, and count only first 97 suffix ticks."""
import math
import subprocess
from draws import *

def main():
    books,_,replay=sources()
    for lang in ['FI','EN']:
        size,freq,ctx=replay[lang]
        for band in reversed(DEVELOPMENT):
            data=''
            book=books[lang]
            for r in band:
                t=book[r]
                logs=[math.log(ctx[t[i:i+3]]+size)-math.log(freq[t[i:i+4]]+1)
                      for i in range(len(t)-3)]
                targets=[math.ceil((math.fsum(logs[i:i+133])+0.1)/(9*math.log(10)))
                         for i in range(len(t)-97)]
                data+=f'{r} {len(t)} '+' '.join(map(str,t))+' '+' '.join(map(str,targets))+'\n'
            raw=subprocess.check_output([BULK/'confirm'],input=data,text=True)
            rows=raw.splitlines()
            _,total,steps,exceptions,cpu=rows.pop().split()
            assert int(total)==4032*sum(len(book[r])-97 for r in band)
            assert len(rows)==int(exceptions)
            upper=-0.1
            worst=None
            for row in rows:
                r,s,a,b,k=map(int,row.split())
                t=book[r][s:s+136]
                y=running.restore(running.mix(t[1:],running.PAIRS[a]),running.PAIRS[b])
                assert sum(max(y[i:i+4])>28 for i in range(94))==k
                for n in LENGTHS:
                    if n<=len(t):
                        true=math.fsum(math.log((1+freq[t[i:i+4]])/(size+ctx[t[i:i+3]]))
                                       for i in range(n-3))
                        delta=math.log(1e-9)*sum(max(y[i:i+4])>28 for i in range(n-4))-true
                        if delta>upper:
                            upper=delta
                            worst=[r,s,a,b,n]
            print(lang,band.start,exceptions,upper,worst,cpu,flush=True)
            write(OUT/f'confirm{lang}{band.start}.json',dict(total=int(total),steps=int(steps),
                    exceptions=int(exceptions),upper=upper,worst=worst,cpu=float(cpu)))

if __name__=='__main__':
    main()
