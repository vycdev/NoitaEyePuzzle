"""Step942 read-only pinning and owned helper copies; no raw-input discovery."""
import pathlib,json,hashlib,datetime,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'results/a30_speed_20261102';G=R/'generated';R.mkdir(exist_ok=True);G.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
start='2026-11-02T21:25:08+00:00'
files=[]
for pattern in ['short_rule_map932*','a30_legal_gate936*','a30_legal4_939*']:files+=list((ROOT/'scripts').glob(pattern))
for name in ['a30_legal_gate_20261102','a30_legal_rules4_20261102']:
 p=ROOT/'results'/name
 files += [x for x in p.iterdir() if x.is_file()]
pins={str(p.relative_to(ROOT)):sha(p)for p in files}
write(R/'START.json',dict(start_utc=start,initial_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),lane=1,step=942,awake_cap_seconds=12600,numerical_machine_cap_seconds=6000,numerical_workers=1,seeds=[942000000,942999999],synthetic_only=True))
write(R/'PINS.json',pins)
s=subprocess.check_output([str(pathlib.Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True);log=pathlib.Path.home()/'eyeloop/longjob/job.log';tail=log.read_text().splitlines()[-12:]
write(R/'LONGJOB_STATUS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=s,log_tail=tail,h3_requested_or_running=False,h3_evidence='Only small_key_gate reported; H3 not shown. Request submission state beyond allowed status/log is not observable.',h3_stage4_eligible=True))
for stem in ['common.py','native.py','physical.py','reference.py']:
 text=(ROOT/f'scripts/a30_legal4_939_{stem}').read_text().replace('a30_legal4_939','a30_speed942')
 if stem=='common.py':
  text=text.replace('results/a30_legal_rules4_20261102','results/a30_speed_20261102').replace('2026-11-02T20:46:35+00:00',start).replace("RULES=['T1','H2','B3','L1']","RULES=['T1','H2','B3','L1','B2','H3']")
  text += '''\nOLD936=ROOT/'results/a30_legal_gate_20261102'\nOLD939=ROOT/'results/a30_legal_rules4_20261102'\ndef oldroot(rule):return OLD936 if rule in ('B2','H3')else OLD939\ndef stage(name,func):\n clock(name+'_before');t=time.monotonic()\n try:return func()\n finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint',machine_seconds=used())\n'''
 (ROOT/f'scripts/a30_speed942_{stem}').write_text(text)
for old,new in [('a30_legal4_939_engine.cpp','a30_speed942_baseline939.cpp'),('a30_legal_gate936_engine.cpp','a30_speed942_baseline936.cpp')]:
 (ROOT/'scripts'/new).write_bytes((ROOT/'scripts'/old).read_bytes())
fold=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 content=p.read_text();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),text=content))
 ledger=ROOT/'notes/IDEAS.md';ledger.write_text(content.replace('../../results/','../results/').replace('../MARATHON','MARATHON')+'\n\n'+ledger.read_text());p.unlink()
write(R/'LEDGER_FOLD.json',fold)
write(R/'CLOCK.jsonl',{}) if False else None
with(R/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(dict(stage='stage0_checkpoint',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),start_utc=start))+'\n')
print('Pinned',len(pins),'files; folded',len(fold),'pending reports')
