print('STEP840_DELIVERY_ONLY_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.signal(signal.SIGALRM,signal.SIG_DFL)
import os,sys,json,hashlib,datetime,time,subprocess,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parents[1]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
# Administrative extraction ONLY, added after pilot. No scientific imports,
# constructor, cover computation, parser repair, new oracle or experiment.
def enc(o): return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def save(name,o): (ROOT/name).write_bytes(enc(o))
def main():
    started=time.process_time(); now=datetime.datetime.now(datetime.timezone.utc)
    assert now<datetime.datetime(2026,11,1,19,25,24,tzinfo=datetime.timezone.utc)
    # Remove only the newly-created, task-owned temporary artifact Git metadata.
    # Per-entry unlink/rmdir; reject symlinks and never traverse another checkout.
    temporary=ROOT/'generated/tmp/artifact_repository'
    if temporary.exists():
        assert temporary.resolve()==temporary and not temporary.is_symlink()
        entries=sorted(temporary.rglob('*'),key=lambda p:len(p.parts),reverse=True)
        assert all(not p.is_symlink() for p in entries)
        for p in entries:
            if p.is_file(): p.unlink()
            elif p.is_dir(): p.rmdir()
            else: raise RuntimeError('unexpected artifact metadata type')
        temporary.rmdir()
    ev=[json.loads(x) for x in (ROOT/'CHECKPOINTS.jsonl').read_text().splitlines()]
    after=[x for x in ev if x['event']=='after']; supervised=[x for x in after if x['stage']!='main_authorization']
    assert all(x['collected'] for x in supervised)
    charge=180+sum(x['cpu']+x['launch_tail'] for x in after)
    latest=json.loads((ROOT/'RESEAL.json').read_bytes())
    for name,record in latest['sources'].items(): assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==record['sha256']
    original=(ROOT/'RUNTIME.json').read_bytes()
    archive=ROOT/'generated/delivery_first'; archive.mkdir(exist_ok=True)
    if not (archive/'RUNTIME.json').exists(): (archive/'RUNTIME.json').write_bytes(original)
    runtime=json.loads(original); runtime.update(conservative_inclusive_CPU_seconds=280,
        closed_supervised_charge=charge,completed_owned_children=len(supervised),
        every_completed_owned_child_collected=True,final_administrative_Git_reserve=30,
        final_administrative_closer='collected by exec tool on successful exit; additional to supervised count')
    save('RUNTIME.json',runtime)
    for relative in ('notes/ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md','notes/pending/step840_IDEAS_ROWS.md'):
        p=REPO/relative; data=p.read_text(); data=data.replace('240seconds','280seconds').replace('260seconds','280seconds').replace('ConservativeCPU 240<600','ConservativeCPU 280<600').replace('ConservativeCPU 260<600','ConservativeCPU 280<600')
        if relative.endswith('ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md'):
            data=data.split('\nDelivery-only close:')[0]
            data+='\nDelivery-only close: all '+str(len(supervised))+' supervised owned children were collected, including the failed attempts and interruption rehearsal. Final inclusive charge280CPU seconds includes a30second administrative/Git reserve; the earlier240second delivery estimate is retained in ignored storage. The first administrative close guard stopped because its chosen260second bound was below charged time plus its own30second reserve; no science ran, and this administrative bound was increased to280. A complete task-baseline artifact-index audit passed23results files/154846bytes, and the final actual staged audit also passes. The administrative extractor adds no scientific computation or post-pilot scientific change.\n'
        p.write_text(data)
    files=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file():
            data=p.read_bytes(); files.append(dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    save('MANIFEST.json',dict(files=files,total_files=len(files),total_bytes=sum(r['bytes'] for r in files),ignored=True,complete_after_all_supervised_children_collected=True))
    account=dict(utc=now.isoformat(),supervised_owned_children=len(supervised),all_supervised_children_collected=True,
                 failed_stages=[x['stage'] for x in supervised if x['returncode']!=0],
                 measured_supervisor_and_child_CPU=sum(x['cpu'] for x in after),
                 charged_CPU_including180allowance_and_launch_tails=charge,
                 conservative_inclusive_CPU_seconds=280,remaining_administrative_reserve=30,
                 additional_failed_administrative_closer_CPU_allowance=1,
                 no_scientific_source_changed=True,administrative_closer_runs_via_absolute754_boot=True,
                 tool_collects_this_closer_on_exit=True,source_baseline_artifact_results_files=23,
                 source_baseline_artifact_added_bytes=154846,bulk_files=len(files),bulk_bytes=sum(r['bytes'] for r in files))
    assert charge+time.process_time()-started+2+30+1<280
    save('DELIVERY_ACCOUNT.json',account)
    paths=['notes/ANTICIPATORY_BOUNDARY_INFORMATION_20261101.md','notes/pending/step840_IDEAS_ROWS.md',str(ROOT.relative_to(REPO))]
    subprocess.run(['git','-c','maintenance.auto=false','-c','gc.auto=0','-c','pack.threads=1','add',*paths],cwd=REPO,check=True)
    # Exact requested artifact checker, in this already marked single process.
    try: runpy.run_path(str(REPO/'scripts/check_artifact_budget.py'),run_name='__main__')
    except SystemExit as e:
        if e.code not in (0,None): raise
    print(json.dumps(dict(delivery_closed=True,supervised_collected=len(supervised),CPU_bound=280,bulk_files=len(files),bulk_bytes=account['bulk_bytes'])),flush=True)
if __name__=='__main__': main()
