from time import perf_counter
import csv
import json
import subprocess
from collections import Counter
from rows import BOOKS,EN,FI,OUT,GEN,PANELS,json_data,save
from physical import csv_data


def main():
    before=perf_counter()
    texts=[list(map(BOOKS['ENfirst'].index,EN)),list(map(BOOKS['FIlast'].index,FI))]
    payload=''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in [*texts,*json_data(),*csv_data()])
    with (OUT/'deferred.csv').open('w') as stream:
        r=subprocess.run([GEN/'deferred'],text=True,input=payload,stdout=stream,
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
    rows=list(csv.DictReader((OUT/'deferred.csv').open()))
    assert len(rows)==544
    panels=[int(r[p]) for r in rows for p in PANELS]
    draws=[int(r['d'+p]) for r in rows for p in PANELS]
    info.update(support=Counter(r['packet'] for r in rows),panels=[min(panels),max(panels)],
                legal=len(events)-1,draws=[min(draws),max(draws),sum(draws)],
                seconds=perf_counter()-before)
    save('deferred.json',info)
    print(info)


if __name__=='__main__':
    main()
