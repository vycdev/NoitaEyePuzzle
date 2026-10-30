"""Verify all349 pins, compile unchanged kernel, regenerate and replay controls."""
import datetime
import json
import os
import subprocess
import sys
import time
import common425 as c
c.install()

def main():
    (c.ROOT/'generated/tmp').mkdir(parents=True,exist_ok=True)
    (c.ROOT/'generated/solver').mkdir(parents=True,exist_ok=True)
    start=datetime.datetime(2026,10,30,1,48,34,tzinfo=datetime.timezone.utc)
    if not (c.ROOT/'START.json').exists():
        c.save('START.json',dict(utc=start.isoformat(),monotonic=time.monotonic()-(datetime.datetime.now(datetime.timezone.utc)-start).total_seconds(),cap_seconds=14400,step=425,lane=1))
    before=c.clock('stage0_before')
    freeze=json.loads((c.FROZEN/'V4_FREEZE.json').read_text())
    rows=[]
    for path,expected in freeze['pins'].items():
        p=c.FROZEN/path
        if not p.exists() and path=='generated/search349':
            p=c.REPO.parent/'NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030'/path
        actual=c.digest(p)
        rows.append(dict(path=str(p),expected=expected,actual=actual,match=actual==expected))
    c.save('SOURCE_MANIFEST.json',dict(status='PASS' if all(r['match'] for r in rows) else 'FAIL',rows=rows))
    assert all(r['match'] for r in rows),'349 pin mismatch: stop'
    cmd=['clang++','-std=c++17','-O3',str(c.FROZEN/'search349.cpp'),'-o',str(c.ROOT/'generated/search349')]
    b=subprocess.run(cmd,capture_output=True,text=True,check=True)
    c.save('BUILD.json',dict(command=cmd,source_sha256=c.digest(c.FROZEN/'search349.cpp'),binary_sha256=c.digest(c.ROOT/'generated/search349'),stderr=b.stderr))
    # Protocol bytes are retained; only paths/clocks are adapted by common425.
    (c.ROOT/'V4_PROTOCOL.json').write_bytes((c.FROZEN/'V4_PROTOCOL.json').read_bytes())
    from experiment349 import plant,seal
    tags=[349200003,349200000]
    for tag in tags:plant(9,tag)
    known=json.loads((c.FROZEN/'DEVELOPMENT_INPUT_SEAL.json').read_text())['files']
    for tag in tags:
        path=f'generated/solver/packet{tag}.input.json'
        assert c.digest(c.ROOT/path)==known[path]
    seal('REGRESSION_INPUT_SEAL',[c.ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    from experiment425 import run_case
    for tag in tags:
        run_case(tag,f'regression{tag}',349210000+(tag-349200000),60,420)
    seal('REGRESSION_OUTPUT_SEAL',[c.ROOT/f'generated/solver/regression{t}.output.json' for t in tags])
    from verify349 import grade
    historical=json.loads((c.FROZEN/'DEVELOPMENT.json').read_text())['rows']
    rows=[]
    for tag,expected in zip(tags,[0,9]):
        result=json.loads((c.ROOT/f'generated/solver/regression{tag}.output.json').read_text())
        row=grade(tag,result,f'regression{tag}')
        flat=c.canon(x for b in result['selected_text'] or [] for x in b)
        actual=c.digest_text(flat) if hasattr(c,'digest_text') else __import__('hashlib').sha256(bytes(flat)).hexdigest()
        old=next(r for r in historical if r['tag']==tag)
        row.update(selected_class_sha256=actual,expected_class_sha256=old['diagnostic']['pooled_selected_center_sha256'],expected_distance=expected,seconds=result['seconds'])
        assert row['distance']==expected and actual==row['expected_class_sha256']
        rows.append(row)
    elapsed=c.clock('stage0_checkpoint')['awake_seconds']-before['awake_seconds']
    c.save('REGRESSION.json',dict(status='PASS',pins_verified=len(freeze['pins']),generator_hash_match=True,rows=rows,stage_seconds=elapsed))
    assert elapsed <= 1500,'Stage0 25-minute limit'
    print(json.dumps(dict(stage=0,status='PASS',seconds=elapsed)),flush=True)

if __name__=='__main__':main()
