"""DRAFT resume controller: refuses to overlap any recorded old helper.

Run only while authorized by the current owner/orchestrator direction.
This file does not reset the1150clock; a later task needs its own explicit direction.
"""
from fd3_1150_common import *
def active_old_helpers():
 rows=[]
 for name in ['metrics125.dylib','screen_metrics.dylib']:
  p=G/name
  if not p.exists():continue
  r=subprocess.run(['lsof','-t',str(p)],text=True,capture_output=True)
  rows += [dict(library=str(p.relative_to(ROOT)),pid=int(v)) for v in r.stdout.split() if v.isdigit()]
 return rows

def run():
 old=active_old_helpers()
 if old:
  print(json.dumps(dict(status='REFUSED_NUMERICAL_LAUNCH',reason='Recorded old helpers still hold owned metric libraries; one-worker limit forbids overlap.',helpers=old)),flush=True);return
 blocked=G/'controls/screen_LZW_ADD3_5.json'
 if blocked.is_dir():blocked.rmdir() # Deliberate empty cooperative-stop directory only.
 commands=[['fd3_1150_screen.py','run'],['fd3_1150_controls.py'],['fd3_1150_count.py'],['fd3_1150_readability.py'],['fd3_1150_campaign.py','freeze'],['fd3_1150_campaign.py','generate'],['fd3_1150_campaign.py','solve_pilot'],['fd3_1150_campaign.py','grade'],['fd3_1150_eye.py','freeze'],['fd3_1150_eye.py','run'],['fd3_1150_eye.py','grade']]
 for cmd in commands:
  clock('draft_resume_before_'+cmd[0],arguments=cmd[1:]);child=subprocess.Popen([sys.executable,str(ROOT/'scripts'/cmd[0]),*cmd[1:]]);write(G/'tmp/controller_child.json',dict(pid=child.pid,command=cmd,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
  try:code=child.wait(timeout=1300)
  except subprocess.TimeoutExpired:child.kill();child.wait();raise RuntimeError('OWNED_CHILD1300SECOND_CAP_NO_AUTOMATIC_RESTART')
  if code:raise RuntimeError(f'Owned childfailed:{cmd},returncode{code}')
if __name__=='__main__':run()
