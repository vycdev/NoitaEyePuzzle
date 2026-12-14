import csv
import json
from time import perf_counter
import subprocess
from collections import Counter
from rows import BOOKS,EN,FI,OUT,GEN,PANELS,menu,json_data,save
from physical import csv_data


def main():
    before=perf_counter()
    def line(p):
        return ' '.join(map(str,[len(p),*p]))+'\n'
    texts=[list(map(BOOKS['ENfirst'].index,EN)),list(map(BOOKS['FIlast'].index,FI))]
    payload=''.join(' '.join(map(str,k))+'\n' for k in menu())+'0\n'
    payload+=''.join(line(p) for p in [*texts,*json_data(),*csv_data()])
    with (OUT/'mask.csv').open('w') as stream:
        r=subprocess.run([GEN/'mask'],text=True,input=payload,stdout=stream,
                         stderr=subprocess.PIPE)
        if r.returncode:
            raise RuntimeError(r.stderr)
    events=r.stderr.splitlines()
    for entry in events[:-1]:
        tag,i,m,*indices=entry.split()
        assert tag=='LEGAL'
        for name,book in BOOKS.items():
            ranks=list(map(int,indices))
            if max(ranks)<len(book):
                print(i,PANELS[int(m)],name,repr(''.join(book[x] for x in ranks)))
    info=json.loads(events[-1])
    rows=list(csv.DictReader((OUT/'mask.csv').open()))
    assert info['packets']==len(rows)==5184
    panels=[int(r[p]) for r in rows for p in PANELS]
    info.update(support=Counter(r['ranks'] for r in rows),panels=[min(panels),max(panels)],
                seconds=perf_counter()-before)
    for group in ('state','event'):
        for cap in (27,30,37):
            key=group+str(cap)
            data=[int(r[key]) for r in rows[::4]]
            info[key]=dict(min=min(data),max=max(data),unresolved=data.count(0))
    save('mask.json',info)
    print(info)


if __name__=='__main__':
    main()
