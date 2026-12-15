"""Verify outputs affected by reuse of the affine, averaging and matching routines."""
import csv
from io import StringIO
import json
from pathlib import Path
import sys
import time
import core as c

sys.path.insert(0,str(Path(__file__).resolve().parent))
import affine
import average
import spread


def table(name,header,rows):
    f = StringIO()
    w = csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(header)
    w.writerows(rows)
    assert f.getvalue().encode()==(c.OUT/name).read_bytes()
    print('matched',name,flush=True)


def dump(name,obj):
    assert json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'==(c.OUT/name).read_text()
    print('matched',name,flush=True)


if __name__=='__main__':
    tic = time.monotonic()
    c.m.table=table
    c.m.dump=dump
    if sys.argv[1:]!=['spread']:
        affine.plants()
        average.main()
    spread.generate()
    spread.evaluate()
    print('elapsed',time.monotonic()-tic)
