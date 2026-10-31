import sys,pathlib,ast,platform
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
import scipy
clock('delivery_metadata_before',True)
for p in P.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
seal=load(P/'STAGE3_SEAL.json')
for n in('common758.py','model758.py','stage3_758.py','stage4_758.py'):assert sha(P/n)==seal['code'][n]
for pin in load(P/'AUTHENTICATION.json')['pins']:assert sha(ROOT/pin['path'])==pin['sha256']
assert sha(P/'CONTROL_LEDGER.json')==load(P/'CONTROL_STATE_SEAL.json')['ledger_sha256']==seal['control_ledger_sha']
assert load(P/'REPAIRS.json')==load(P/'CONTROL_LEDGER.json')['repairs'];assert load(P/'VERDICT.json')['label']=='STAT_WEAK'
books=V.S.S.books();save('PUBLIC_SOURCE_IDENTITY.json',dict(container=dict(path='results/eye_map_source_20261030/generated/books.json',sha256=sha(ROOT/'results/eye_map_source_20261030/generated/books.json')),books=[dict(id=b['book'],language=b['language'],model_hash=V.S.S.model(b)['hash'])for b in books],container_pin_timing='Delivery provenance; source law fixed by imported750 freezer and fresh packets carry model hashes. No book/source selection changed.'))
save('ENVIRONMENT.json',dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,platform=platform.platform(),bootstrap=str(BOOT.relative_to(ROOT)),bootstrap_sha256=sha(BOOT),numerical_threads=1,max_numerical_workers=2,pipe_transport='Passive single-threaded Node launcher; Python controller plus at most one synchronous Node study worker; every helper exits',raw_eye_reads=0,packages_installed=0))
save('FINAL_SCIENCE_AUDIT.json',dict(status='PASS',syntax_files=len(list(P.glob('*.py'))),inherited_pins_unchanged=True,critical_science_code_unchanged_since_seal=True,sealed_ledger_unchanged=True,repairs=load(P/'REPAIRS.json'),primary_tables=load(P/'ALL_TABLES_REBUILD.json')['status'],late_tables=[load(P/n)['status']for n in('LATE_DESCRIPTIVE_REBUILD.json','LATE_DELIVERY_REBUILD.json')],all_stages_complete=True,label='STAT_WEAK',Eye_diagnostic_usable_as_evidence=False))
clock('delivery_metadata_checkpoint',True)
