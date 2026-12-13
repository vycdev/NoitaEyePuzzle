from draws import *
from rejoin import check
from collections import Counter

def main():
    before={(i,j):s for i,j,_,_,_,s,_ in read(OUT/'prune.json')['rows']}
    outcomes=[]
    for line in (BULK/'search.txt').read_text().splitlines():
        i,j,result,n,*x=map(int,line.split())
        if result==1:
            assert before[i,j] and len(x)>6
            a,b=running.PAIRS[i],running.PAIRS[j]
            y=check(a,b,x)
            assert check(b,a,y)==x
        else:
            assert not x
            y=[]
        outcomes.append([i,j,result,n,x,y])
    assert [(i,j) for i,j,*_ in outcomes]==[(i,j) for i,j,_,x,y in read(OUT/'rejoin.json')['rows'] if not x]
    print(Counter((s,len(x),bool(before[i,j])) for i,j,s,n,x,y in outcomes))
    write(OUT/'search.json',outcomes)
if __name__=='__main__':
    main()
