"""Copy and authenticate exact synthetic dependency closure; never edit producers."""
from common725 import *
import shutil
clock('stage1_setup_before')
for name in ('tmp','cache','public','vendor'):(G/name).mkdir(parents=True,exist_ok=True)
V=G/'vendor';pins=[]
base=ROOT/'results/repeat_map_delay_tension_20261030/reused611/vendor'
# This is the committed, synthetic-only 632/644/661 source closure used by 703.
for p in sorted(base.rglob('*')):
    if not p.is_file():continue
    rel=p.relative_to(base)
    assert 'generated' not in rel.parts and 'scratch' not in rel.parts
    dst=V/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
    pins.append({'source':str(p.relative_to(ROOT)),'destination':str(dst.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)})
extra=['results/marathon26_return_timing_20261030/'+x for x in ['keys437.cjs','keys426.cjs','keys406.cjs','keys419.cjs','canonical419.cjs']]
extra+=['results/marathon18_late_resync_20261029/encoders.cjs','results/lf4_k0_fresh_replication_20261030/encoders.cjs']
for name in extra:
    p=ROOT/name;dst=V/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
    pins.append({'source':name,'destination':str(dst.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)})
source=V/'results/marathon31_delayed_commit_20261030/source.cjs'
source.write_text(source.read_text()+'\n// Task-owned export adapter; source algorithm above unchanged.\nmodule.exports.editedSource=editedSource;\n')
books=read(V/'results/fingerprint_catalogue_20261029/PROTOCOL.json')['source']['books']
for b in books:
    p=ROOT/b['path']
    if not p.is_file():p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/b['path']
    assert p.is_file() and sha(p)==b['sha256'],str(p)
    dst=G/'public'/b['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
    pins.append({'source':str(p),'destination':str(dst.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)})
save(D/'INPUT_AUTHENTICATION.json',{'status':'PASS','pins':pins,'source_export_adapter':'append export only, unchanged editedSource body','scope':'exact committed synthetic closure and nine pinned public books; no Eye file opened or hashed','incidental_exposure':'A targeted source-code search displayed a historical hardcoded Eye digest. No target file was read or hashed; the digest was not used.'})
node(D/'factory725.cjs','geometry',G/'geometry.json')
z=read(G/'geometry.json')
with (G/'geometry.txt').open('w') as f:
    f.write(str(len(z))+'\n')
    for cell in z:
        f.write(cell['id']+'\n')
        for a in cell['actions']:
            for u in a:f.write(' '.join(map(str,u))+'\n')
clock('stage1_setup_checkpoint')
