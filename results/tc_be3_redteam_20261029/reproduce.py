"""Regenerate ONLY the already-sealed step141 seeds into a new ignored folder.

This is deterministic reproduction, not another fresh research cohort. It does
not mutate the original protocol, code, packets, scores, seals or clock records.
"""
import os
for name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[name]='1'
import json
from pathlib import Path
import subprocess
import sys
import time
sys.dont_write_bytecode=True
import run as R
import model as M
import metrics as V

def main():
    try:
        os.nice(10)
    except OSError:
        pass
    protocol=R.verify(True)
    target=(R.GEN/'reproduction').resolve()
    assert target.is_relative_to(R.GEN.resolve()) and not target.exists()
    target.mkdir()
    (target/'tmp').mkdir();(target/'cache').mkdir()
    books=M.load_books(protocol['books'])
    env=os.environ.copy()
    env.update(TMPDIR=str(target/'tmp'),XDG_CACHE_HOME=str(target/'cache'))
    start=time.monotonic()
    checks=[]
    for stage,base,n,arms in [('pilot',141020000,32,['T0','TB3']),('confirm',141200000,256,['TB3'])]:
        ps=[]
        for trial in R.balanced(base,n):
            assert time.monotonic()-start<12600
            source=M.baseline(trial,books)
            key=M.make_key(len(source['alphabet']),trial)
            for arm in arms:
                if arm=='T0':
                    edit=dict(pt=source['pt'],edits=[],structural_attempts=1,rejections=dict(opening_tree=0,doubles=0))
                else:
                    edit=M.edit_source(source,trial,books,accept=lambda pt:all(all(x!=y for x,y in zip(s,s[1:])) for s in [M.encode(key,p) for p in pt]))
                S=[M.encode(key,p) for p in edit['pt']]
                M.check_packet(key,edit['pt'],S)
                ps.append(dict(id=arm,trial=trial,stage=stage,key=key,S=S,book=source['book'],language=source['book']['language'],
                               baseline_source_hash=M.digest(source['pt']),source_hash=M.digest(edit['pt']),key_hash=M.digest(key),
                               baseline_events=source['events'],roundtrip_characters=1027,**edit))
        src,dst=target/(stage+'_detector_input.jsonl'),target/(stage+'_detector_output.jsonl')
        with src.open('x') as f:
            for p in ps:
                f.write(json.dumps({k:p[k] for k in ['id','trial','S']},separators=(',',':'))+'\n')
        with (target/(stage+'_detector.log')).open('x') as log:
            subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R.OUT/'detector.cjs'),str(src),str(dst)],
                           stdout=log,stderr=log,env=env,check=True,timeout=max(1,12600-(time.monotonic()-start)))
        for p,d in zip(ps,R.rows(dst),strict=True):
            p['H']=d['H'];p['cuts']=d['cuts']
        pf,sf=target/(stage+'_packets.jsonl'),target/(stage+'_scores.jsonl')
        with pf.open('x') as f:
            for p in ps:
                f.write(json.dumps(p,separators=(',',':'),ensure_ascii=False)+'\n')
        with sf.open('x') as f:
            for p in ps:
                f.write(json.dumps(V.score(p),separators=(',',':'))+'\n')
        expected=R.read(stage.upper()+'_SEAL.json')
        for field,path in [('packets',pf),('scores',sf)]:
            actual=R.pin(path)
            assert (actual['bytes'],actual['sha256'])==(expected[field]['bytes'],expected[field]['sha256']),str(path)
            checks.append(dict(stage=stage,field=field,**actual))
    (target/'REPRODUCED.json').write_text(json.dumps(dict(status='PASS',same_saved_seeds_only=True,files=checks),indent=2)+'\n')
    print(json.dumps(dict(status='PASS',destination=str(target),files=4)))

if __name__=='__main__':
    main()
