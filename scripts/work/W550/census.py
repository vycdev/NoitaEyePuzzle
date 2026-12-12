"""Recombine the exact marginal distributions with integer counts."""
import subprocess
from support import *

def native(s,timeout=None):
    z=[v for i,v in enumerate(s) if i in (0,len(s)-1) or s.count(v)>1]
    packet=[len(z)]+[sorted(set(z)).index(v) for v in z]
    lines=subprocess.check_output(['generated/work_W550/halves'],
         input=' '.join(map(str,packet))+'\n',text=True,timeout=timeout).splitlines()
    g,m,l,r,t=lines[0].split()
    div=math.prod(math.factorial(k) for k in Counter(zip(s,s[1:])).values())
    h={}
    for line in lines[1:]:
        a,b,v=map(int,line.split())
        assert v%div==0
        h[a,b]=v//div
    assert sum(h.values())==count(s)==int(m)//div and quad(s) in h
    return h,dict(groups=int(g),left=int(l),right=int(r),seconds=float(t),parallel=div)

def main():
    start=time.monotonic()
    x,_,runs=load()
    obs=[x[p][a:b] for p,a,b in runs]
    rows=json.loads((OUT/'support.json').read_text())['rows']
    for s,row in zip(obs,rows):
        if row['size']==1: continue
        print(row['panel'],row['size'],flush=True)
        try:
            h,meta=native(s,max(.001,2400-(time.monotonic()-start)))
        except subprocess.TimeoutExpired:
            print("Full support UNKNOWN at 2400 seconds. Skip combine.py.")
            return
        if 'hist' in row: assert row['hist']==histogram(h)
        row.update(meta)
        row.update(hist=histogram(h))
        print(meta,len(h),flush=True)
    (Path('generated/work_W550')/'hist.json').write_text(json.dumps(rows)+'\n')
    print(time.monotonic()-start)
if __name__=='__main__': main()
