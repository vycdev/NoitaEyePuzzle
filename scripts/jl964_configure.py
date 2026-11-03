"""Freeze the formal synthetic cohort and exact cube protocol before generation."""
from pathlib import Path
import json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_long_964_20261103'
def wr(p,z):p.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for f in ['PINS.json','FORMAL_RECOVERY_PIN_AUDIT.json','STAGE_G_PINS.json']:
 z=json.loads((ROOT/'results/joint_longrun_962_20261103'/f).read_text())
 for x in z.get('files',z.get('rows',z.get('pins',[]))):
  p=Path(x['path']);p=p if p.is_absolute()else ROOT/p;rows.append(dict(path=str(p),sha256=sha(p),expected=x['sha256'],passed=sha(p)==x['sha256']))
z=json.loads((ROOT/'results/joint_longrun_962_20261103/STAGE_G_FREEZE.json').read_text())
for f,h in z['owned_files'].items():rows.append(dict(path=f,expected=h,sha256=sha(ROOT/f),passed=sha(ROOT/f)==h))
wr(D/'FINAL_PINS.json',dict(passed=all(x['passed']for x in rows),rows=rows,superseded_engineering_pin_comparison='PINS.json retained; final recovery audit and StageG freeze are authoritative; disabled build/recount helpers not solver inputs',packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'))
assert all(x['passed']for x in rows)
books=json.loads((D/'BOOKS_CANDIDATES.json').read_text());assert [x['book']for x in books]==[30160,30162,209]
wr(D/'BOOKS.json',dict(rows=books))
p=ROOT/'scripts/jl964_source.py';p.write_text(p.read_text().replace('BOOKIDS=[30159,30160,30161,30161]','BOOKIDS=[30160,30162,209,209]'))
proto=dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_generation=True,
 model='962 formal exact I_ARC SMT / independent948 physical law; N83 A27, delayed letter action of three swaps in each X14/Y13, nine resets,18 passage pairs and36 forks; no Eye input',
 seeds=[964101000,964101001,964171000],naming_seeds=[964111000,964111001,964181000],books=[30160,30162,209],book_pins=books,
 plants='fresh public word windows from unchanged962 draw/context3 repair; two affine decks; matched924 kernel null retains random deck',
 arms=['K_plant0','KL_plant0','K_plant1','KL_plant1','L_plant0','L_plant1','NULL_K','NULL_L'],
 supply=dict(K='entire true plaintext only; no affine prior',KL='entire true plaintext plus affine initial-deck prior, as962',L='true affine deck only; no plaintext/readers/actions'),
 nulls=dict(NULL_K='kernel null with wrong same-shape plant0 plaintext; source prefix/fork shape identical',NULL_L='kernel null with uniformly random affine deck from964191000'),
 partition=dict(root='83 disjoint origin=read[0] cubes in ascending order',K_KL='initial0,...,initial82 (initial position of fixed ciphertext label)',L='e0_1_0,...,e26_2_5 (sorted canonical action endpoints, letter then pool then endpoint)',split='binary lower/upper halves of first nonsingleton interval in fixed variable order, full0..82 domain; singleton advances to next variable; all SMT bounds retained',queue='breadth first within each arm; round robin K0,KL0,K1,KL1,L0,L1,NULLK,NULLL; capped call is durably recorded before both children enqueue; no forecast extrapolation'),
 cube_cap_seconds=1200,job_cap_hours=44,workers=2,checkpoint_seconds=30,
 success='SOLVED only legal key with all nine bodies independently reencrypted and plaintext exactly equal to planted text. A ciphertext-valid alternate text is SOLVED_ALTERNATE, no success credit. A null key is FAILED_CONTROL and stops that null arm.',
 stop='per arm solved/refuted/failed control; global44h cap from persisted first start; capped singleton leaf remains UNKNOWN and is not called again',
 pilot=dict(a='exact interval counts/exhaustive tiny trees; true witness retained at every tested level; actual full model SAT with true witness and true cube',b='three K/KL/L easier full-harness rungs: K/KL supply .75 labels+allreaders+allactions; L supplies fullD+allreaders+allactions; actual948 native exact specialization with crib and cube verification',c='both negative arms tested over origin cubes; no valid key required; capped remainsUNKNOWN',d='run real cube harness for at least180s, SIGTERM own process, restart and verify all completed cube SHA/mtime unchanged and no repeated completion'),
 meaning=dict(K='If K solves, next lane3 measures shortest known header that still solves (new1312).',L_KL='If L or KL solves, measured true cost prices6806-naming sweep; no uncensored forecast from failures.',ALL_CAP='If every arm caps, rest the joint line until a new formulation; leading-family crib work has no solver consumer.'),
 blinding='solver subprocesses see only arm inputs; evaluator answers separate and opened by independent collector only after output seal. Same-executor procedural separation, not technical secrecy.',
 no_network=True,no_Eye=True)
p=D/'JOINT_LONG_PROTOCOL.json';assert not p.exists();wr(p,proto)
print(json.dumps(dict(final_pins=len(rows),passed=True,protocol_sha256=sha(p))))
