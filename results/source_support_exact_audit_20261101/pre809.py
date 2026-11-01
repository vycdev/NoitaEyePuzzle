import json
from read809 import D, extract, metadata, event
print('ENTRY pre809', flush=True)
import faulthandler, signal
faulthandler.enable()
signal.alarm(0)
r=extract([('source_model795.py',('params','lcp','tree','source'))],'pre')[0]
(D/'generated/pre_selected.py').write_text(r)
print(r)
for name in ('INPUT_PINS.json','RELOCATION.json'):
    x=metadata(name)
    (D/('PIN_METADATA_'+name)).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
    print(name, json.dumps(x,sort_keys=True))
