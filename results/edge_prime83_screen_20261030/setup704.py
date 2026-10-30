from common704 import *
import shutil
clock('authentication_before')
S=ROOT/'results/marathon34_20261030';external=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon34_20261030')
names=['machines685.cjs','second685.cjs','locks685.cjs','THEORY.md','MENU.json','PROTOCOL.json','LOCK_CHECK.json','INPUTS.json','worker685.cjs','worker661.cjs','reference685.cjs','analysis685.py','second685.py','PILOT_TABLES.md','LOCK_CONTROL_INPUTS.json']
files=set(names)
meta=load(S/'INPUTS.json')
for x in meta['code']:files.add(str(pathlib.Path(x['copy']['path']).relative_to('results/marathon34_20261030')))
for x in load(S/'LOCK_CONTROL_INPUTS.json'):
 name=pathlib.Path(x['source']).name;files.add('lock_controls/'+name)
receipts=[]
for rel in sorted(files):
 p=S/rel;raw=p.read_bytes();committed=subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],check=True,capture_output=True).stdout
 assert raw==committed,p
 q=M/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);receipts.append(dict(source=pin(p),mirror=pin(q)))
for x in meta['code']:
 q=M/pathlib.Path(x['copy']['path']).relative_to('results/marathon34_20261030');assert pin(q)['sha256']==x['copy']['sha256']
books=[]
for x in meta['books']:
 rel=pathlib.Path(x['copy']['path']).relative_to('results/marathon34_20261030/generated/public')
 p=external/'generated/public'/rel;raw=p.read_bytes();assert len(raw)==x['copy']['bytes'] and hashlib.sha256(raw).hexdigest()==x['copy']['sha256']
 q=G/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);books.append(dict(source=str(p),copy=pin(q)))
save('INPUTS.json',dict(status='PASS',code=receipts,books=books,scope='Exact committed685 closure, completed632/644/661 dependencies, three named lock-control files, nine public bytes only; lane2 completed685 public files read-only. No lane2 step701 path accessed.',prior_overlap='SUM83 uses randomly selected fixed nonzero per-letter step, emits after advance, and stores no h. EDGE r=q+f(h) has increment g(a)+1 but emits r+a-f(h); previous-letter output chart prevents exact scalar-SUM83 identity. Composite685 diagnostic unchanged.'))
save('START.json',dict(start=START.isoformat(),cap=CAP,reserve=RESERVE,namespace=704000000,workers=1,python=PY,priority=os.getpriority(os.PRIO_PROCESS,0),owned=['results/edge_prime83_screen_20261030/','notes/EDGE_PRIME83_SCREEN_20261030.md','notes/pending/step704_IDEAS_ROWS.md']))
save('PROTOCOL.json',dict(status='FROZEN_BEFORE_NATURAL',stage='descriptive census',arms=ARMS,role_order=ORDER,alphabet={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '},laws='q0=h0=0, emit L[(q+a)%83], simultaneous q=(q+a+f(h)+1)%83,h=a; SUM f=h, FOLD f=2h%(2A-7); reset independently per message.',n=256,EN=128,FI=128,null_blocks=64,pilot=16,pilot_namespace=704100000,main_namespace=704200000,source_namespace=704000000,key_null_internals='All inherited685 RNG internals fixed; only task source EDIT_NAMESPACE and trial seed namespaces change. Edge static deck is the same core.deck used by paired K0, observed and recorded.',null='Inherited2048 feasible swap proposals and per-body100000 rejection cap; all statuses kept, no replacement.',thresholds=FLOORS,Q=TARGET,corner='joint and zero doubles and45<=S2<=95 and occupancy1..4<=6/144 and5..8>=8/144',E='Q and corner',bootstrap=dict(draws=2000,seed=704090000,unit='whole source block',strata='language/book/null availability; all available roles together',quantiles='nearest-rank ceil(p*n), finite/undefined mass reported separately'),decision='COMPLETE_DESCRIPTIVE with mathematical eligibility, DISCREPANCY, FAILED_CONTROL, or exact incomplete scope; no selection, significance gate, weights or power claim',repair='one documented fix and full dependent rerun per distinct harness bug; unresolved repeated failure stops dependent work',validation='all768 original encode/decode; every successful null constraints;16 distinct main subset blocks8 per language/all9books all96 carriers slow discovery/counters;8 balanced subset seed blocks regenerate all48 packets in empty storage; separate summary/bootstrap/rebuild consumer'))
clock('authentication_checkpoint')
