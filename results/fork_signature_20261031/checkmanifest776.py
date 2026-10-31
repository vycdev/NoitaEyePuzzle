print('776_MANIFEST_CHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('manifest_verify_before',delivery=True);q=load(P/'GENERATED_MANIFEST.json');n=0;total=0
for x in q['files']:
 p=ROOT/x['path'];assert p.stat().st_size==x['bytes'];h=hashlib.sha256()
 with p.open('rb')as f:
  while b:=f.read(8*1024*1024):h.update(b)
 assert h.hexdigest()==x['sha256'],x['path'];n+=1;total+=x['bytes']
save('MANIFEST_VERIFICATION.json',dict(status='PASS',files=n,bytes=total,active_files_excluded=q.get('excluded_active_files',[]),clock=clock('manifest_verify_checkpoint',delivery=True)))
