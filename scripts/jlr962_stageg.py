"""Read-only pushed-package and scheduler status receipt. Does not request jobs."""
from jlr962_common import *
import subprocess
clock('slot_boundary_before')
z=subprocess.run(['git','fetch','origin','main'],capture_output=True,text=True);assert z.returncode==0,z.stderr
files=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results/a27_eye_run_957_20261103'],text=True).splitlines();queue=any(p.endswith('/QUEUE957_A27.md')for p in files);draft=[p for p in files if 'REQUEST_DRAFT' in p and 'B2' in p];status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip();row=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),queue_pushed=queue,B2_drafts=draft,status=status,label='NO_PACKAGE'if not(queue and draft)else'PACKAGE_AVAILABLE_REQUIRES_STAGE_G',requested=False)
with(D/'SLOT_BOUNDARIES.jsonl').open('a')as f:f.write(canon(row)+'\n')
with(D/'QUEUE962.md').open('a')as f:f.write('\n'+row['utc']+': '+row['label']+'. '+status+'\n')
print(canon(row));clock('slot_boundary_complete',label=row['label'])
