"""File-level reclamation of explicitly authorized old puzzle-call bulk.

Planning reads tracked provenance for path tokens only. Candidate contents are
never read or hashed. Apply requires the exact manifest to be committed first.
"""
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/skelr3_1208_20261108'
G = ROOT / 'generated/sk1208'

def run(*args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)

def write(p, value):
    p.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def plan():
    index = json.loads((G/'reference_index.json').read_text())
    roots = []
    for p in sorted((ROOT/'generated').iterdir()):
        m = re.search(r'(\d{4})$', p.name)
        if not p.is_dir() or p.is_symlink() or not m or int(m[1]) > 1180:
            continue
        rel = p.relative_to(ROOT).as_posix()
        ignored = run('git', 'check-ignore', '-v', rel+'/')
        tracked = run('git', 'ls-files', '--', rel).stdout.splitlines()
        row = dict(path=rel, step=int(m[1]), ignored=ignored.stdout.strip(),
                   eligible=ignored.returncode == 0 and not tracked,
                   tracked_files=tracked, subtrees=[])
        if row['eligible']:
            for q in sorted(p.iterdir()):
                if q.is_dir():
                    kind = ('PER_CALL_OUTPUT_SELECTED' if q == ROOT/'generated/fs1076/outputs'
                            else 'PER_CALL_OUTPUT_NOT_NEEDED' if q.name in
                            {'outputs', 'runs', 'tmp', 'logs', 'replay', 'direct_replay', 'replay_final'}
                            else 'REUSABLE_INPUT_OR_UNCLASSIFIED_KEEP_WHOLE')
                    row['subtrees'].append(dict(path=q.relative_to(ROOT).as_posix(), classification=kind))
        roots.append(row)
    selected = next(x for x in roots if x['path']=='generated/fs1076')
    assert selected['eligible'] and not selected['tracked_files']
    # Only fs1076_readability.py is named by post-1180 provenance. Its imported
    # common module defines generic I/O, but neither module reads/lists outputs.
    used = {p:v for p,v in index['script_refs'].items() if '/fs1076_' in p}
    assert set(used) == {'scripts/fs1076_readability.py'}, used
    reader = (ROOT/'scripts/fs1076_readability.py').read_text()
    assert 'outputs/' not in reader and '.glob(' not in reader and '.rglob(' not in reader
    candidates = []
    for p in sorted((ROOT/'generated/fs1076/outputs').rglob('*')):
        assert not p.is_symlink()
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        st = p.stat()
        refs = index['generated_paths'].get(rel, [])
        candidates.append(dict(path=rel, bytes=st.st_size,
            allocated_bytes=st.st_blocks*512, mtime_ns=st.st_mtime_ns,
            decision='KEPT' if refs else 'DELETED',
            reason='Exact recent tracked path reference' if refs else
            'Pre-1181 per-call output; no exact recent metadata reference or used-script reader/glob',
            references=refs))
    manifest = dict(schema='DISK1208_MANIFEST', created_utc=now(),
        selected_subtree='generated/fs1076/outputs', candidates=candidates,
        candidate_contents_read_or_hashed=False,
        script_dependency_audit=dict(used_old_scripts=used,
          imports=['scripts/fs1076_common.py'], output_readers_or_globs=[],
          note='Generic read/pin function definitions and mkdir do not read or enumerate outputs.'),
        scan_interval=index['interval'], scan_paths=index['paths'],
        policy='Minimal reclamation: select one eligible output subtree; all other subtrees left whole. Bare folder mentions and prompts do not protect files.',
        roots=roots, logical_delete_bytes=sum(x['bytes'] for x in candidates if x['decision']=='DELETED'),
        allocated_delete_bytes=sum(x['allocated_bytes'] for x in candidates if x['decision']=='DELETED'))
    write(R/'DISK1208_MANIFEST.json', manifest)
    print(json.dumps({k:manifest[k] for k in ('logical_delete_bytes','allocated_delete_bytes')}))

def apply():
    rel='results/skelr3_1208_20261108/DISK1208_MANIFEST.json'
    raw=(ROOT/rel).read_bytes()
    committed=subprocess.check_output(['git','show','HEAD:'+rel],cwd=ROOT)
    assert raw == committed, 'Manifest must be committed before deletion'
    manifest=json.loads(raw)
    d=json.loads((R/'DISK1208.json').read_text())
    d.update(manifest_commit=run('git','rev-parse','HEAD').stdout.strip(),
             manifest_sha256=hashlib.sha256(raw).hexdigest(), deletion_start_utc=now(),
             free_before_deletion_bytes=shutil.disk_usage(ROOT).free,
             df_before_deletion=run('df','-k','.').stdout)
    assert run('git','check-ignore','generated/fs1076/').returncode==0
    assert not run('git','ls-files','--','generated/fs1076').stdout
    deleted=[]
    for row in manifest['candidates']:
        if row['decision']!='DELETED':
            continue
        p=ROOT/row['path']
        assert p.is_relative_to(ROOT/'generated/fs1076/outputs') and not p.is_symlink()
        st=p.stat()
        assert (st.st_size,st.st_mtime_ns)==(row['bytes'],row['mtime_ns'])
        p.unlink()
        deleted.append(row['path'])
    d.update(deletion_end_utc=now(), deleted_count=len(deleted),
        deleted_logical_bytes=manifest['logical_delete_bytes'],
        deleted_allocated_bytes=manifest['allocated_delete_bytes'],
        df_end=run('df','-k','.').stdout, free_end_bytes=shutil.disk_usage(ROOT).free,
        stage0_status='COMPLETE', exact_pre1181_bulk_replay_no_longer_possible=True)
    d['observed_free_gain_bytes']=d['free_end_bytes']-d['free_before_deletion_bytes']
    write(R/'DISK1208.json',d)
    print(json.dumps(d))

if __name__=='__main__':
    {'plan':plan,'apply':apply}[sys.argv[1]]()
