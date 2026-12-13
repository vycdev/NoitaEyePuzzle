from cycle import capped
from rejoin import check
from draws import *
import subprocess

def main():
    misses={(i,j) for i,j,n,k,s,x,y in read(OUT/'subset.json')['rows'] if not x}
    data=[]
    for i,j,e in capped():
        if (i,j) in misses:
            data.append([i,j,2000000]+[r.get(x,-1) for r in e for x in range(29)])
    for i,j,_,x,y in read(OUT/'rejoin.json')['rows']:
        if x:
            data.append([i,j,2000]+[(a*u+b)%82 for a,b in (running.PAIRS[i],running.PAIRS[j])
                                   for u in range(29)])
    text=''.join(' '.join(map(str,row))+'\n' for row in data)
    child=subprocess.Popen([BULK/'opposite'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    # Use communicate to avoid pipe backpressure with long control runs.
    out,_=child.communicate(text)
    assert child.returncode==0
    rows=[]
    for line,row in zip(out.splitlines(),data):
        i,j,l,r,done,*x=map(int,line.split())
        assert [i,j]==row[:2]
        y=[]
        if x:
            a,b=running.PAIRS[i],running.PAIRS[j]
            y=check(a,b,x)
            assert check(b,a,y)==x
        if row[2]==2000:
            assert x or not done
        else:
            print(i,j,l,r,done,len(x))
        rows.append([i,j,l,r,done,x,y])
    assert len(rows)==len(data)
    print(sum(bool(x) for *_,x,y in rows[7:]))
    write(OUT/'opposite.json',rows)

if __name__=='__main__':
    main()
