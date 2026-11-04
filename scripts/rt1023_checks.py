from rt1023_common import *
checkpoint('closeout_checks_start')
commands=[[PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[PY,'scripts/check_artifact_budget.py']]
records=[]
for command in commands:
    p=subprocess.run(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=os.environ)
    records.append({'command':command,'exit_code':p.returncode,'output':p.stdout})
    print(p.stdout,flush=True)
    if p.returncode:
        write(OUT/'CHECKS1023.json',{'status':'FAILED','records':records});raise SystemExit(p.returncode)
write(OUT/'CHECKS1023.json',{'status':'PASS','records':records})
checkpoint('closeout_checks_complete')
