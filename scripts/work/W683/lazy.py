from time import perf_counter
from collections import Counter
import csv
import subprocess
from physical import csv_data
from rows import EN,FI,BOOKS,GEN,OUT,PANELS,json_data,save


def main():
    before=perf_counter()
    wires=json_data()
    assert wires==csv_data()
    inp=[[BOOKS['ENfirst'].index(x) for x in EN],[BOOKS['FIlast'].index(x) for x in FI],*wires]
    payload=''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in inp)
    with (OUT/'lazy.csv').open('w') as stream:
        subprocess.run([GEN/'lazy'],text=True,input=payload,stdout=stream,check=True)
    records=list(csv.DictReader((OUT/'lazy.csv').open()))
    assert len(records)==3552
    info=dict(short=128,prose=256,settings=len(records),
              aliases=sum(r['alias']!='0' for r in records),
              survivors=sum(int(r['common']) for r in records),
              max_panels=Counter(r['max_panels'] for r in records),
              per_panel=sum(int(r[p]) for r in records for p in PANELS),
              seconds=perf_counter()-before)
    save('lazy.json',info)
    print(info)


if __name__=='__main__':
    main()
