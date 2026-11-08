"""Record the disk-blocked puzzle resume without launching any solver."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/skelr2_1207_20261108'
OLD = ROOT / 'results/skelr_1205_20261108'
START = dt.datetime.fromisoformat('2026-11-08T20:04:56+00:00')

def read(p):
    return json.loads(p.read_text())

def write(p, value):
    p.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')

def pin(p):
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()

def main():
    d = read(R/'DISK1207.json')
    assert d['free_after_bytes'] < 8*1024**3, 'This closeout is only for the mandatory disk stop.'
    now = dt.datetime.now(dt.timezone.utc)
    assert (now-START).total_seconds() < 3.5*3600
    elapsed = (now-START).total_seconds()
    # Metadata-only reference audit after the origin fast-forward. The grep
    # returns directory-name match filenames, not puzzle/answer contents.
    paths = d['metadata_scan_paths'] + d['prompt_scan_paths']
    deletion_audit = []
    for c in d['candidates']:
        if 'deleted_utc' not in c:
            continue
        assert c['step'] <= 1180 and c['eligible']
        assert c['ignored_returncode'] == 0 and not c['tracked_children'] and not c['grep_matches']
        assert not (ROOT/c['directory']).exists()
        q = subprocess.run(['rg','-l','-F','--',Path(c['directory']).name,*paths],
                           cwd=ROOT, capture_output=True, text=True)
        assert q.returncode == 1, (c['directory'], q.stdout, q.stderr)
        deletion_audit.append(dict(directory=c['directory'], absent=True,
                                   latest_origin_metadata_grep_returncode=1))
    d.update(deleted_allocated_bytes=sum(c['allocated_kib']*1024 for c in d['candidates'] if 'deleted_utc' in c),
             deleted_count=len(deletion_audit), final_reference_audit=deletion_audit,
             origin_revision=git('rev-parse','origin/main'),
             final_df=subprocess.check_output(['df','-k','.'],cwd=ROOT,text=True),
             final_free_bytes=shutil.disk_usage(ROOT).free,
             cleanup_elapsed_charged_seconds=(dt.datetime.fromisoformat(d['cleanup_end_utc'])-START).total_seconds(),
             solver_launches=0, stop_reason='EXTERNAL_BLOCKER_DISK_BELOW_OWNER_8_GIB_MINIMUM')
    write(R/'DISK1207.json',d)
    verification=[]
    def verify(row):
        actual=pin(ROOT/row['path'])
        assert actual==row, (row['path'], actual, row)
        verification.append(actual)
    for row in read(OLD/'BUILD_PINS1205.json')['files']:
        verify(row)
    inputs=read(OLD/'MATCHED_INPUTS1205.json')
    for row in inputs['packets']:
        verify(row['owned'])
    baseline=read(OLD/'MATCHED1205.json')
    for row in baseline['rows']:
        assert row['level']=='R' and row['status']=='CAPPED'
        for field in ('output','monitor'):
            verify(row[field])
    # The committed skeleton is compared to the pushed checkpoint, not rebuilt.
    skeleton=pin(OLD/'SKELETON1205.json')
    pushed=subprocess.check_output(['git','show','73cdca350:results/skelr_1205_20261108/SKELETON1205.json'],cwd=ROOT)
    assert hashlib.sha256(pushed).hexdigest()==skeleton['sha256']
    verification.append(skeleton)
    write(R/'CHECKPOINT1207.json',dict(status='PASS',checkpoint='73cdca350',
          verified_files=verification, old_answers_opened=False, Eye_packet_read_or_hashed=False,
          scope='Read-only pinned engine, skeleton, sealed synthetic inputs and sealed R output/monitor hashes; no solver rerun.'))
    blocked='NOT_RUN_DISK_MINIMUM: cleanup leaves less than 8 GiB; owner requires skipping every solver stage.'
    write(R/'MATCHED1207.json',dict(status='BLOCKED_DISK',host='M1-6',
          R=baseline['rows'], R_rerun=False, S2=blocked,S1=blocked,
          stage1_success=None,stage1_failure=None,
          fallback_hosts={h:blocked for h in ('CARRY','A30')},
          controls_rerun=blocked,control_failure=False,baseline_hashes_verified=True,
          outputs_sealed_1207=0,checkpoint=pin(R/'CHECKPOINT1207.json')))
    write(R/'PILOT1207.json',dict(status='NOT_RUN_DISK',POWERED=None,
          gate='NOT_RUN',Eye='NOT_RUN',gate_inputs_generated=False,
          gate_or_decoder_freeze_1207=False,FREEZE1207_pushed=False,
          Eye_packet_read_or_hashed=False,readable_text=False,
          request_draft='NOT_CREATED: no matched improvement or powered host; disk prerequisite blocks all solver stages.',
          reason=blocked))
    write(R/'CLOCK1207.json',dict(start_utc=START.isoformat(),
          deadline_utc=(START+dt.timedelta(hours=3.5)).isoformat(),
          stage0_complete_utc=d['cleanup_end_utc'],closeout_utc=now.isoformat(),
          elapsed_charged_seconds=elapsed,clock='UTC elapsed on nonsleeping Mac; all time charged',
          solver_workers=0,solver_children=0,all_helpers_reaped=True))
    ledger=ROOT/'notes/IDEAS.md'
    folds=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();present=raw in ledger.read_bytes()
        source=pin(p)
        if not present:
            with ledger.open('ab') as f:
                f.write(b'\n\n'+raw)
        assert raw in ledger.read_bytes()
        folds.append(dict(source=source,already_present=present,byte_exact=True))
        p.unlink()
    write(R/'LEDGER_FOLD1207.json',dict(rows=folds,origin_revision=git('rev-parse','origin/main'),
                                      links_preserved_byte_exactly=True))
    summary='''<!-- BEGIN_DAILY_STEP1207 -->
## Daily summary — November 8, 2026, step 1207

We safely removed twenty-seven old folders of generated research data after checking their age, ignore rules and recent references.
The cleanup recovered about three billion bytes, but the volume still had less than the required free space to start the puzzle searches.
We verified that the earlier program, clue pattern, practice inputs and saved baseline results still match their recorded fingerprints.
No new search, recovery test or real-message decode ran, and no readable Eye text appeared.
The next task is to resolve the protected disk usage before resuming the same frozen practice comparison.
<!-- END_DAILY_STEP1207 -->

'''
    s=ledger.read_text()
    if '<!-- BEGIN_DAILY_STEP1207 -->' not in s:
        s=summary+s
    if '<!-- BEGIN_ROWS_STEP1207 -->' not in s:
        s+='''

<!-- BEGIN_ROWS_STEP1207 -->
|Step|Tier|Hypothesis|Expected observation|Test|Result|Numbers / receipt|
|---|---|---|---|---|---|---|
|1207 SKELR2 disk|1|Unreferenced ignored pre-1181 bulk can safely release enough space to resume the frozen skeleton comparison.|At least 15 GiB free; solver launch requires at least 8 GiB.|59 old directory candidates; exact recent tracked metadata and prompt directory-name scans; ignore and tracked-file checks; whole eligible directories only.|UNCLEAR — external disk blocker; all solver stages skipped by owner rule.|27 directories removed; 2,845,364,224 allocated bytes; cleanup leaves 6,676,480,000 bytes (6.22 GiB). [Report](SKELR2_20261108.md), [disk audit](../results/skelr2_1207_20261108/DISK1207.json).|
|1207 SKELR2 resume|1|S2 form ties improve the unchanged M1-6 search, with redundant S1 as a no-op control.|SAT with planted key or at least threefold depth/speed gain; then powered pilot and fresh gate.|Read-only checkpoint verification; no solver launch while below disk minimum.|UNCLEAR — NOT_RUN_DISK; no new gate credit, family exclusion, readable output or Eye access.|13 pinned files verified; inherited R EN/FI depths 12/13 in 595.002/595.002 s; S2/S1 and CARRY/A30 not run. [Matched receipt](../results/skelr2_1207_20261108/MATCHED1207.json).|
<!-- END_ROWS_STEP1207 -->
'''
    ledger.write_text(s)
    map_path=ROOT/'data/research-map.json'
    data=read(map_path)
    node=next(n for n in data['nodes'] if n['id']=='skelr-1205')
    node['observed']='All200 fresh source packets satisfy both skeletons; all36 reduced controls agree with brute force. Inherited matched R EN/FI cap at depths12/13. Step1207 verifies13 checkpoint pins; S2/S1 remain unrun because permitted disk cleanup leaves6.22GiB, below the8GiB launch minimum.'
    node['next']='Resolve protected lane1 disk usage, then resume the unchanged600s S2 and S1 synthetic comparisons without rerunning R.'
    if not any(e['path']=='notes/SKELR2_20261108.md' for e in node['evidence']):
        node['evidence'].append(dict(path='notes/SKELR2_20261108.md',label='Disk-blocked SKELR2 resume and checkpoint audit'))
    map_path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(dict(deleted=d['deleted_count'],allocated_bytes=d['deleted_allocated_bytes'],
                          free=d['final_free_bytes'],pins=len(verification),folded=len(folds),elapsed=elapsed)))

if __name__=='__main__':
    main()
