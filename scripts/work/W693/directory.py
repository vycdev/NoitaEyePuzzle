"""Supply two independently constructed wires and row banks to directory.cpp."""
from collections import Counter
import csv
import json
import random
import subprocess
import trial as t
import scatter

BIN = t.ROOT / 'generated/work_W693/directory'


def provide(f):
    a,b,_=t.packet()
    for packet in (a,b):
        for w in packet:
            print(len(w),*w,file=f)
    for stop in (9,82):
        d, rows = t.materials(stop)
        pos, dest = scatter.materials(stop)
        print(*d,*pos,file=f)
        for q,p in zip(rows,dest):
            print(*q,*p,file=f)
    rng = random.Random(693)
    texts = dict(t.texts())
    for name,book in t.BOOKS.items():
        src = texts[name[:2]]
        i = rng.randrange(len(src)-136)
        print(*(book.index(c)+1 for c in src[i:i+136]),file=f)


def verify():
    bykey = {}
    with (t.OUT/'panels.csv').open() as f:
        for r in csv.DictReader(f):
            if r['program'].startswith('label'):
                bykey[r['program'],r['panel']] = tuple(int(r[c]) for c in
                      ['packet_width','width','overflow','pre27','pre30','run27','run30'])
    identity = {}
    with (t.OUT/'original.csv').open() as f:
        for row in csv.reader(f):
            tag,panel,*values = row
            identity[tag,panel] = tuple(map(int,values))
    assert bykey == identity and len(identity)==1728
    print('Python original cells verified',len(identity))


if __name__ == '__main__':
    with subprocess.Popen([str(BIN)],stdin=subprocess.PIPE,text=True) as proc:
        provide(proc.stdin)
        proc.stdin.close()
    assert proc.returncode == 0
    verify()
