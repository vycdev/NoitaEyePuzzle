"""Export only the negative branch skeletons. No fitted settings."""
from base import *
import resource

if __name__=='__main__':
    start=time.monotonic();cpu=time.process_time()
    proc=subprocess.Popen([GEN/'proof','pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    name,ws,D=next(packets())
    cells=[]
    for deck,B in D.items():
        ev=traces(ws,B)[1]
        for label in patterns():
            lines=[f'82 83 134 {len(ev)} 0 0 5',' '.join(map(str,form(books()[label])))]
            lines.extend('%d %d %d'%e for e in ev)
            proc.stdin.write('\n'.join(lines)+'\n');proc.stdin.flush()
            v=proc.stdout.readline().split()
            assert v[0]=='no' and len(v[6:])==max(1,int(v[1]))
            cells.append([deck,label,list(map(int,v[6:]))])
    proc.stdin.close();assert proc.wait()==0
    child=resource.getrusage(resource.RUSAGE_CHILDREN)
    save('proof',dict(fields='deck book preorder_row_or_minus_one',rows=cells,
          cpu=time.process_time()-cpu+child.ru_utime+child.ru_stime,elapsed=time.monotonic()-start))
    print(len(cells),sum(len(row[-1]) for row in cells))
