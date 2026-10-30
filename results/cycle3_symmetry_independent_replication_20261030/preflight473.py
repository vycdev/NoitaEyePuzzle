import json
from pathlib import Path
from independent473 import *
from controller473 import run,dump
R=Path(__file__).resolve().parent; G=R/'generated'/'preflight'; p,k=make(473000001,8,3); dump(G/'packet.json',p)
rows=[run(G/'packet.json',a,G/'new_output_dir'/f'{a}.json',cap=30) for a in ['own_base','own_sym','reference_base','reference_sym']]
assert all(r['status']=='SAT' and r['physical_valid'] for r in rows)
dump(R/'PREFLIGHT.json',{'development_seed':473000001,'statuses':[r['status'] for r in rows],'fresh_output_directory':True,'repair':'Before first pilot CNF write, output directory was missing. Preserved interrupted attempt; controller now creates it before launching worker. Fresh pilot seeds follow.'})
print('four-arm preflight passed')
