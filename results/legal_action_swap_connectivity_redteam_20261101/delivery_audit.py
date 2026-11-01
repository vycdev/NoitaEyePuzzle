"""Read-only artifact/provenance audit, no scientific production or report parse."""
import json,hashlib,subprocess,datetime
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[1]
def read(n):return json.loads((D/n).read_text())
def git(*args):return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=R)
def main():
    frozen=read('FREEZE.json')
    for x in frozen['source_pins']:
        data=(D/x['path']).read_bytes();assert len(data)==x['bytes'] and hashlib.sha256(data).hexdigest()==x['sha256']
    manifest=read('GENERATED_MANIFEST.json')
    for x in manifest['files']:
        data=(D/x['path']).read_bytes();assert len(data)==x['bytes'] and hashlib.sha256(data).hexdigest()==x['sha256']
    ledger=(R/'notes/IDEAS.md').read_bytes();folds=read('FOLD_PROVENANCE.json')
    for x in folds:
        data=git('cat-file','blob',x['git_blob'])
        assert len(data)==x['bytes'] and hashlib.sha256(data).hexdigest()==x['sha256']
        assert data in ledger and not (R/x['source']).exists()
    raw=read('SOURCE_PROVENANCE.json');data=raw['raw_commit'].encode()
    assert hashlib.sha1(b'commit '+str(len(data)).encode()+b'\0'+data).hexdigest()==raw['freeze_commit_original']
    assert not git('diff','3ceefb7b55fa5ffddac5118113261833c43517f2','--','AGENTS.md')
    fail=read('FAILURE.json');assert fail['status']=='FAILED_REQUIRED_COMPONENT_LIMIT_COLD_A' and len(fail['unrun'])==9
    first=ledger.decode().split('<!-- step863 legal-action-connectivity-redteam -->')[0]
    paragraphs=[p for p in first.splitlines() if p and not p.startswith('#')];assert len(paragraphs)==5
    out={'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_STOP_DELIVERY_ONLY',
      'frozen_source_pins_unchanged':len(frozen['source_pins']),'generated_hashes_verified':len(manifest['files']),
      'generated_bytes':manifest['total_bytes'],'verbatim_committed_folds':2,'daily_sentences':5,
      'raw_original_freeze_commit_verified':True,'AGENTS_unchanged':True,'report_parser_passes_added':0,
      'scientific_calls_added':0,'no_dependent_run':True}
    (D/'DELIVERY_AUDIT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
