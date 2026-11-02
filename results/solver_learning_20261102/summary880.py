import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common880 import *
for p in read(D/'EFFECTIVE.json')['plants']:
 print(p['id'],p['language'],'coverage',p['coverage_all'],p['coverage_mutable'],'E',p['E'],'censored',p['censored_cells'],'max_s',max(r['seconds'] for r in p['rows']))
 print('nontrivial',[(r['character'],r['occurrences'],r['class_count'],r['distinct_plaintexts']) for r in p['rows'] if r['class_count']>1])
if (D/'CURVE.json').exists():
 for r in read(D/'CURVE.json')['rows']:
  if r['k']==4:print('curve4',r['id'],r['config'],r['nodes'],r['correct'],r['actions'],r['unknown_actions'],r['seconds'])
