print('790_VERIFY_SEAL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
m=read(D/'GENERATED_MANIFEST.json')
for item in m['files']:
 p=D/item['path'];assert p.stat().st_size==item['bytes']and sha(p)==item['sha256'],str(p)
print(canon(dict(status='PASS',manifest_files=len(m['files']),fresh_data_generated=0)),flush=True)
