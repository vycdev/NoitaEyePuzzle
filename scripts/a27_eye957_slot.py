#!/usr/bin/env python3
"""Future offline slot: frozen946 program and caps, owned output root only."""
import argparse,os,sys,runpy
from pathlib import Path

def bootstrap(rule,base):
    """Build cold libraries before946 cohort imports its native source sampler."""
    os.environ['NOITA_EYE957_SLOT_ROOT']=str(base)
    import a27_eye957_slotcommon as common
    sys.modules['a27_speed946_common']=common
    cfg=common.read(common.R/f'GATE_CONFIG_{rule}.json')
    needed=[f'pg{bid}.txt'for bid in cfg['books']]+['text11.txt','text84.txt']
    missing=[n for n in needed if not (base/'books'/n).is_file()]
    assert not missing,('PROVISION_PINNED_OFFLINE_BOOKS_FIRST',missing)
    books=common.read(common.R/'BOOKS.json')
    for bid in cfg['books']:
        assert common.sha(base/'books'/f'pg{bid}.txt')==books[str(bid)]['raw_sha256']
    from a27_speed946_runtime import ensure
    ensure(cfg)
    return common

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',required=True)
    p.add_argument('--rule',required=True,choices=['H2','T1','H3','B2'])
    p.add_argument('--mode',required=True,choices=['all','prepare','run','collect'])
    p.add_argument('--resume',action='store_true')
    p.add_argument('--workers',type=int,choices=[1,2],default=2)
    p.add_argument('--stop-after',type=float,default=0)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    base=Path(a.root).resolve()
    assert base.is_relative_to((root/'results/a27_eye_run_957_20261103/generated').resolve())
    common=bootstrap(a.rule,base)
    sys.argv=['a27_speed946_longjob.py','--rule',a.rule,'--mode',a.mode,'--workers',str(a.workers),'--stop-after',str(a.stop_after)]+(['--resume']if a.resume else[])
    runpy.run_path(str(root/'scripts/a27_speed946_longjob.py'),run_name='__main__')

if __name__=='__main__':main()
