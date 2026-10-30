import datetime,hashlib,json,pathlib
p=pathlib.Path(__file__).resolve().parent
names=['recount.py','preflight.py','compare.py','PRECHECK.json','PREFLIGHT_DETAIL.json']
def pin(f):
 b=f.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(p/'FREEZE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{n:pin(p/n) for n in names},'scope':'saved synthetic data only; no historical drivers; tolerance 1e-9','known_pre_freeze_defects':json.loads((p/'PREFLIGHT_DETAIL.json').read_text())['limitations']},indent=2)+'\n')
