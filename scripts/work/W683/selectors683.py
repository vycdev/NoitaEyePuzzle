from time import perf_counter
import subprocess
from collections import Counter
import csv
import json
from rows import BOOKS,EN,FI,GEN,OUT,json_data,menu,save
from physical import csv_data


def main():
    before=perf_counter()
    def line(p):
        return ' '.join(map(str,[len(p),*p]))+'\n'
    texts=[list(map(BOOKS['ENfirst'].index,EN)),list(map(BOOKS['FIlast'].index,FI))]
    payload=''.join(line(p) for p in texts)+''.join(' '.join(map(str,k))+'\n' for k in menu())+'0\n'
    assert csv_data()==json_data()
    payload+=''.join(line(p) for p in csv_data())
    with (OUT/'select.csv').open('w') as stream:
        r=subprocess.run([GEN/'select'],input=payload,text=True,stdout=stream,
                         check=True,stderr=subprocess.PIPE)
    stats=json.loads(r.stderr)
    rows=list(csv.DictReader((OUT/'select.csv').open()))
    assert len(rows)==4*stats['traces']==5184
    stats.update(bounds={mode:{metric:Counter(int(r[metric]) for r in rows if r['membership']==mode)
                              for metric in ('singleton','lower')} for mode in ('fixed','reorder')},
                 seconds=perf_counter()-before)
    save('select.json',stats)
    print({k:v for k,v in stats.items() if k!='bounds'})
    for k,v in stats['bounds'].items():
        print(k,{m:(min(c),max(c)) for m,c in v.items()})


if __name__=='__main__':
    main()
