"""Close out the predeclared PILOT_STOP; no new sampling or historical outputs."""
import hashlib,json,platform,subprocess,sys
from pathlib import Path
import profile417 as p, report417 as r, campaign417 as c
R=Path(__file__).resolve().parent;G=R/'generated';P=c.P
c.verify_freeze();pilot=json.loads((R/'PILOT.json').read_text());assert pilot['status']=='PILOT_STOP'
summ=[];sealed=[]
for i,tag in enumerate((197450000,270400000)):
    seed=417010000+i;packet=c.packet(tag);one=G/f'pilot{i}';two=G/f'pilot{i}_repeat'
    a=json.loads((one/'science.json').read_text());b=json.loads((two/'science.json').read_text());assert a==b
    p.audit(a);r.check_timing(json.loads((one/'timing.json').read_text()));r.check_timing(json.loads((two/'timing.json').read_text()))
    lo,hi=a['ci95'];fac=a['a']/a['n'];summ.append({'tag':tag,'seed':seed,'draws':a['draws'],'hits':a['hits'],'conditional_fraction':a['hits']/a['draws'],'conditional_ci95':[lo,hi],'unconditional_fraction':a['hits']/a['draws']*fac,'unconditional_ci95':[lo*fac,hi*fac],'witnesses':a['witnesses'],'classes':len(a['classes']),'depths':r.depth_rows(a,packet['params']['lengths']),'exact_repeat':True,'timing':json.loads((one/'timing.json').read_text()),'repeat_timing':json.loads((two/'timing.json').read_text())})
    for folder in (one,two):
        for path in sorted(folder.iterdir()):
            if path.is_file():sealed.append({'path':str(path.relative_to(R)),'bytes':path.stat().st_size,'sha256':p.sha(path.read_bytes())})
(R/'PILOT_SUMMARY.json').write_text(json.dumps({'status':'PILOT_STOP','streams':summ},indent=2,sort_keys=True)+'\n')
(R/'PILOT_SEAL.json').write_text(json.dumps({'status':'SEALED','files':sealed},indent=2,sort_keys=True)+'\n')
# Only these explicitly named source files are read. No historical products.
root=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5')
paths=['results/ciphertext_only_rung_n9_20261029/REPRODUCE.md','results/ciphertext_only_rung_n9_20261029/common.py','results/ciphertext_only_rung_n9_20261029/profile289.cpp','results/ciphertext_only_rung_n9_20261029/profile289.py','results/full_partition_scaling_20261029/posterior.py','results/full_partition_scaling_20261029/prefix.py','results/full_partition_scaling_20261029/regression.py','results/full_partition_scaling_20261029/confidence.py','results/full_partition_scaling_20261029/source_bounds.py','results/full_partition_scaling_20261029/source_probability.py','results/full_partition_scaling_20261029/likelihood_signature.py','results/differential_crib_solver_20261029/model.py']
source=[]
for rel in paths:
    data=(root/rel).read_bytes();source.append({'path':rel,'bytes':len(data),'sha256':p.sha(data)})
(R/'SOURCE_MANIFEST.json').write_text(json.dumps({'source_only':source,'explanation':'profile289 uses its local common.py; posterior and its imports resolve under full_partition_scaling; source_bounds dynamically loads model.py. This task executes only the copied kernel and source probability with local minimal helpers; controls load model.source only. No historical writing entry point executes.','python':sys.version,'platform':platform.platform(),'compiler':subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]},indent=2,sort_keys=True)+'\n')
files=[]
for path in sorted(G.rglob('*')):
    if path.is_file():files.append({'path':str(path.relative_to(R)),'bytes':path.stat().st_size,'sha256':p.sha(path.read_bytes())})
(R/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'total_bytes':sum(z['bytes'] for z in files)},indent=2,sort_keys=True)+'\n')
print(json.dumps({'pilot_summary':summ,'generated_files':len(files)}))
