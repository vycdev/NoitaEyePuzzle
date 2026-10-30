from common705 import *
import shutil
clock('stage1_before')
S=ROOT/'results/repeat_map_delay_tension_20261030';receipts=[]
for p in sorted((S/'reused611').rglob('*')):
    if not p.is_file() or '__pycache__' in str(p):continue
    assert subprocess.run(['git','show','HEAD:'+str(p.relative_to(ROOT))],capture_output=True,check=True).stdout==p.read_bytes()
    q=D/p.relative_to(S);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);receipts.append(dict(source=pin(p),copy=pin(q)))
for name in ('reducers644.py','worker661.cjs','detector661.cjs'):
    shutil.copy2(S/name,D/name);receipts.append(dict(source=pin(S/name),copy=pin(D/name)))
s=(D/'worker661.cjs').read_text().replace('[661000000,','[705000000,').replace('outside661','outside705')
(D/'base705.cjs').write_text(s)
books=load(D/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json')['source']['books'];bp=[]
for b in books:
    rel=pathlib.Path(b['path']);candidates=[ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel,S/'generated/public'/rel,ROOT/'results/marathon34_20261030/generated/public'/rel]
    p=next(p for p in candidates if p.exists());raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256']
    q=G/'public'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);bp.append(dict(source=str(p),copy=pin(q)))
for name in ('locks685.cjs','machines685.cjs','second685.cjs'):
    p=ROOT/'results/marathon34_20261030'/name;shutil.copy2(p,D/name);receipts.append(dict(source=pin(p),copy=pin(D/name)))
save('INPUTS.json',dict(code=receipts,books=bp,source='632 TB3/A+BE3 via authenticated661 closure; K0 core8 m=8',allowlist='Specified661/685/490 context, alphabet inventory, named receipt and public books. No prohibited steps or scratch.'))
save('START.json',dict(utc=START.isoformat(),cap_seconds=CAP,reserve_seconds=RESERVE,namespace=705000000,priority=os.getpriority(os.PRIO_PROCESS,0),workers=1,owned=['results/coded_input_deck_20261030/','notes/CODED_INPUT_DECK_20261030.md','notes/pending/step705_IDEAS_ROWS.md']))
save('STRUCTURAL_PROTOCOL.json',dict(frozen_before_positions=True,positions='Committed results/passage_map_group_structure_20261029/MAPS.json; extract canonical passage positions only, no raw bodies or labels. Fallback standard loader only if receipt absent after this seal.',opening='Published36 pair lengths; compute maximum child count at every trie node.',widths=[2,3,4,5,6],arms=dict(F2=[2,5],F3=[3,4],F5=[5,3],F6=[6,2]),count='number of canonical detector passages with offset not divisible by w; empirical nearest-rank99.5 percentile on64 synthetic full blocks per fixed-width arm; kill only strict exceedance; below arity barred independent of widths',minimum='Detector minimum24 retained; off-phase exception checked for all canonical detected windows, including lengths24, which is conservative relative to >=25 wording.',source='Structural calibration uses encoded public letter source; valid-code trie constraints to exact published tick tree; frozen source algorithm before natural groups.',no_fit=True,exposed=['T363/111/252','all opening lengths','all body lengths','S2=66/1152','E8=.227','five occupancy counts','18 passage lengths','661 and685 published results']))
seal('STRUCTURAL_SEAL.json')
clock('setup_checkpoint')
