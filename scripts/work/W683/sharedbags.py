import csv
from time import perf_counter
import subprocess
from collections import Counter
from bags import packets, GEN, OUT, save


def main():
    before=perf_counter()
    feed=[' '.join([k.name(),*(v[3-start:].hex() for v in lines)]) for k,start,lines in packets()]
    with (OUT/'sharedbags.csv').open('w') as stream:
        subprocess.run([GEN/'sharedbags'],input='\n'.join(feed)+'\n',text=True,check=True,stdout=stream)
    rows=list(csv.DictReader((OUT/'sharedbags.csv').open()))
    assert len(rows)==624
    info=dict(finite=511**2,hidden_plants=64)
    unresolved={r['setting'] for r in csv.DictReader((OUT/'weights.csv').open())
                if int(r['lower'])<=37}
    for mode in ('common','fresh'):
        data=[int(r['lower']) for r in rows if r['initial']==mode]
        info[mode]=dict(bounds=Counter(data),
                        unresolved_unexcluded=sum(r['setting'] in unresolved and int(r['lower'])<=37
                                                  for r in rows if r['initial']==mode),
                        budgets=[sum(b<=37+9*n for b in data) for n in range(4)])
    info['seconds']=perf_counter()-before
    save('sharedbags.json',info)
    print(info)


if __name__=='__main__':
    main()
