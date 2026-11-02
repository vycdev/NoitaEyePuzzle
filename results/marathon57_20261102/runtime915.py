"""Step915 output/seed/clock adapter; copied scientific primitives unmodified."""
import sys
sys.dont_write_bytecode=True
import common901 as frozen
frozen.START=frozen.datetime.datetime(2026,11,2,15,17,50,tzinfo=frozen.datetime.timezone.utc)
def seed915(tag):
    if tag.startswith('901|inherited-I-key|'):tag='915|'+tag[4:]
    assert tag.startswith('915|'),tag
    return int.from_bytes(frozen.hashlib.sha256(tag.encode()).digest(),'big')
frozen.seed=seed915
from common901 import *
def machine_seconds():
    return sum(json.loads(x)['seconds']for x in MACHINE_LEDGER.read_text().splitlines())if MACHINE_LEDGER.exists()else 0.
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    r=dict(utc=now.isoformat(),stage=stage,awake_seconds=(now-START).total_seconds(),numerical_seconds=machine_seconds(),**kw)
    with(P/'CLOCK.jsonl').open('a')as f:f.write(canonical(r)+'\n')
    print(canonical(r),flush=True)
    assert r['awake_seconds']<12600,'awake limit'
    assert r['numerical_seconds']<3600,'numerical limit'
    return r
if __name__=='__main__':
    import subprocess
    clock('STAGE0_BUILD_BEFORE');t=time.monotonic()
    for files,name in [(['observer899.cpp'],'observer'),(['source901.cpp'],'source'),(['vendor/core751.cpp','vendor/walk770.cpp','vendor/core759.cpp'],'vendor'),(['vendor/native879.cpp'],'native879'),(['inverse901.cpp'],'inverse901')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*files,'-o',str(G/(name+'.dylib'))],cwd=P,check=True)
    charge('build',t);clock('STAGE0_BUILD_CHECKPOINT')
