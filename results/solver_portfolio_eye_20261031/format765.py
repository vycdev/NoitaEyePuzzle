print('765_FORMAT_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
repairs=read('REPAIRS.json')
if not any(r['id']==6 for r in repairs):repairs.append(dict(id=6,phase='validation',kind='formatting',counted=True,event='Removed a duplicate weight=0 keyword while serializing the already computed final label. Measurements and label values stay unchanged; pre-repair serialized rows and summary are preserved for canonical comparison.',value_changes=False,receipt='FORMAT_REPAIR_AUDIT.json'));save('REPAIRS.json',repairs)
clock('formatting_repair1_logged')
