"""Materialize only the allowlisted saved synthetic inputs in an empty task tree.

For a replay, retain the historical compact receipts and use a new task clock;
never describe a replay of these spent plants as fresh or blind validation.
"""
import datetime as dt,hashlib,json,shutil,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/as1384';R=ROOT/'results/annealseed_1384_20261117'
EM=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/em1379');HL=ROOT/'generated/hl1334'
for sub in ('inputs','outputs','tmp','cache'):(G/sub).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n')
if not (R/'START.json').exists():
 now=dt.datetime.now(dt.timezone.utc).isoformat()
 (R/'START.json').write_text(json.dumps(dict(start_utc=now,recorded_utc=now,start_awake=time.monotonic(),hard_cap_seconds=12600,free_bytes=shutil.disk_usage(ROOT).free,workers=1,threads=1,rss_limit_bytes=3*1024**3,disk_floor_bytes=6*1024**3,synthetic_only=True),indent=2)+'\n')
def copy(src,dst):
 src,dst=Path(src),Path(dst)
 if dst.exists():assert hashlib.sha256(src.read_bytes()).digest()==hashlib.sha256(dst.read_bytes()).digest(),('existing file differs',dst)
 else:shutil.copyfile(src,dst)
for name in ('refill','toy_given.json','toy_brute_W4.json','lm_en.bin','lm_fi.bin'):copy(EM/name,G/name)
copy(EM.parents[1]/'scripts/em1379_refill.cpp',G/'em1379_refill.cpp')
for name in ('toy_W4_emit_dfs.txt','ladder4_fi.txt'):copy(EM/'inputs'/name,G/'inputs'/('reference_'+name))
for name in ('toy','w4_en0_p50','w4_fi0_p50','null_p50'):copy(EM/'inputs'/(name+'.json'),G/'inputs'/(name+'.json'))
copy(HL/'wide',G/'anneal')
for la in ('en','fi'):
 for suffix in ('in','warm'):copy(HL/'outputs'/(la+'.'+suffix),G/'inputs'/(la+'.'+suffix))
for name in ('refill','anneal'):(G/name).chmod(0o755)
from as1384_run import timed,PY,checkpoint,pin
if not (G/'refill_votes').exists():
 timed([PY,'-B',ROOT/'scripts/as1384_build.py'],'build_source',120)
 timed(['clang++','-O3','-std=c++17','-I',ROOT/'scripts',G/'refill_votes.cpp','-o',G/'refill_votes'],'build_native',120)
checkpoint('MATERIALIZED',source=pin(G/'em1379_refill.cpp'),binary=pin(G/'refill_votes'),synthetic_only=True)
