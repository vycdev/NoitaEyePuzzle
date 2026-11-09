"""In-process checks that disk/reserve failures prevent any numerical child."""
import ast,datetime as dt,json
from pathlib import Path
from unittest.mock import patch
import cj1218_common as c
from cj1218_runtime import Native,serialize

def main():
 calls=[]
 for free,label in [(5*1024**3-1,'below_floor'),(5201920000,'recorded_low_disk')]:
  with patch.object(c,'clock',return_value=dict(free_bytes=free)),patch('subprocess.Popen',side_effect=lambda *a,**k:calls.append(a)):
   try:Native({},120,'guard_must_not_launch',preflight=lambda tag,cap:c.guard(tag,cap))
   except AssertionError as e:assert str(e)=='DISK_BELOW_5_GIB'
   else:raise AssertionError(label+' did not block')
 assert not calls
 with patch.object(c,'clock',return_value=dict(free_bytes=5*1024**3)):
  assert c.guard('exact_floor')['free_bytes']==5*1024**3
 with patch.object(c,'clock',return_value=dict(free_bytes=10*1024**3)),patch.object(c,'DEADLINE',dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=1199)):
  try:c.guard('reserve_test')
  except AssertionError as e:assert str(e)=='CLOSEOUT_RESERVE'
  else:raise AssertionError('reserve did not block')
 for p in sorted((c.ROOT/'scripts').glob('cj1218_*.py')):ast.parse(p.read_text(),filename=str(p))
 assert not list((c.G/'answers').glob('plant*.json')) and not list((c.G/'outputs').glob('pilot*.json'))
 c.write(c.R/'GUARD_CHECKS1218.json',dict(status='PASS',tests=['disk_floor_minus_one_blocks_before_Popen','recorded_low_disk_blocks_before_Popen','exact5GiBfloor_admitted','1200second_closeout_reserve_blocks','all_owned_python_ASTs_parse','no_plants_or_solver_outputs_generated'],numerical_children=0,native_Popen_calls=len(calls),Eye_ciphertext_bytes_opened=0,scope='Pure in-process branch checks; no solver, sleep, helper process, model plant or target input.'))
if __name__=='__main__':main()
