"""Recompute review totals and validate phase witnesses via CSV."""
import csv
import hashlib
import json
from itertools import groupby
from bounds import PALS
from screen import OUT,BULK


def main():
    with open('data/derived/trigrams.csv') as stream:
        packet=[[int(x['value']) for x in group][2:] for label,group in groupby(csv.DictReader(stream),lambda x:x['message'])]
    rows=(BULK/'read.txt').read_text().splitlines()
    misses=[]
    for i in range(48):
        block=rows[10*i+1:10*i+10]
        assert list(map(len,block))==list(map(len,packet))
        misses.append([sum(c not in pal for row in block for c in row) for pal in PALS])
    print('outside',misses[:4],[(min(v),max(v)) for v in zip(*misses)])
    print('raw',sum(len(row)+2 for row in packet)*48)
    for route in [0,1]:
        seconds=0
        for line in (OUT/f'route{route}.txt').read_text().splitlines():
            m,q,status,n,elapsed,*items=line.split()
            seconds+=float(elapsed)
            if int(status)==1:
                phases=set(map(int,items))
                labels={x for row in packet for t,x in enumerate(row) if t%83 in phases}
                assert len(phases)==int(q) and len(labels)<=int(m)
                print(route,m,q,len(labels))
        print('seconds',route,seconds)
    manifest={}
    for name in ['read.txt','R.txt','columns']:
        data=(BULK/name).read_bytes()
        manifest[name]=[len(data),hashlib.sha256(data).hexdigest()]
    (OUT/'review.json').write_text(json.dumps(dict(misses=misses,bulk=manifest))+'\n')


if __name__=='__main__':
    main()
