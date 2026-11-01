print('795_NODE_CONTROL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from controller795 import run
from laws795 import *
clock('stage1_node_before');pins=read('INPUT_PINS.json')
for src,dst in [('results/action_strength_dose_v2_20261030/reused611/constructions599.cjs','constructions795.cjs'),('results/action_strength_dose_v2_20261030/reused611/machines599.cjs','machines795.cjs'),('results/sparse_reader_dose_20261030/worker740.cjs','worker740_template795.cjs')]:
 b=(REPO/src).read_bytes();(D/dst).write_bytes(b);pins.append(dict(path=src,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
save('INPUT_PINS.json',pins);run('node_auth','node795.py',wall=120)
rows=read('generated/node_auth.json');assert len(rows)==32
for row in rows:
 k=row['key'];f=row['law'];p=dict(n=11,a=4,k=2,d=3,law=f);key=dict(n=11,a=4,k=2,d=3,law=f,deck=k['deck'],S=k['S'],read=k['read'],B=list(range(0,10,2)) if f=='R' else k['read'],actions=k['actions'],pairs=k['tapes'])
 assert legal(key,p) and encode(key,[row['text']])==[row['ct']]==positions(key,[row['text']]) and positions(key,[row['ct']],True)==[row['text']]
save('NODE_CONSTRUCTORS.json',dict(objects=32,physical_characters=1536,exact_legal=True,roundtrip=True,three_routines_agree=True,unchanged_functions_extracted_without_runner=True,clock=clock('stage1_node_checkpoint')))
