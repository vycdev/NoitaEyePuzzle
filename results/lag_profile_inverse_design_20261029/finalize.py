"""Closeout checks and pins; never reads Eye arrays or linked handoff results."""
from common import *
import platform
import subprocess
import re
import numpy as np
import scipy

def main():
    clock('before_closeout_checks')
    assert pin(OUT/'FROZEN.json')['sha256']==read('FROZEN_PIN.json')['sha256']
    reproduction=read('REPRODUCTION.json')
    old=ROOT/'results/flat_hazard_theory_20261029'
    manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text())
    expected=next(x for x in manifest['files'] if x['path']=='generated/KEYS.json')
    got=next(x for x in reproduction['inputs'] if x['path'].endswith('/generated/KEYS.json'))
    assert got['sha256']==expected['sha256'] and got['bytes']==expected['bytes']
    ledger=(ROOT/'notes/IDEAS.md').read_text();fold=read('LEDGER_FOLD.json');integrity=[]
    for entry in fold['handoffs']:
        raw=subprocess.check_output(['git','show',entry['source_commit']+':'+entry['path']],cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest()==entry['sha256']
        content=re.sub(r'\]\((\.\./[^)]+)\)',lambda m:']('+m[1][3:]+')',raw.decode())
        lines=[s for s in content.splitlines() if s.strip() and not s.startswith('#')]
        assert all(s in ledger for s in lines),entry['path']
        integrity.append(dict(step=entry['step'],hash_pass=True,nonheading_lines=len(lines),all_lines_preserved=True))
    save('FOLD_INTEGRITY.json',dict(status='PASS',checks=integrity,handoffs=len(integrity),rows=fold['new_research_rows']))
    checks=[]
    for cmd in [[sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],['git','diff','--check']]:
        result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        checks.append(dict(command=cmd,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr))
        assert result.returncode==0,checks[-1]
    save('CHECKS.json',dict(status='PASS',checks=checks,frozen_pin_unchanged=True,step122_key_pin_authenticates=True,
         certificate_status=read('INTERVAL_CERTIFICATE.json')['status'],audit_status=read('AUDIT.json')['status']))
    save('ENVIRONMENT.json',dict(python=sys.version,executable=sys.executable,numpy=np.__version__,scipy=scipy.__version__,
         platform=platform.platform(),thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')},
         workers=1,priority='Inherited; no process or persistent priority/settings changes.',downloads=0,installs=0))
    pins=[pin(SOURCE/name) for name in ('common.py','reproduce122.py','freeze.py','search.py','audit.py','certificate.py','fold.py','finalize.py')]
    save('PROVENANCE.json',dict(owned_paths=['results/lag_profile_inverse_design_20261029/','notes/LAG_PROFILE_INVERSE_DESIGN_20261029.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending/*_IDEAS_ROWS.md (folded handoffs only)'],
         source=pins,historical_inputs=reproduction['inputs']+[read('FROZEN.json')['control_pin']],
         Eye_input_access=False,step156_output_access=False,Q4_access=False,
         scope='Synthetic fixed-key/published scalar theory; handoff documentation only. No broad scratch/results/raw/truth traversal.'))
    bulk=[]
    for name in ('search.log','audit.log','certificate.log','target_feasible.csv','control_feasible.csv'):
        if (GEN/name).exists():bulk.append(pin(GEN/name))
    save('GENERATED_MANIFEST.json',dict(files=bulk,reproduce='See REPRODUCE.md; exact grid, no random draws.'))
    stage=read('STAGE2.json');stage['reason']='Mandatory control region is empty; the frozen reduction cannot contain121. Later source differences and quenched letter reuse require a richer source-state/H law. Stop; no cipher exclusion.';save('STAGE2.json',stage)
    clock('closeout_checks_checkpoint_PASS')
    save('CLOSEOUT.json',dict(status='STOP_CONTROL_UNRELIABLE',start_utc=START.isoformat(),
         target_region=False,control_region=False,certificate='finite declared legal grid, continuous r',
         search_combinations=37282501,certified_legal_combinations=37280700,
         pilot='NOT_RUN',screen='NOT_RUN',confirmation='NOT_RUN',fresh_packets=0,
         handoffs=fold['new_handoffs'],handoff_rows=fold['new_research_rows'],blocked_handoffs=fold['blocked'],readable_text=False,
         owner_gate_credit=False,AGENTS_changed=False,charged_awake_seconds=clock('final_checkpoint')['charged_awake_seconds']))

if __name__=='__main__':main()
