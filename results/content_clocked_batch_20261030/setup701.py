from common701 import *
import shutil
clock('stage1_before')
S=ROOT/'results/marathon34_20261030'; receipts=[]
# Exact allowlist furnished by the permitted685 pin manifest; no tree discovery.
for rec in load(S/'INPUTS.json')['code']:
 p=ROOT/rec['copy']['path'];assert pin(p)==rec['copy'];rel=p.relative_to(S)
 if str(rel).startswith('reused611/') or rel.name in ('detector661.cjs','reducers644.py'):
  q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);receipts.append(dict(source=pin(p),copy=pin(q),identical632=rec.get('identical632')))
books=[]
for b in load(S/'INPUTS.json')['books']:
 rel=pathlib.Path(b['copy']['path'].split('/generated/public/')[1]);candidates=[ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel,S/'generated/public'/rel]
 p=next(p for p in candidates if p.exists());raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['copy']['sha256']
 q=G/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);books.append(dict(source=str(p),copy=pin(q)))
for name in ('reference685.cjs','worker685.cjs','locks685.cjs'):
 p=S/name;q=D/name.replace('685','701');q.write_text(p.read_text().replace('machines685','machines701').replace('second685','second701').replace('reference685','reference701').replace('outside685','outside701').replace('685000000','701000000'))
 receipts.append(dict(source=pin(p),adapted=pin(q)))
for name in ('machines523.cjs','PROTOTYPES.json','machines650.cjs'):
 p=S/'lock_controls'/name;q=D/'lock_controls'/name;q.parent.mkdir(exist_ok=True);shutil.copy2(p,q);receipts.append(dict(source=pin(p),copy=pin(q)))
for name in ('stats650.py',):
 p=ROOT/'results/marathon33_20261030'/name;q=D/name;shutil.copy2(p,q);receipts.append(dict(source=pin(p),copy=pin(q)))
p=ROOT/'results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json';shutil.copy2(p,D/'TARGET_RECOUNT_PIN.json');assert load(p)['point']==dict(R=363,J=111,M=252)
save('INPUTS.json',dict(status='PASS',code=receipts,books=books,target=pin(D/'TARGET_RECOUNT_PIN.json'),source='Unchanged632 TB3/A+BE3/books/K0/protected null via661 and685 exact pins',allowed_context=[650,685,662,661,632,582,496],raw_eye_reads=0,raw_eye_hashes=0,forbidden_steps=[670,680,692,694,696,697,698],scope_note='Initial filename-only inventory over notes/results/scripts was broader than exact-path discipline; no forbidden content opened. Subsequent access exact allowlist only.'))
save('START.json',dict(utc=START.isoformat(),cap_seconds=CAP,delivery_reserve_seconds=RESERVE,namespace=701000000,worker_threads=1,priority=os.getpriority(os.PRIO_PROCESS,0),owned=['results/content_clocked_batch_20261030/','notes/CONTENT_CLOCKED_BATCH_20261030.md','notes/pending/step701_IDEAS_ROWS.md']))
print('authenticated',len(receipts),'code/config inputs and',len(books),'books')
