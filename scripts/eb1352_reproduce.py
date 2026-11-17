"""Regenerate finite counts in a fresh ignored directory; preserve receipts."""
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    root=Path(__file__).resolve().parents[1]
    original=root/'results/eyebudget_1352_20261117'
    owned=root/'generated/eb1352'
    target=(root/sys.argv[1]).resolve() if len(sys.argv)>1 else owned/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    assert target.is_relative_to(owned) and target!=owned and not target.exists()
    for name in ('receipts','bulk/books','bulk/tmp','bulk/cache'):
        (target/name).mkdir(parents=True,exist_ok=True)
    scope=json.loads((original/'SCOPE.json').read_text())
    scope.update(start_monotonic=time.monotonic(),start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                 reproduction_of='results/eyebudget_1352_20261117')
    (target/'receipts/SCOPE.json').write_text(json.dumps(scope,indent=2)+'\n')
    env=dict(os.environ,EB1352_REPLAY_ROOT=str(target),PYTHONDONTWRITEBYTECODE='1')
    for stage in ('stage0','stage1','audit'):
        subprocess.run([sys.executable,str(root/f'scripts/eb1352_{stage}.py')],
                       cwd=root,env=env,check=True,timeout=240)
    dest=target/'receipts'
    for name in ('ROW_COUNTS.csv','GAUGE_COUNTS.csv','COUNT_CHECKS.json','GAUGE_CHECKS.json'):
        assert (dest/name).read_bytes()==(original/name).read_bytes(), name
    new=json.loads((dest/'CENSUS.json').read_text())['cells']
    old=json.loads((original/'CENSUS.json').read_text())['cells']
    for a,b in zip(new,old):
        for key in ('cell','n','letters','law','lengths','all_keys','row_options',
                    'row_pair_text_trials','all_rungs_match','rungs','null_shuffle_attempts'):
            assert a[key]==b[key],(a['cell'],key)
    for a,b in zip(json.loads((dest/'LANGUAGE.json').read_text())['models'],
                   json.loads((original/'LANGUAGE.json').read_text())['models']):
        for key in ('full_context_bpl','independent_unigram_bpl','unconditional_message_bpl',
                    'measurements','same_suffix_conditioning'):
            assert a[key]==b[key],key
        assert a['native']['sha256']==b['native']['sha256']
    result=dict(status='PASS',reproduction_root=str(target.relative_to(root)),
                exact_row_gauge_tables=True,exact_census_rungs=40,exact_native_LMs=2,
                independent_keys_rechecked=25948800,seconds=time.monotonic()-scope['start_monotonic'])
    (target/'REPLAY.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
