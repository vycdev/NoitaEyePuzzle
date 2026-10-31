print('syntax_check_started',flush=True)
from common750 import *
files=[]
for p in sorted(P.glob('*.py')):compile(p.read_text(),str(p),'exec');files.append(pin(p))
subprocess.run(['node','--check',str(P/'worker750.cjs')],env=env(),check=True,capture_output=True)
save('SYNTAX_CHECK.json',dict(status='PASS',python_files=files,node_files=[pin(P/'worker750.cjs')],cache_writes=False))
