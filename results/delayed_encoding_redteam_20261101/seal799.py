print('799_SEAL_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from spec799 import cells,counts
clock('stage1_before_seal')
files=['SPECIFICATION.md','spec799.py','observer799.py','cnf799.py','catalogue799.cpp','pipeline799.py','validate799.py']
save('INDEPENDENT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_historical_cnf=True,files=[dict(path=x,bytes=(D/x).stat().st_size,sha256=sha(D/x)) for x in files]))
save('DOMAIN_COUNTS.json',[counts(p) for p in cells()])
print(json.dumps(read('DOMAIN_COUNTS.json')))
clock('stage1_seal_checkpoint')
