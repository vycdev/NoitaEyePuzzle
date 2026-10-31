print('765_EVALUATOR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,json,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
from adapter749 import install
from consumers749 import grade_text,split

def grade_group(name):
 seal=read(name+'_OUTPUT_SEAL.json');rows=read(name+'_UNGRADED.json');assert seal['sealed'] and seal['rows']==len(rows)
 expected={r['stem']:r for r in seal['outputs']};c=install();replayed=0
 for r in rows:
  if not r.get('output'):continue
  assert r['stem'] in expected and expected[r['stem']]['sha256']==r['output_sha256']==digest(D/r['output'])
  out=read(r['output']);packet=read(f'generated/solver/packet{r["tag"]}.input.json');p=packet['params'];ans=read(f'generated/evaluator/packet{r["tag"]}.answer.json');truth=canon(x for b in ans['plaintext'] for x in b);grades=[]
  for v in out['classes']:
   text=split(v['plaintext'],p['lengths']);assert legal_key(v['key'],p) and physical(v['key'],text)==packet['ciphertext'];assert c.history().old.encode(v['key'],text)==packet['ciphertext'];replayed+=1
   g=grade_text(truth,v['plaintext'],p['a'],p['lengths']);g.update(plant=tuple(v['plaintext'])==truth,alignment_rule='independently maximize after deleting each body root');grades.append(g)
  r.update(grade=grades[0] if grades else {},grades=grades,graded_after_seal=True,physical_replay=True,plant_in_catalogue=any(g['plant'] for g in grades))
  if r['complete']:assert r['plant_in_catalogue'],'Legal plant excluded by exhausted catalogue'
 save(name+'_ROWS.json',rows);save(name+'_GRADING.json',dict(status='PASS',rows=len(rows),class_replays=replayed,barrier_before_answers=True,selected='first accepted class only',continuation='report-only'))
 return rows
if __name__=='__main__':
 clock('evaluator_'+sys.argv[1]+'_before');grade_group(sys.argv[1]);clock('evaluator_'+sys.argv[1]+'_checkpoint')
