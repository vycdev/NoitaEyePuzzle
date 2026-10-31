print('777_PRESERVE_EPOCH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common777 import *
ret=G/'retired_epoch1';shutil.copytree(G/'tables',ret/'tables');proof=[]
for p in (ret/'receipts').glob('*.json'):
 raw=json.loads(p.read_text())
 if isinstance(raw,dict)and raw.get('task777_bulk_json'):
  old=ROOT/raw['path'];new=ret/'tables'/old.name;assert sha(new)==raw['sha256'];shutil.copy2(p,p.with_suffix('.original_locator.json'));raw['path']=str(new.relative_to(ROOT));p.write_text(json.dumps(raw,sort_keys=True,indent=2)+'\n');proof.append(dict(receipt=p.name,old=str(old.relative_to(ROOT)),new=raw['path'],bytes_identical=True,sha256=sha(new)))
save('EPOCH1_LOCATOR_PRESERVATION.json',dict(passed=True,rebased_locators=proof,original_locator_bytes_preserved=True,scientific_bulk_not_overwritten=True))
