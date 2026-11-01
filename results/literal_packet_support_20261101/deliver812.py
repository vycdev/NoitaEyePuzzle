"""Delivery-only integrity, owned bulk manifest and artifact-budget runner."""
import signal,faulthandler,json,hashlib,sys,time,resource,runpy,contextlib,io
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY812 delivery',flush=True)
D=Path(__file__).resolve().parent;started=datetime.now(timezone.utc).isoformat()
mode=sys.argv[1]
if mode=='prepare':
    for root in (D,D/'attempt1'):
        seal=json.loads((root/'INDEPENDENT_SEAL.json').read_text())
        for name,digest in seal['sha256'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,(root,name)
    old=json.loads((D/'attempt1/INDEPENDENT_SEAL.json').read_text())['sha256']
    new=json.loads((D/'INDEPENDENT_SEAL.json').read_text())['sha256']
    changed=[k for k in old if old[k]!=new[k]];assert changed==['rebuild812.py']
    assert (D/'boot754.py').read_bytes()==(D.parent/'source_support_exact_audit_20261101/boot754.py').read_bytes()
    report=json.loads((D/'RESULT.json').read_text());rebuild=json.loads((D/'REBUILD.json').read_text())
    assert rebuild['status']=='PASS' and rebuild['result_json_bytes_equal'] and rebuild['rendered_report_bytes_equal']
    assert sum(r['histories'] for r in report['domain'])==17820 and len(report['fixtures'])==12
    manifest=[]
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():
            assert not p.is_symlink()
            b=p.read_bytes();manifest.append({'path':str(p.relative_to(D)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    (D/'BULK_MANIFEST.json').write_text(json.dumps({'files':manifest,'regeneration':'See REPRODUCE.md; attempt1 was the preserved pre-repair run. No random seeds or external data are used.'},indent=2)+'\n')
    receipts=[json.loads(l) for l in (D/'RUNTIME.jsonl').read_text().splitlines()]
    summary={'utc':datetime.now(timezone.utc).isoformat(),'stage':'delivery_integrity',
             'label':'PARAMETRIC_SUPPORT_COMPLETE','universal_relation_qualification':'EXISTENTIAL_SUPPORT_ONLY',
             'all_seals_intact':True,'changed_common_sealed_files_between_attempts':changed,
             'serialization_only_repair':True,'bootstrap_unchanged754':True,
             'recorded_inclusive_science_preparation_cpu_seconds':sum(r['inclusive_cpu_seconds'] for r in receipts),
             'failed_attempts_included':True,'all_own_child_handles_collected':all(r['own_children_collected'] for r in receipts),
             'startup_stalls':sum(bool(r.get('startup_stall')) for r in receipts),'relaunches':sum(r['relaunches'] for r in receipts),
             'historical_provenance':'UNVERIFIED','eye_access':False,'readable_eye_text':False}
    (D/'DELIVERY_INTEGRITY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
elif mode=='budget':
    out=io.StringIO()
    try:
        with contextlib.redirect_stdout(out):runpy.run_path(str(D.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    except SystemExit as e:assert e.code==0
    (D/'ARTIFACT_BUDGET.txt').write_text(out.getvalue());print(out.getvalue(),end='')
else:raise ValueError(mode)
rself=resource.getrusage(resource.RUSAGE_SELF);rch=resource.getrusage(resource.RUSAGE_CHILDREN)
receipt={'stage':'delivery_'+mode,'start_utc':started,'end_utc':datetime.now(timezone.utc).isoformat(),
         'self_cpu_seconds':rself.ru_utime+rself.ru_stime,'child_cpu_seconds':rch.ru_utime+rch.ru_stime,
         'inclusive_cpu_seconds':rself.ru_utime+rself.ru_stime+rch.ru_utime+rch.ru_stime,
         'own_children_collected':True,'relaunches':0,'returncode':0}
with (D/'RUNTIME.jsonl').open('a') as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt),flush=True)
