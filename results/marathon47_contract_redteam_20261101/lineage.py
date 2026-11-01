"""Administrative original-commit preservation and frozen-blob check."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
os.environ['TMPDIR'] = str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME'] = str(D/'generated/cache')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()


pins = json.loads((D/'FROZEN_PINS.json').read_text())
for p, h in pins['sha256'].items():
    assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest() == h, p
    assert git('hash-object', '--', p) == pins['blobs'][p], p
pending = git('show', '0399a4b4f88834a80d1bd2abaf4ed34ddeaf6e2c:notes/pending/step846_IDEAS_ROWS.md')
ledger = (ROOT/'notes/IDEAS.md').read_text()
assert pending in ledger
assert not (ROOT/'notes/pending/step846_IDEAS_ROWS.md').exists()
original = '50ecf6ae024b1fd7e96ca946713d2eeaf246d7d1'
record = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
              original_paper=pins['paper_commit'], original_freeze=pins['original_freeze'],
              original_freeze_raw_commit=pins['original_raw_commit'],
              original_delivery=original, original_delivery_utc=git('show', '-s', '--format=%cI', original),
              original_delivery_raw_commit=git('cat-file', 'commit', original),
              current_paper=git('log', '-1', '--format=%H', '--grep=^Seal independent stack and reciprocity proofs'),
              current_freeze=git('log', '-1', '--format=%H', '--grep=^Freeze full independent stack and reciprocity pipeline'),
              current_delivery=git('log', '-1', '--format=%H', '--grep=^Complete independent stack and reciprocity replication'),
              frozen_files=len(pins['sha256']), every_original_blob_unchanged=True,
              original846handoff_verbatim=True, latest_map_tests=11,
              all_science_probe_children_collected=7, administrative_assertion_failures_retained=1,
              no_science_repair_or_rerun=True)
(D/'DELIVERY_LINEAGE.json').write_text(json.dumps(record, sort_keys=True, indent=2)+'\n')
print(json.dumps({k: record[k] for k in ('original_freeze', 'original_delivery', 'current_freeze',
                                       'current_delivery', 'every_original_blob_unchanged')}, sort_keys=True))
