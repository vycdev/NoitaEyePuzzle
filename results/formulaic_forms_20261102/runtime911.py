"""Step 911 execution adapter; scientific 907 copies are immutable."""
import sys,subprocess
sys.dont_write_bytecode=True
import common901 as frozen
frozen.START=frozen.datetime.datetime(2026,11,2,14,33,32,tzinfo=frozen.datetime.timezone.utc)
def seed911(tag):
    if tag.startswith('901|inherited-I-key|'):tag='911|'+tag[4:]
    if tag.startswith('907|'):tag='911|inherited|'+tag[4:]
    assert tag.startswith('911|'),tag
    return int.from_bytes(frozen.hashlib.sha256(tag.encode()).digest(),'big')
frozen.seed=seed911
from common901 import *
if os.environ.get('FORMULAIC911_REPLAY')=='1':
    origin=G/'replay_origin.json'
    if not origin.exists():origin.write_text(canonical(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
    START=datetime.datetime.fromisoformat(json.loads(origin.read_text())['utc'])
    frozen.START=START
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc)
    row=dict(utc=now.isoformat(),stage=stage,awake_seconds=(now-START).total_seconds(),machine_seconds=machine_seconds(),**kw)
    with (P/'CLOCK.jsonl').open('a')as f:f.write(canonical(row)+'\n')
    print(canonical(row),flush=True)
    assert row['awake_seconds']<12600,'3.5h awake cap'
    assert row['machine_seconds']<3600,'60m numerical cap'
    return row
sys.modules['runtime907']=sys.modules[__name__]
if __name__=='__main__':
    clock('PINS_BUILD_BEFORE');t=time.monotonic()
    for files,name in [(['observer899.cpp'],'observer'),(['source901.cpp'],'source'),(['vendor/core751.cpp','vendor/walk770.cpp','vendor/core759.cpp'],'vendor'),(['vendor/native879.cpp'],'native879'),(['inverse901.cpp'],'inverse901')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*files,'-o',str(G/(name+'.dylib'))],cwd=P,check=True)
    charge('build',t)
    from keys901 import key,bases,encode
    import random
    pins=json.loads((P/'PINS.json').read_text());checks=[]
    for x in pins['frozen_copies']:
        path=Path(x.get('copy',x.get('dependency')));checks.append(dict(path=str(path),ok=sha(path)==x['sha256']))
    t=time.monotonic();tags=['911|precheck|'+str(i)for i in range(4)];bb=bases(tags,[27,30,27,30],G/'precheck_keys');n=0
    for i,A in enumerate([27,30,27,30]):
        rng=random.Random(seed('911|prechecktext|'+str(i)));pt=[[rng.randrange(A)for _ in range(l)]for l in L]
        for m in ['I_ARC','K_N1']:
            ct,g=encode(pt,key(tags[i],A,m,bb[i]));assert list(map(len,ct))==L;n+=9
    save('PRECHECK.json',dict(passed=all(x['ok']for x in checks),checks=checks,independent_inverse_bodies=n,seconds=charge('precheck',t)))
    assert all(x['ok']for x in checks)
    clock('STAGE0_CHECKPOINT',bodies=n)
