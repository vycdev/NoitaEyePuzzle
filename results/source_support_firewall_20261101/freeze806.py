import faulthandler
faulthandler.enable()
print('ENTRY step806 pilot freeze and source preflight assertions',flush=True)
import json,hashlib,time,resource
from pathlib import Path
import historical806 as historical
import support806,separate806
D=Path(__file__).resolve().parent
assert not (D/'PILOT_SEAL.json').exists()
g,prob,source=historical.load()
domains=[]
for n in range(6,19):
    for a in range(3,n//2+1):
        p=g['params'](n,a)
        assert json.dumps(p,sort_keys=True)==json.dumps(separate806.parameters(n,a),sort_keys=True)
        valid=support806.geometry(p)
        assert valid==(n!=10)
        if valid:
            assert [t for t,_,_ in p['forks']]==[1,2,3,4,5] and p['block_length']==1
            assert max(support806.opening(p))==5 and all(off>=p['motif_max'] for off in p['motif_offsets'])
        else:
            assert support806.member(p,[[0]*size for size in p['lengths']])['member'] is None
        domains.append({'n':n,'a':a,'legal_original_geometry':valid})
denials=0
for filename,names in [('source_bounds.py',['key_capacity']),('encoder_template795.py',['source','make_key']),('/never/read/unlisted.py',['source'])]:
    try:historical.selected(filename,names)
    except PermissionError:denials+=1
    else:raise AssertionError('postseal denial failed')
files=['CONTROL_FREEZE.json','INDEPENDENT_SPEC.md','COMPARISON_PROOF.md','support806.py','separate806.py','fixtures806.py','tables806.py','historical806.py','tape806.py','mutants806.py','report806.py','validate806.py','work806.py','runner806.py','boot754.py']
entries=[{'path':name,'sha256':hashlib.sha256((D/name).read_bytes()).hexdigest(),'bytes':(D/name).stat().st_size} for name in files]
receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':entries,'original_domain_checks':domains,'postseal_denials':denials,'preflight_passed':json.loads((D/'PREFLIGHT.json').read_text())['passed'],'prepilot_controls_passed':json.loads((D/'PREPILOT_CONTROLS.json').read_text())['passed'],'cpu_self_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,'no_repair_or_shrink_after_pilot':True}
(D/'PILOT_SEAL.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='files'},indent=2))
