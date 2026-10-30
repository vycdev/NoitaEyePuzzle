"""Reproduce the finite pipeline in empty owned storage, with a new 3h clock."""
import argparse
import os
from pathlib import Path
import shutil
import sys
import time

# No numerical packages are needed; keep any inherited numerical pools serial.
for variable in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[variable]='1'
sys.dont_write_bytecode=True

import census589 as census
import verify589 as verify


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--name',default='replay')
    args=parser.parse_args()
    if not args.name or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in args.name):
        raise ValueError('Use a plain new storage name')
    storage=census.ROOT/'generated'/args.name
    if storage.exists():
        raise ValueError('Rebuild storage must be empty: choose a new --name')
    # This entry point is for future synthetic reproduction. It preserves the
    # 3h limit while starting its own clock; historical CLI keeps the original.
    census.START=time.time()
    original_checkpoint=census.checkpoint
    def replay_checkpoint(stage,**extra):
        return original_checkpoint(stage,clock_scope='reproduction',**extra)
    census.checkpoint=replay_checkpoint
    for stage in ['pilot','full','rebuild','compare']:
        sys.argv=[__file__,stage,'--storage',str(storage)]
        census.main()
    sys.argv=[__file__,'--storage',str(storage)]
    verify.main()
    for source,target in [('summary.json','SUMMARY.json'),('witnesses.json','WITNESSES.json')]:
        shutil.copyfile(storage/'full'/source,census.ROOT/target)
    sys.argv=[__file__,'manifest','--storage',str(storage)]
    census.main()


if __name__=='__main__':
    main()
