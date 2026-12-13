import math
import subprocess
from draws import *

def main():
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    for lang in ['EN','FI']:
        book=books[lang]
        for band in DEVELOPMENT:
            data=''
            costs={}
            for r in band:
                t=book[r]
                c=[0]*3+[math.ceil(-1e6*running.term(tuple(t[i-3:i+1]),samples.PALETTES[lang],
                                                        tables[lang])) for i in range(3,len(t))]
                costs[r]=c
                data+=f'{r} {len(t)} '+' '.join(map(str,t))+' '+' '.join(map(str,c))+'\n'
            raw=subprocess.check_output([BULK/'cost'],input=data,text=True)
            worst=[]
            todo=[]
            for row in raw.splitlines():
                if row.startswith('U'):
                    todo.append(list(map(int,row.split()[1:])))
                elif row.startswith('P'):
                    delta,r,s,a,b,i=map(int,row.split()[1:])
                    n=sorted(LENGTHS)[len(worst)]
                    x=list(book[r][s:s+n])
                    wire=emit([x],(*running.PAIRS[a],x[0]))
                    y=audit.invert(wire,(*running.PAIRS[b],0))[0]
                    bad=sum(max(y[j-3:j+1])>=29 for j in range(4,i+1))
                    assert sum(costs[r][s+3:s+n])-20723265*bad==delta
                    worst.append([delta,r,s,a,b,i])
                else:
                    _,pairs,steps,u,cpu=row.split()
            assert int(pairs)==4032*sum(len(book[r])-97 for r in band)
            assert int(u)==len(todo)
            print(lang,band.start,[w[0] for w in worst],u,cpu,flush=True)
            write(OUT/f'cost{lang}{band.start}.json',dict(peaks=worst,pairs=int(pairs),
                  steps=int(steps),unresolved=todo,cpu=float(cpu)))

if __name__=='__main__':
    main()
