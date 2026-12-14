"""Re-encode every conditional hit with W767 and explicit physical deck updates."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import io
import json
import os
import subprocess
import time

from audit import replay
from conditional import REC, BREAKS, verify_overlap
from model import TMP,OUT,L,receipt,save
from moving import verify_links,ATLAS12
from precision import verify

BIN=TMP/'allhits'


def check(item):
    key,meta=item
    _,lang,a=key.split('_')
    n=len(L.TEXT[lang][1])
    path=TMP/('moving_three_five_'+lang)
    dest=TMP/(key+'_audit.dat')
    start=time.monotonic()
    pipe=io.BytesIO(subprocess.check_output([BIN,path,TMP/lang,str(meta['seed']),a,
                    str(meta['proposed']),dest,'1']))
    assert receipt(dest)['sha256']==meta['sha256']
    dest.unlink()
    strict=balanced=0
    exceptional=[]
    def more(tx,k,rows,rec):
        nonlocal strict,balanced
        verify_links(tx,BREAKS)
        verify_overlap(rows,rec)
        here=pipe.tell()
        pipe.seek(here-REC.size-1027-2*n-83)
        base=list(pipe.read(83))
        trans=[None if i==j else (i,j) for i,j in zip(pipe.read(n),pipe.read(n))]
        pipe.seek(here)
        assert replay(tx,list(range(n)),dict(enumerate(base)),trans)==rows
        strict+=int(rec[4]==18)
        balanced+=int(rec[14])
        if rec[14] and rec[1]<=53:
            exceptional.append(list(rec[:7]))
    verify(pipe,'five',lang,REC,ATLAS12,more,meta['accepted'])
    panel,packet,redraw=map(int,pipe.read().split())
    assert (panel,packet,redraw)==(meta['panel'],meta['packet'],meta['illegal'])
    assert strict==meta['hits']['strict'] and balanced==meta['hits']['balanced']
    print(key,meta['accepted'],strict,balanced,exceptional,flush=True)
    return key,dict(n=meta['accepted'],strict=strict,balanced=balanced,
                    intersection=exceptional,seconds=round(time.monotonic()-start,3))


if __name__=='__main__':
    begin=time.monotonic()
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-DRELAX','-DOVERLAP','-DCONDITION','-DAUDITALL',
                    '-O3',Path(__file__).with_name('fast.cpp'),'-o',BIN],env=env,check=True)
    cases=json.loads((OUT/'conditional.json').read_text())['cells']
    with ThreadPoolExecutor(max_workers=2) as pool:
        out=dict(pool.map(check,[(k,v) for k,v in cases.items() if k.startswith('condition')]))
    save('replay',dict(cells=out,seconds=round(time.monotonic()-begin,3)))
