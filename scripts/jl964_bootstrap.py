"""Create owned path copies, authenticate prior pins, provision public prose only."""
import os,sys,json,hashlib,datetime,urllib.request,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'results/joint_long_964_20261103';B=ROOT/'results/b2_eye_964_20261103';G=D/'generated'
for p in [D,B,G,G/'books',G/'inputs',G/'answers',G/'outputs',G/'tmp',G/'cache']:p.mkdir(parents=True,exist_ok=True)
def wr(p,z):p.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if not(D/'START.json').exists():wr(D/'START.json',dict(utc='2026-11-03T06:23:03+00:00',awake_cap_seconds=12600,machine_cap_seconds=9000))
rows=[]
for name in ['PINS.json','RECOVERY_CODE_FREEZE.json','STAGE_G_PINS.json']:
 z=json.loads((ROOT/'results/joint_longrun_962_20261103'/name).read_text())
 for row in z.get('files',z.get('pins',[])):
  p=Path(row['path']);p=p if p.is_absolute() else ROOT/p
  rows.append(dict(path=str(p),expected=row['sha256'],actual=sha(p),passed=sha(p)==row['sha256']))
for f in ['scripts/jlr962_b2slot.py','scripts/jlr962_b2common.py','scripts/jlr962_b2v3collect.py','scripts/a27_eye947_gatecollect.py','scripts/a27_eye957_v3collect.py','results/a27_eye_run_957_20261103/REQUEST_DRAFT_B2.json','/Users/vycdev/eyeloop/LONGJOB.md']:
 p=Path(f);p=p if p.is_absolute() else ROOT/p;rows.append(dict(path=str(p),actual=sha(p),passed=True))
wr(D/'PINS.json',dict(passed=all(x['passed']for x in rows),rows=rows,packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_source='962 committed receipt only; no Eye array read'))
# Copy only named components. All future imports resolve to owned files.
for stem in ['common','geometry','source','independent','smt','native.cpp','finalize']:
 src=ROOT/'scripts'/('jlr962_'+stem if '.' in stem else 'jlr962_'+stem+'.py')
 dst=ROOT/'scripts'/('jl964_'+stem if '.' in stem else 'jl964_'+stem+'.py')
 s=src.read_text().replace('jlr962_','jl964_').replace('joint_longrun_962_20261103','joint_long_964_20261103').replace("G = D / 'generated' / 'formal'","G = D / 'generated'").replace('2026-11-03T04:29:22+00:00','2026-11-03T06:23:03+00:00')
 if stem=='source':s=s.replace('BOOKIDS=[1232,1250,2814,408]','BOOKIDS=[30159,30160,30161,30161]')
 if not dst.exists():dst.write_text(s)
books=[]
for bid in [30159,30160,30161]:
 p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=40).read())
 text=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text)
 assert a and b
 normalized=re.sub('[^a-z]+',' ',text[a.end():b.start()].lower()).strip();assert len(normalized)>50000
 q=G/'books'/f'text{bid}.txt';q.write_text(normalized)
 books.append(dict(book=bid,url=url,raw_sha256=sha(p),normalized_sha256=sha(q),characters=len(normalized),header=text[:700]))
wr(D/'BOOKS.json',dict(rows=books))
wr(D/'STAGE0_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins_pass=all(x['passed']for x in rows),slot=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()))
print(json.dumps(dict(pin_count=len(rows),failed=[x for x in rows if not x['passed']],books=books),indent=2))
