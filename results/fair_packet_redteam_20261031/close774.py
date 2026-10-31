print('774_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
import runpy
clock('close_before')
archive=D/'generated/SHAPE_LEDGER_STAGE0_INITIAL.json'
if not archive.exists():archive.write_bytes((D/'SHAPE_LEDGER.json').read_bytes())
(D/'SHAPE_LEDGER.json').write_bytes((D/'SHAPE_LEDGER_LATE_DESCRIPTIVE.json').read_bytes())
save('SHAPE_LEDGER_STATUS.json',dict(status='LATE_DESCRIPTIVE',authoritative='SHAPE_LEDGER.json',initial_archive='generated/SHAPE_LEDGER_STAGE0_INITIAL.json',initial_sha256=sha(archive),final_sha256=sha(D/'SHAPE_LEDGER.json'),note='Initial broad scrape preserved; final mandatory ledger contains only named scientific outcome receipts and includes streamed425 packets.'))
# Every internal Git command, including those in the repository checker, is constrained.
config={'pack.threads':'1','index.threads':'1','maintenance.auto':'false','gc.auto':'0'}
os.environ['GIT_CONFIG_COUNT']=str(len(config))
for i,(k,v) in enumerate(config.items()):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
manifest=[]
for p in sorted((D/'generated').rglob('*')):
 if p.is_file() and '/tmp/' not in str(p) and '/cache/' not in str(p) and not p.name.startswith(('close','budget','delivery','postprocess')):manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',manifest)
save('GENERATED_MANIFEST_SCOPE.json',dict(included='All frozen scientific outputs, packets, source copies, fixtures, libraries and completed numerical logs',excluded=['temporary/cache files','active close/budget/delivery/postprocess bookkeeping logs'],reason='Active delivery streams cannot have stable final hashes; all scientific output seals are immutable.'))
save('SOURCE_COPIES.json',[dict(copy=str(p.relative_to(D)),source=str((REPO/'results/solver_portfolio_eye_20261031'/p.name).relative_to(REPO)) if p.parent.name=='backend' else str((REPO/'results/solver_portfolio_eye_20261031/generated/code'/p.name).relative_to(REPO)),sha256=sha(p)) for folder in ['generated/backend','generated/code'] for p in sorted((D/folder).glob('*.py'))])
# Reconstruct sealed decoder prefix: the sole post-seal extension is exhaustive brute774.
seal=dict(line.split(maxsplit=1)[::-1] for line in (D/'INDEPENDENT_CODE_SEAL.sha256').read_text().splitlines());cpp=(D/'decoder774.cpp').read_bytes();prefix=cpp.split(b'extern "C" int brute774')[0];assert hashlib.sha256(prefix).hexdigest()==seal['results/fair_packet_redteam_20261031/decoder774.cpp'];assert sha(D/'sampler774.py')==seal['results/fair_packet_redteam_20261031/sampler774.py']
clocks=[json.loads(line) for line in (D/'CLOCK.jsonl').read_text().splitlines()];lookup={r['stage']:r for r in clocks};first={}
for row in clocks:first.setdefault(row['stage'],row)
spans={}
for name,before,after,limit in [('stage0','stage0_start','stage0_checkpoint',1200),('stage1','stage1_before','stage1_checkpoint',2100),('stage2','stage2_admission_before','stage2_checkpoint',900),('stage3','stage3_before','stage3_checkpoint',7500),('validation','grading_before','validation_checkpoint',900)]:
 if before in lookup and after in lookup:
  startrow=dict(utc=read('START.json')['utc'],awake_seconds=0) if name=='stage0' else first[before];seconds=lookup[after]['awake_seconds']-startrow['awake_seconds'];spans[name]=dict(start=startrow['utc'],end=lookup[after]['utc'],seconds=seconds,nominal_limit=limit,overrun=seconds>limit)
early_elapsed=lookup['stage3_before']['awake_seconds']
save('STAGE_BUDGET.json',dict(spans=spans,early_stages_overlap=True,early_union_conservative_seconds=early_elapsed,unused_early_seconds=max(0,4200-early_elapsed),delivery_reserve=1500,global_limit=14400,compiler_tmp='Initial compiler invocations inherited system TMPDIR; later research temp/cache paths are local.'))
sys.argv=['scripts/check_artifact_budget.py'];runpy.run_path(str(REPO/'scripts/check_artifact_budget.py'),run_name='__main__')
