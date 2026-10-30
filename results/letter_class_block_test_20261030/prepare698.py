from common698 import *
import shutil
clock('stage1_before')
old=ROOT/'results/dice_parity_lock_20261030'
pins=json.loads((old/'INPUT_PINS.json').read_text()); copies={}
names=['source.cjs','core.cjs','k0.cjs','encoders.cjs','tc109.cjs','block_null.cjs','machines523.cjs','detector.cjs','graph646.py','physical646.py','discover646.cjs','rail662.cjs','constructions662.cjs']
for n in names:
    data=(old/n).read_bytes()
    committed=subprocess.check_output(['git','show','HEAD:'+str((old/n).relative_to(ROOT))],cwd=ROOT)
    assert data==committed,n
    if n in pins['copied']:assert hashlib.sha256(data).hexdigest()==pins['copied'][n],n
    (P/n).write_bytes(data);copies[n]=dict(source=str((old/n).relative_to(ROOT)),sha256=sha(P/n),bytes=len(data))
s=(old/'design662.py').read_text()
assert s.encode()==subprocess.check_output(['git','show','HEAD:'+str((old/'design662.py').relative_to(ROOT))],cwd=ROOT)
(P/'design698.py').write_text(s.replace('from common662 import *','from common698 import *').replace('662000000','698000000'))
files=[]
for row in pins['files']:
    path=ROOT/row['path']
    if path.suffix=='.txt':
        if not path.exists():path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/row['path']
        assert path.exists(),str(path)
        assert sha(path)==row['sha256'],str(path)
        dst=G/'public_data'/row['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dst)
        files.append(dict(**row,read_from=str(path),copy=str(dst.relative_to(ROOT))))
    else:
        assert sha(path)==row['sha256'],str(path);files.append(row)
save(P/'INPUT_PINS.json',dict(base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),copies=copies,design_source_sha256=sha(old/'design662.py'),files=files,forbidden='No raw Eye or Eye receipt; no scratch; no contents from steps above 662 except owned 698'))
clock('stage1_preparation_checkpoint')
