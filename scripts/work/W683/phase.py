from time import perf_counter
import csv
import json
import subprocess
from bags import packets, GEN, OUT
from rows import BOOKS,EN,FI,save,json_data
from physical import csv_data


def main():
    before=perf_counter()
    payload=[]
    for book,text in ((BOOKS['ENfirst'],EN),(BOOKS['FIlast'],FI)):
        payload.append(' '.join(map(str,[len(text),*map(book.index,text)])))
    wires=csv_data()
    assert wires==json_data()
    for k,start,lines in packets():
        payload.append(k.name()+' '+str(start))
        for wire,line in zip(wires,lines):
            assert len(line)==len(wire)-start
            payload.append(str(len(line))+' '+' '.join(str(g)+' '+str(r)
                          for g,r in zip(wire[start-1:-1],line)))
    with (OUT/'phase.csv').open('w') as stream:
        r=subprocess.run([GEN/'phase'],text=True,input='\n'.join(payload)+'\n',
                         check=False,stdout=stream,stderr=subprocess.PIPE)
        if r.returncode:
            raise RuntimeError(r.stderr)
    rows=list(csv.DictReader((OUT/'phase.csv').open()))
    assert len(rows)==936
    stats=json.loads(r.stderr)
    stats['ranges']={}
    for width in ('27','30','37'):
        by={}
        for column in ('no_drift','event','visit','panel','any','free_panel'):
            series=[int(row[column]) for row in rows if row['width']==width]
            by[column]=dict(min=min(series),max=max(series),pass_count=series.count(0))
        stats['ranges'][width]=by
    stats['seconds']=perf_counter()-before
    save('phase.json',stats)
    print(stats)


if __name__=='__main__':
    main()
