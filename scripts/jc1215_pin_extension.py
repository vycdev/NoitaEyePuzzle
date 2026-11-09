"""Check every scheduling-adapter pin in addition to Stage0 physical pins."""
from jc1215_common import *
f=read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json');rows=[]
for p in f['runtime']['pins']+[f['runtime']['engine']]:
    q=pin(ROOT/p['path']);assert q==p,('PIN_CHANGED',p['path']);rows.append(q)
dump('PINS_ADAPTERS1215',dict(utc=utc(),status='PASS',pins=rows,Eye_bytes_opened=0))
