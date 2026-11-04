from m76_1025_common import *
clock('stage4_checks_start')
commands=[[PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']];records=[]
for command in commands:
 p=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=os.environ)
 records.append(dict(command=command,exit_code=p.returncode,output=p.stdout));print(p.stdout,flush=True)
 assert p.returncode==0
subprocess.run(['git','add','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/MARATHON76_GROWN_OPENINGS_20261104.md','scripts/m76_1025_*','results/marathon76_1025_20261104'],cwd=ROOT,check=True)
all_folds=[r['path']for r in read(R/'HANDOFFS1025.json')['folded']]
indexed=set(subprocess.check_output(['git','ls-files','-z','--',*all_folds],cwd=ROOT,text=True).split('\0'))if all_folds else set()
folded=[path for path in all_folds if path in indexed or (ROOT/path).exists()]
if folded:subprocess.run(['git','add','--',*folded],cwd=ROOT,check=True)
command=[PY,'scripts/check_artifact_budget.py'];p=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=os.environ);records.append(dict(command=command,exit_code=p.returncode,output=p.stdout));print(p.stdout,flush=True);assert p.returncode==0
write(R/'CHECKS1025.json',dict(status='PASS',records=records))
clock('stage4_checks_complete',status='PASS')
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
write(R/'GENERATED_MANIFEST1025.json',dict(root=str(G),files=files,total_bytes=sum(p['bytes']for p in files),commands=pin(R/'REPRODUCE1025.json'),policy='Owned generated scope only. Binaries, public sources, packet/answer streams, complete frontiers, caches and verification replays remain ignored. No historical output is overwritten.'))
