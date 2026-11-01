print('797_DOCUMENTARY_REBASE_FOLD_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
checkpoint('documentary_rebase_fold_before')
p=ROOT/'notes/pending/step798_IDEAS_ROWS.md';text=p.read_text()
assert 'PILOT_TOO_SLOW' in text and '13513.764' in text and 'UNKNOWN' in text
entry=dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,
  documentary_only=True,qualification='PILOT_TOO_SLOW; production0/9652 and0/4096 UNKNOWN; no scientific dependency')
text=text.replace('(../JOINT_SOURCE_CENSUS_20261101.md)','(JOINT_SOURCE_CENSUS_20261101.md)').replace('(../../results/','(../results/')
ledger=ROOT/'notes/IDEAS.md'
ledger.write_text(ledger.read_text()+'\n\n### Administrative fold after delivery rebase: '+p.name+'\n\n'+text)
folds=read(D/'PENDING_FOLD.json');folds['folded'].append(entry);folds['science_dependencies']=[]
write(D/'PENDING_FOLD.json',folds);p.unlink()
mp=ROOT/'data/research-map.json';data=read(mp);n=next(x for x in data['nodes'] if x['id']=='k0-source-side-lateness')
n['observed']+=' Documentary rebase fold798: PILOT_TOO_SLOW13513.764s>12003.511s;0/9652 proposal and0/4096 attribution coverage, all production effects UNKNOWN.'
n['limits']+=' Step798 handoff is documentary only; supplied controls are not production frequencies, and historical781/793/796 qualifications are preserved.'
n['evidence'].append(dict(path='notes/JOINT_SOURCE_CENSUS_20261101.md',label='Step798 prospective too-slow stop, folded without new scientific work'))
mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
checkpoint('documentary_rebase_fold_complete',new_scientific_work=False,folded=1)
