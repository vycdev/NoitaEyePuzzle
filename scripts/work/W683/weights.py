import csv
from time import perf_counter
from collections import Counter
import subprocess
from bags import packets, GEN, OUT, save


def main():
    before=perf_counter()
    cases={r['setting'] for r in csv.DictReader((OUT/'bags.csv').open())
           if r['rule']=='partial' and int(r['lower'])<=37}
    assert len(cases)==51
    feed=[' '.join([k.name(),*(v[3-start:].hex() for v in lines)])
          for k,start,lines in packets() if k.name() in cases]
    with (OUT/'weights.csv').open('w') as stream:
        subprocess.run([GEN/'weights'],input='\n'.join(feed)+'\n',text=True,check=True,stdout=stream)
    rows=list(csv.DictReader((OUT/'weights.csv').open()))
    assert len(rows)==len(cases)
    for r in rows:
        if r['status']=='checked':
            weights=list(map(int,r['weights'].split()))
            assert len(weights)==82 and min(weights)>=0 and sum(weights)==int(r['sum'])
            assert int(r['lower'])==1+(sum(weights)-1)//int(r['M'])
    info=dict(counts=Counter(r['lower'] or 'cap' for r in rows),ternary=9841,planted=200,
              seconds=perf_counter()-before)
    save('weights.json',info)
    print(info)


if __name__=='__main__':
    main()
