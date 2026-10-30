from common739 import *
import ast
clock('stage2_ready_before')
for n in ('AUTHENTICATION.json','CONTROLS.json','FINALIZER_CONTROLS.json','FULL_ADAPTER_REHEARSAL.json','ACTUAL_KILL_CONTROLS.json','EXHAUSTIVE_BOUNDARIES.json','EXACT_SUPPORT_CERTIFICATES.json'):assert load(D/n)['status']=='PASS',n
for p in D.glob('*.py'):ast.parse(p.read_text())
for n in ('machines739.cjs','worker739.cjs','mass739.cjs','reference739.cjs'):node(n,'--check') if False else subprocess.run(['node','--single-threaded','--v8-pool-size=1','--check',str(D/n)],env=env(),check=True)
from analysis739 import run_histogram,L,score,gaps
s=[[t%83 for t in range(n)] for n in L]
for i,w in enumerate(s):w[2]=20+i
assert run_histogram(s)=={'64':36}
def wrong_hist(s):
 import collections,itertools
 h=collections.Counter()
 for a,b in itertools.combinations(s,2):
  for yes,g in itertools.groupby(a[i]==b[i] for i in range(3,35)):
   if yes:h[str(len(list(g)))]+=1
 return dict(h)
assert wrong_hist(s)!=run_histogram(s)
save('RUN_COUNTER_CONTROL.json',dict(status='PASS',fixture='36 pairs fork at2 then64 matches',expected={'64':36},fault='actual32-lag run consumer rejects64-lag fixture'))
# Authenticate every inherited tracked byte; no extra source folder discovery.
auth=load(D/'AUTHENTICATION.json');count=0
for r in auth['files']:
 p=ROOT/r['copy'];assert pin(p)['sha256']==r['sha256']
 if 'generated/public' not in r['copy']:
  b=subprocess.check_output(['git','show','HEAD:'+r['source']],cwd=ROOT);assert hashlib.sha256(b).hexdigest()==r['sha256'];count+=1
save('COMMITTED_INPUT_CHECK.json',dict(status='PASS',inherited_tracked_files=count,public_books=9,no_target_raw_access=True,originals=[pin(ROOT/x) for x in ('notes/MARATHON36_20261030.md','results/marathon36_20261030/THEORY.md','results/marathon36_20261030/machines737.py','results/marathon36_20261030/CATALOG.json','results/marathon36_20261030/PROVENANCE_CORRECTION.md','notes/MARATHON35_20261030.md','results/marathon35_20261030/THEORY.md','notes/CONTENT_CLOCK_DOSE_V2_20261030.md')]))
from report739 import rehearse
rehearse()
c=load(D/'CONTROL_CHECKLIST.json');c['supplement_renderer']='SUPPLEMENT_RENDERER_CONTROL.json';c['report_run_counter']='RUN_COUNTER_CONTROL.json';c['input_authentication']='COMMITTED_INPUT_CHECK.json';save('CONTROL_CHECKLIST.json',c);seal('PRE_BLOCK_SEAL.json');save('FIRST_BLOCK_AUTHORIZATION.json',dict(status='READY',utc=dt.datetime.now(dt.timezone.utc).isoformat(),all_requested_preblock_consumers_rehearsed=True,natural_blocks_so_far=0,controls=pin(D/'CONTROL_CHECKLIST.json'),seal=pin(D/'PRE_BLOCK_SEAL.json')));clock('stage2_ready_checkpoint')
