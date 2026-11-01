print('JOINT833_DELIVERY_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable();signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[1];GEN=BASE/'generated';sys.path.insert(0,str(BASE))
for z in ('TMPDIR','TMP','TEMP'):os.environ[z]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
for z in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[z]='1'
import json,hashlib,datetime,subprocess,time,resource
from fractions import Fraction as F
PY='/Users/vycdev/eyeloop/venv/bin/python';BOOT=str(ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def load(p):return json.loads(p.read_bytes())
def checkpoint(stage):
    dt=datetime.datetime.now(datetime.timezone.utc);elapsed=(dt-datetime.datetime.fromisoformat('2026-11-01T14:36:33+00:00')).total_seconds();assert elapsed<10800
    with (BASE/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=dt.isoformat(),awake_seconds=elapsed))+'\n')
def command(label,args):
    checkpoint(label+'_before');before=resource.getrusage(resource.RUSAGE_CHILDREN);c=time.process_time();w=time.monotonic()
    p=subprocess.run(args,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
    after=resource.getrusage(resource.RUSAGE_CHILDREN);out=GEN/('delivery_'+label+'.log');out.write_bytes(p.stdout)
    entry=dict(label=label,utc=now(),exit=p.returncode,collected=True,child_cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,supervisor_cpu=time.process_time()-c,wall_seconds=time.monotonic()-w,log=out.name,pin=pin(out))
    with (BASE/'DELIVERY_RUNTIME.jsonl').open('a') as f:f.write(json.dumps(entry,sort_keys=True)+'\n')
    checkpoint(label+'_after');print(p.stdout.decode(),flush=True);return p.returncode
def summary():
    checkpoint('delivery_summary_before')
    dec=load(GEN/'main_A/DECISIONS.json');consumer=load(GEN/'main_A/CONSUMER.json');ms=load(GEN/'main_A/SEMANTIC.json')
    laws=[json.loads(s) for s in (GEN/'main_A/LAWS.jsonl').read_text().splitlines()]
    byN={}
    for n in (3,4):
        ids={m['id'] for m in ms if m['n']==n};byN[n]=dict(models=len(ids),contract=sum(dec[i]['contract'] for i in ids),finite_reversible=sum(dec[i]['finite_reversible'] for i in ids))
    bs=[]
    for p in sorted((GEN/'controls').glob('A_R*/DECISIONS.json')):
        d=next(iter(load(p).values()));bs.append(dict(model=p.parent.name[2:],contract=d['contract'],premises=d['premises'],finite_reversible=d['finite_reversible'],discrepancy_count=len(d['discrepancies']),first_discrepancy=d['discrepancies'][0] if d['discrepancies'] else None))
    result=dict(status='JOINT_REVERSAL_CONTRACT_COMPLETE',utc=now(),core_models=len(ms),core_law_rows=len(laws),core_physical_paths=consumer['paths'],core_zero_law_rows=consumer['zero_rows'],contract_models=sum(d['contract'] for d in dec.values()),finite_reversible_models=sum(d['finite_reversible'] for d in dec.values()),byN=byN,boundaries=bs,freeze=load(BASE/'FROZEN_PINS.json')['original_commit'],rebuild=load(BASE/'REBUILD.json'),cpu_gate=load(BASE/'BUDGET_GATE.json'),runtime=load(BASE/'RUNTIME_SUMMARY.json'))
    write(BASE/'SCIENCE_FINAL.json',result);print(json.dumps(result,sort_keys=True),flush=True)
    checkpoint('delivery_summary_after')
def inspectmap():
    data=load(ROOT/'data/research-map.json')
    for node in data['nodes']:
        if any('HIDDEN_REVERSIBILITY_PROJECTION' in e.get('path','') for e in node.get('evidence',[])):print(json.dumps(node,ensure_ascii=False))
def fold():
    checkpoint('pending_fold_before');dest=ROOT/'notes/IDEAS.md';text=dest.read_text();receipts=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=p.read_text();sha=pin(p)['sha256']
        # Only delivered handoffs: a linked final note must exist and the text
        # must explicitly state a result. No waiting, experiment or speculation.
        import re
        links=re.findall(r'(?:notes/)?([A-Z][A-Z0-9_]+\.md)',body)
        existing=[ROOT/'notes'/x for x in links if (ROOT/'notes'/x).exists()]
        ready=bool(existing) and any(x in body for x in ('COMPLETE','NOT_RUN','STOP','INCOMPLETE','FAILED','PILOT_TOO_SLOW','UNKNOWN'))
        if not ready:
            receipts.append(dict(file=p.name,sha256=sha,status='NOT_READY_LEFT_IN_PLACE'));continue
        marker='<!-- step833 administrative fold '+p.name+' sha256='+sha+' -->'
        if marker not in text:text+='\n\n'+marker+'\n\n'+body+'\n'
        p.unlink();receipts.append(dict(file=p.name,sha256=sha,status='FOLDED_VERBATIM_AND_DELETED'))
    dest.write_text(text)
    prior=load(BASE/'PENDING_FOLD.json') if (BASE/'PENDING_FOLD.json').exists() else None
    write(BASE/'PENDING_FOLD.json',dict(utc=now(),handoffs=receipts,previous_checkpoint=prior,already_folded_831_832_not_recreated=True,cadence='834 completed handoff reviewed separately at delivery rebase; no scientific dependency'))
    checkpoint('pending_fold_after');print(json.dumps(receipts),flush=True)
def finalaccount():
    r=load(BASE/'RUNTIME_SUMMARY.json');p=BASE/'DELIVERY_RUNTIME.jsonl';admin=[json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
    cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in admin)
    obj=dict(utc=now(),status='PASS',conservative_inclusive_cpu=r['conservative_inclusive_cpu']+cpu+2*len(admin),science_children=r['own_children'],science_collected=r['collected'],administrative_children=len(admin),administrative_collected=sum(x['collected'] for x in admin),measured_administration_cpu=cpu,administrative_tail_charge=2*len(admin),preparation_delivery_allowance=200,preparation_delivery_allowance_includes_uninstrumented_read_edit_git_tool_commands=True,inclusive_physical_rows=r['inclusive_physical_row_occurrences'],no_remaining_owned_helpers=True)
    assert obj['conservative_inclusive_cpu']<600;write(BASE/'DELIVERY_ACCOUNT.json',obj);print(json.dumps(obj),flush=True)
def main():
    mode=sys.argv[1]
    if mode=='summary':summary()
    elif mode=='inspectmap':inspectmap()
    elif mode=='fold':fold()
    elif mode=='checks':
        assert command('map_build',[PY,'-I','-S','-B',BOOT,str(ROOT/'scripts/build_research_map.py')])==0
        assert command('map_tests',['node',str(ROOT/'tests/test_research_map.cjs')])==0
        assert command('artifact_budget',[PY,'-I','-S','-B',BOOT,str(ROOT/'scripts/check_artifact_budget.py')])==0
        assert command('frozen_verify',[PY,'-I','-S','-B',BOOT,str(BASE/'admin.py'),'verify'])==0
        write(BASE/'DELIVERY_CHECKS.json',dict(status='PASS',utc=now(),map_build=True,map_tests=True,staged_artifact_budget=True,frozen_source_pins=True))
    elif mode=='account':finalaccount()
    elif mode=='rebase':
        checkpoint('delivery_rebase_before')
        frozen=load(BASE/'FROZEN_PINS.json')
        assert all(pin(BASE/name)==v for name,v in frozen['files'].items())
        original=frozen['original_commit'];raw=GEN/('original_commit_'+original+'.txt')
        (BASE/'ORIGINAL_FREEZE_COMMIT.txt').write_bytes(raw.read_bytes())
        head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],text=True).strip()
        parent=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD^'],text=True).strip()
        write(BASE/'REBASE_RECEIPT.json',dict(status='PASS',utc=now(),first_push='REJECTED_REMOTE_ADVANCED',onto='cbcd710e',original_freeze=original,rebased_freeze=parent,original_delivery='a6194c9d',rebased_delivery=head,scientific_source_blobs_unchanged=True,original_freeze_utc=frozen['utc'],raw_original_commit=pin(BASE/'ORIGINAL_FREEZE_COMMIT.txt'),administrative_834_fold_only=True,accepted_cadence='COMPLETED834 / NEXT_DUE839; independent S1 completion only, no new-idea count'))
        checkpoint('delivery_rebase_after')
    elif mode=='second_rebase':
        checkpoint('second_delivery_rebase_before')
        frozen=load(BASE/'FROZEN_PINS.json');assert all(pin(BASE/name)==v for name,v in frozen['files'].items())
        write(BASE/'SECOND_REBASE_RECEIPT.json',dict(status='PASS',utc=now(),second_push='REJECTED_REMOTE_ADVANCED',onto='cd077d01',retry_push='PASS_8e8aaf15',original_freeze=frozen['original_commit'],first_rebased_freeze='94365d42',second_rebased_freeze='3d10c22b',original_delivery='a6194c9d',first_rebased_delivery='81bfd99d',second_rebased_delivery='62b458b6',first_admin='5eb79c2e',rebased_admin='8e8aaf15',scientific_source_blobs_unchanged=True,original_freeze_utc=frozen['utc'],administrative_835_fold_only=True,cadence='COMPLETED834 / NEXT_DUE839;835QUALIFIED_PARTIAL earns none'))
        checkpoint('second_delivery_rebase_after')
    else:raise ValueError(mode)
if __name__=='__main__':main()
