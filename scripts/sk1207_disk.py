"""Conservative, explicitly scoped cleanup for the resumed puzzle experiment."""
import argparse
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/skelr2_1207_20261108'
CANDIDATES = sorted(p.name for p in (ROOT / 'generated').iterdir()
                    if p.is_dir() and re.search(r'\d{4}$', p.name)
                    and int(re.search(r'(\d{4})$', p.name).group(1)) <= 1180)

def run(*args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--delete', action='store_true')
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--directory-slash-audit', action='store_true')
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = OUT / 'DISK1207.json'
    if receipt.exists() and not args.resume:
        raise SystemExit('Preserve existing disk receipt; no repeated cleanup.')
    history = run('git', 'log', '-600', '--format=%H\t%s').stdout.splitlines()
    recent = [x.split('\t')[0] for x in history
              if re.search(r'(?<!\d)(119\d|120[0-6])(?!\d)', x)]
    assert recent
    # Exact tracked-path allowlist from the complete recent commit interval.
    interval = recent[-1] + '^..HEAD'
    changed = run('git', 'log', '--format=', '--name-only', interval, '--', 'notes/', 'results/').stdout
    tracked = set(run('git', 'ls-files', 'notes/', 'results/').stdout.splitlines())
    paths = sorted(set(changed.splitlines()) & tracked)
    prompt_root = pathlib.Path('/Users/vycdev/eyeloop/prompts')
    prompts = sorted(set(prompt_root.glob('iter119*_task.md')) | set(prompt_root.glob('iter120*_task.md')))
    d = json.loads(receipt.read_text()) if receipt.exists() else dict(start_utc='2026-11-08T20:04:56Z', cleanup_start_utc=utc(),
             measured_clock='time.monotonic; nonsleeping Mac; all elapsed time charged',
             monotonic_start=time.monotonic(), df_before=run('df', '-k', '.').stdout,
             free_before_bytes=shutil.disk_usage(ROOT).free,
             recent_interval=interval, metadata_scan_paths=paths,
             prompt_scan_paths=[str(p) for p in prompts], candidates=[], deleted=[])
    d['metadata_scan_paths'] = sorted(set(d['metadata_scan_paths']) | set(paths))
    d['prompt_scan_paths'] = sorted(set(d['prompt_scan_paths']) | {str(p) for p in prompts})
    paths = d['metadata_scan_paths']
    prompts = [pathlib.Path(p) for p in d['prompt_scan_paths']]
    receipt.write_text(json.dumps(d, indent=2)+'\n')
    for name in CANDIDATES:
        old = next((x for x in d['candidates'] if x['directory']=='generated/'+name), None)
        if old and (not args.directory_slash_audit or old['ignored_returncode']==0
                    or old['tracked_children'] or old['grep_matches']):
            continue
        p = ROOT / 'generated' / name
        assert p.parent == ROOT / 'generated' and not p.is_symlink()
        step = int(re.search(r'(\d{4})$', name).group(1))
        assert step <= 1180
        if not p.is_dir():
            continue
        ignored_path = str(p.relative_to(ROOT)) + ('/' if args.directory_slash_audit else '')
        ignored = run('git', 'check-ignore', '-v', '--', ignored_path)
        tracked_children = run('git', 'ls-files', '--', str(p.relative_to(ROOT))).stdout.splitlines()
        # Fixed-string grep exposes only filenames, never packet/answer contents.
        refs = run('rg', '-l', '-F', '--', name, *paths, *map(str, prompts))
        assert refs.returncode in (0, 1), refs.stderr
        evidence = dict(directory=str(p.relative_to(ROOT)), step=step,
                        ignored_returncode=ignored.returncode, ignored_evidence=ignored.stdout.strip(),
                        ignored_path=ignored_path,
                        tracked_children=tracked_children, grep_returncode=refs.returncode,
                        grep_matches=refs.stdout.splitlines(),
                        scan_scope='exact metadata and prompt path lists; directory-name matches only')
        safe = ignored.returncode == 0 and not tracked_children and refs.returncode == 1
        evidence['eligible'] = safe
        if safe:
            evidence['allocated_kib'] = int(run('du', '-sk', str(p)).stdout.split()[0])
        if safe and args.delete and shutil.disk_usage(ROOT).free < 16 * 1024**3:
            evidence['delete_start_utc'] = utc()
            shutil.rmtree(p)
            evidence['deleted_utc'] = utc()
            d['deleted'].append(evidence['directory'])
        if old:
            evidence['prior_without_directory_slash'] = old
            d['candidates'][d['candidates'].index(old)] = evidence
        else:
            d['candidates'].append(evidence)
        d['df_after'] = run('df', '-k', '.').stdout
        d['free_after_bytes'] = shutil.disk_usage(ROOT).free
        receipt.write_text(json.dumps(d, indent=2)+'\n')
        print(json.dumps(evidence), flush=True)
    d['cleanup_end_utc'] = utc()
    d['free_after_bytes'] = shutil.disk_usage(ROOT).free
    d['target_15_gib'] = d['free_after_bytes'] >= 15 * 1024**3
    d['solver_minimum_8_gib'] = d['free_after_bytes'] >= 8 * 1024**3
    receipt.write_text(json.dumps(d, indent=2)+'\n')
    print(json.dumps({k:d[k] for k in ('deleted','free_before_bytes','free_after_bytes','target_15_gib','solver_minimum_8_gib')}))

if __name__ == '__main__':
    main()
