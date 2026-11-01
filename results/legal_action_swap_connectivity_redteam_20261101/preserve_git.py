"""Preserve original commits and authorized automatic-rebase lineage only."""
import json,subprocess,sys,datetime,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[1]
def git(*args):return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=R).decode()
def record(sha):
    full=git('rev-parse',sha).strip();raw=git('cat-file','commit',full)
    assert hashlib.sha1(b'commit '+str(len(raw.encode())).encode()+b'\0'+raw.encode()).hexdigest()==full
    return {'commit':full,'raw_commit':raw}
def main():
    path=D/'DELIVERY_GIT.json';mode=sys.argv[1]
    if mode=='before':
        assert not path.exists()
        out={'UTC_before':datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'original_freeze':record('0d759f3b'),'original_delivery':record('b861e839'),
          'push_rejection':'fetch first: another lane advanced origin/main; no force push',
          'science_restarted':False,'raw_source_pins':'SOURCE_PROVENANCE.json; unchanged original UTC/blobs/hashes',
          'maintenance':'automatic maintenance/gc disabled on every mutating Git call'}
    else:
        out=json.loads(path.read_text());freeze=git('log','-1','--format=%H','--',str((D/'THEOREM.md').relative_to(R))).strip()
        delivery=git('log','-1','--format=%H','--','notes/LEGAL_ACTION_SWAP_CONNECTIVITY_REDTEAM_20261101.md').strip()
        out.update(UTC_after=datetime.datetime.now(datetime.timezone.utc).isoformat(),rebased_freeze=record(freeze),rebased_delivery=record(delivery))
        old=out['original_freeze']['commit'];pins=json.loads((D/'SOURCE_PROVENANCE.json').read_text())['source_objects']
        for p in pins:
            rel=str((D/p['path']).relative_to(R));assert git('rev-parse',freeze+':'+rel).strip()==git('rev-parse',old+':'+rel).strip()
        out['all_frozen_source_blobs_identical_after_rebase']=True
    path.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(mode,'RAW GIT PRESERVED')
if __name__=='__main__':main()
