from local import candidates, by_tuples, by_values, BULK, OUT, load_books, menu, replay
import subprocess, time, json
from collections import Counter

def run(cases):
    lines=[' '.join(map(str,[len(y),s,*a,*b,*y])) for a,b,s,y,w in cases]
    data=subprocess.check_output([BULK/'fast'],input='\n'.join(lines),text=True)
    records=[list(map(int,l.split())) for l in data.splitlines()]
    assert len(records)==len(cases)
    return records

def main():
    start=time.monotonic()
    ctrl=[(u,v,s,replay(book[1][10:40],name,False),30)
          for book in load_books().values() for name,(u,v,s,h) in menu() if h=='x']
    assert all(x==y==1 for x,n,y,m in run(ctrl))
    cases=candidates()
    print(len(cases),flush=True)
    records=run([case for j,i,t,case in cases])
    counts=Counter()
    possible=set()
    yes=set()
    for (j,i,t,case),(x,n,y,m) in zip(cases,records):
        assert x==y or -1 in (x,y)
        counts[str((x,y))]+=1
        if x!=0 or y!=0:possible.add((j,i))
        if x==y==1:yes.add((j,i))
    def dist(pairs):
        return Counter(Counter(j for j,i in pairs).values())
    result=dict(K=len(ctrl),windows=len(cases),counts=counts,possible=dist(possible),yes=dist(yes),
                max_nodes=[max(col) for col in list(zip(*records))[1::2]],
                seconds=time.monotonic()-start)
    print(result,flush=True)
    (OUT/'fast.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    main()
