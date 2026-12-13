"""Run disjoint command ranges. Two parallel processes at most."""
from joint import packet
from pathlib import Path
import time,subprocess,sys

if __name__=='__main__':
    lo,hi = map(int,sys.argv[1:3])
    data,a,b,c = packet()
    start=time.monotonic()
    work=Path('generated/work_W601')/f'part{lo}.txt'
    with work.open('w') as f:
        subprocess.run(['generated/work_W601/joint',str(lo),str(hi)],input=data,text=True,stdout=f,check=True)
    print(lo,hi,time.monotonic()-start)
