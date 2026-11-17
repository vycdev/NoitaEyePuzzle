"""Verify compact receipts; --full regenerates in a fresh ignored directory."""
from ep1353_common import *
import argparse
import ep1353_common as common


def verify(receipts):
    frozen=json.loads((receipts/'FREEZE.json').read_text())
    for p in frozen['code']:
        assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
    manifest=json.loads((receipts/'BULK_MANIFEST.json').read_text())
    for p in manifest['files']+manifest.get('stage0_bulk',[]):
        assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
    cells=json.loads((receipts/'CENSUS.json').read_text())['cells']
    for c in cells:
        out=json.loads((ROOT/c['output']['path']).read_text())
        for f,r in enumerate(c['rungs']):
            assert out['counts'][0][f]==r['plant'] and out['counts'][1][f]==r['null']
            assert r['matches']==(r['prediction']['predicted_pinned']==(r['plant']['texts']==1))
    stage=json.loads((receipts/'STAGE2.json').read_text())
    assert stage['primary_correct']==sum(c['all_rungs_match'] for c in cells[:10])
    audit=json.loads((receipts/'AUDIT.json').read_text())
    for a in audit['independent_full_key_cells']:
        got=json.loads((ROOT/a['output']['path']).read_text())
        expected=json.loads((ROOT/cells[a['cell']]['output']['path']).read_text())
        assert got['all_keys']==expected['all_keys'] and got['counts']==expected['counts']
    print(json.dumps(dict(status='PASS',verified_cells=len(cells),rungs=4*len(cells),
                          independent_keys=audit['complete_keys_enumerated'])),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true')
    args=parser.parse_args();original=R
    if not args.full:
        verify(original);return
    target=G/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
    assert not target.exists()
    bulk=target/'bulk';dest=target/'receipts'
    for path in (dest,bulk/'tmp',bulk/'cache',bulk/'books'):path.mkdir(parents=True)
    scope=dict(SCOPE,start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_monotonic=time.monotonic())
    common.G=bulk;common.R=dest;common.SCOPE=scope
    common.clock('full_reproduction_before')
    (dest/'SCOPE.json').write_text(json.dumps(scope,indent=2)+'\n')
    (dest/'FREEZE.json').write_bytes((original/'FREEZE.json').read_bytes())
    for name in ('TMPDIR','TMP','TEMP'):os.environ[name]=str(bulk/'tmp')
    os.environ['XDG_CACHE_HOME']=str(bulk/'cache')
    os.environ['CLANG_MODULE_CACHE_PATH']=str(bulk/'cache/clang')
    import ep1353_stage0 as s0
    s0.counts();s0.language()
    import ep1353_record_check as record
    record.run()
    import ep1353_resume as resume
    resume.run()
    import ep1353_closeout as close
    close.run()
    for name in ('ROW_COUNTS.csv','GAUGE_COUNTS.csv','COUNT_CHECKS.json','GAUGE_CHECKS.json'):
        assert (dest/name).read_bytes()==(original/name).read_bytes(),name
    for name in ('CENSUS.json','OLD_CELLS.json'):
        new=json.loads((dest/name).read_text())['cells'];old=json.loads((original/name).read_text())['cells']
        for a,b in zip(new,old):
            assert a['rungs']==b['rungs'] and a['all_rungs_match']==b['all_rungs_match']
    verify(dest)
    print(json.dumps(dict(full_regeneration='PASS',path=str(target.relative_to(ROOT)))),flush=True)


if __name__=='__main__':
    main()
