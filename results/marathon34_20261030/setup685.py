from common685 import *
import shutil
clock('stage1_before')
S=ROOT/'results/repeat_map_delay_tension_20261030'; B=ROOT/'results/action_strength_dose_v2_20261030'
receipts=[]
for p in sorted((S/'reused611').rglob('*')):
    if not p.is_file() or '__pycache__' in str(p):continue
    rel=p.relative_to(S);old=subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],capture_output=True,check=True).stdout
    assert p.read_bytes()==old,p
    q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
    source632=B/rel
    equal632=source632.exists() and source632.read_bytes()==p.read_bytes()
    if source632.exists() and not equal632:
        assert p.name in ('common599.py','INPUTS.json','AUTHENTICATION.json','FREEZE.json','PROTOCOL.json'),p
    receipts.append(dict(source=pin(p),copy=pin(q),identical632=equal632,administrative_drift=source632.exists() and not equal632))
for name in ('worker661.cjs','detector661.cjs','reducers644.py'):
    p=S/name;old=subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],capture_output=True,check=True).stdout;assert old==p.read_bytes()
    shutil.copy2(p,D/name);receipts.append(dict(source=pin(p),copy=pin(D/name)))
# The only target input is the published scalar receipt. No raw-eye dependency is copied.
shutil.copy2(S/'TARGET_RECOUNT.json',D/'TARGET_RECOUNT_PIN.json')
assert load(D/'TARGET_RECOUNT_PIN.json')['point']==dict(R=363,J=111,M=252)
books=[]
for b in load(ROOT/'results/marathon33_20261030/INPUTS.json')['books']:
    rel=pathlib.Path(b['destination'].split('/generated/public/')[1]); candidates=[ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel,S/'generated/public'/rel]
    p=next(p for p in candidates if p.exists());raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256']
    q=G/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);books.append(dict(source=str(p),copy=pin(q)))
save('INPUTS.json',dict(status='PASS',code=receipts,books=books,target=pin(D/'TARGET_RECOUNT_PIN.json'),source='632 TB3/A+BE3 unchanged via661 copied closure',forbidden='No raw eyes, private fixture, scratch, steps above661, source-law change',metadata='Git HEAD used only for exact allowlisted committed byte checks.'))
save('START.json',dict(utc=START.isoformat(),cap_seconds=CAP,delivery_reserve_seconds=RESERVE,namespace=685000000,worker_threads=1,priority=os.getpriority(os.PRIO_PROCESS,0),owned=['results/marathon34_20261030/','notes/MARATHON34_RETURN_DELAY_WITHOUT_PASSAGE_DELAY_20261030.md','notes/pending/step685_IDEAS_ROWS.md'],minor_scope='An initial text-only novelty inventory was briefly written under /private/tmp then moved into own generated/ before research computation; subsequent task writes repository-local.'))
print('authenticated',len(receipts),'code/config files;',len(books),'books')
