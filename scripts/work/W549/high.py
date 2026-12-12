"""Minimum high-rank coverage for all synthetic translations."""
from collections import Counter
from native import compile_helper
import subprocess
import time
import trial
from support import signed_index


def main():
    start=time.perf_counter()
    target = compile_helper('high')
    lines=subprocess.check_output([str(target)],text=True).splitlines()
    assert len(lines)==20001
    result=dict(tiny=int(lines[0]))
    rows=[list(map(int,x.split())) for x in lines[1:]]
    for family,batch in [('D',rows[:10000]),('C',rows[10000:])]:
        checked=[v for v in batch if v[4]!=2]
        stats=dict(unique=len({v[0] for v in batch}),peak=max(v[3] for v in batch),
                   replay=Counter(v[4] for v in batch),printed={})
        for i,name in ((1,'cover83'),(2,'cover82'),(5,'pieces'),(6,'interior')):
            stats[name]=dict(sorted(Counter(v[i] for v in checked).items()))
        for k in (5555,-5555,4649,-4649,9194,-9194):
            row=batch[signed_index(family,k)]
            stats['printed'][k]=row[1:3] if row[4]!=2 else None
        result[family]=stats
        print(family,stats['unique'],stats['peak'],stats['replay'],stats['printed'])
        for key in ('cover82','cover83','pieces','interior'):
            h=stats[key]
            print(key,min(h),max(h),sum(v for k,v in h.items() if k>30))
    result['seconds']=time.perf_counter()-start
    trial.save(trial.OUT/'high.json',result)
    print(result['seconds'])


if __name__=='__main__':
    main()
