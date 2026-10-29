"""Replay saved inputs into a new ignored directory without refreezing history."""
import datetime as dt
import json
from pathlib import Path
import shutil
import sys
import time
import run as R
import support as U
import validate as V

def main():
    original=R.OUT;stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target=original/'generated'/('replay_'+stamp);target.mkdir();(target/'generated').mkdir()
    for name in ('PROTOCOL.json','PROTOCOL.sha256','IMPLEMENTATION.json','SUPPORT_IMPLEMENTATION.json'):
        shutil.copyfile(original/name,target/name)
    R.OUT=target;R.GEN=target/'generated';now=dt.datetime.now(dt.timezone.utc)
    R.save('START.json',dict(start_utc=now.isoformat(),cap_seconds=12600,
        monotonic_anchor=time.monotonic(),anchor_elapsed=0,clock='Fresh operational replay clock; historical protocol unchanged'))
    R.stage0();R.prepare();R.pilot()
    if R.read(target/'PILOT.json')['status']!='PASS':raise RuntimeError('Original passing pilot did not replay')
    R.census();U.control();U.analyse();V.main()
    names=['STAGE0.json','PILOT.json','rank_tables.csv','run13_rates.csv','PLANTED_CONTROL.json',
        'SUPPORT.json','support_table.csv','fork_support_table.csv','support_histogram.csv','support_run_law.csv','VALIDATION.json']
    # Git stores these text CSVs with LF; retain portable byte comparisons.
    for name in names:
        if name.endswith('.csv'):
            p=target/name;p.write_bytes(p.read_bytes().replace(b'\r\n',b'\n'))
    for name in names:
        assert (target/name).read_bytes()==(original/name).read_bytes(),name
    R.save('REPLAY.json',dict(status='PASS',byte_identical=names,csv_newlines='canonical LF',historical_protocol_sha256=(original/'PROTOCOL.sha256').read_text().strip()))
    print(json.dumps(dict(status='PASS',output=str(target),byte_identical_files=len(names))))

if __name__=='__main__':main()
