"""Replay only the completed step388 single-stream experiment and framing check."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

O=Path(__file__).resolve().parent
ROOT=O.parents[1]

def main():
    if len(sys.argv)!=2 or not re.fullmatch(r'[A-Za-z0-9_]+',sys.argv[1]):
        raise SystemExit('usage: reproduce.py NEW_UNIQUE_TAG')
    dest=O/'generated'/('replay_'+sys.argv[1]);dest.mkdir(exist_ok=False)
    (dest/'tmp').mkdir()
    env=dict(os.environ,TMPDIR=str(dest/'tmp'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    started=dt.datetime.now(dt.timezone.utc).isoformat()
    def run(args):
        with (dest/'commands.log').open('a') as f:
            f.write(json.dumps(list(map(str,args)))+'\n');f.flush()
            subprocess.run(list(map(str,args)),cwd=ROOT,env=env,stdout=f,stderr=f,check=True,timeout=900)
    for name in ('support','control'):
        run(['clang++','-O3','-std=c++17',O/(name+'.cpp'),'-o',dest/name])
    prefix=dest/'n5a2'
    run([dest/'support',5,2,40,3000000,600,prefix])
    run([dest/'control',dest/'n5a2_automaton.bin',dest/'CONTROLS_N5.json'])
    old=json.loads((O/'CURVES_N5.json').read_text())
    new=[json.loads(s) for s in (dest/'n5a2_curves.jsonl').read_text().splitlines()]
    assert [(r['L'],r['realizable'],r['denominator']) for r in old['curves']]==[(r['L'],r['realizable'],r['denominator']) for r in new]
    assert (O/'CONTROLS_N5.json').read_bytes()==(dest/'CONTROLS_N5.json').read_bytes()
    summary=json.loads((dest/'n5a2_summary.json').read_text());assert summary['tail_reached'] and not summary['limited']
    # This imports only this study's non-running receipt builder.
    import closeout
    frame=closeout.frame_check()
    original=json.loads((O/'FRAMING_CONTROL.json').read_text());original.pop('checkpoint')
    assert original==frame
    receipt={'status':'PASS','replay_is_same_original_trials':True,'started_utc':started,'completed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'exact_rational_curve_comparisons':len(new),'control_receipt_byte_identical':True,'framing_failure_reproduced':True,'N5_K_eff':json.loads((dest/'CONTROLS_N5.json').read_text())['named_maps_K_eff'],'later_research_stages_run':False}
    (dest/'REPLAY_VERIFIED.json').write_text(json.dumps(receipt,indent=2)+'\n')
    manifest=[]
    for p in sorted(dest.rglob('*')):
        if p.is_file():
            b=p.read_bytes();manifest.append({'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    (dest/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':main()
