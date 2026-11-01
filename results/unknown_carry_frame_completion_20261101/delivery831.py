print('ENTRY831_DELIVERY',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os,sys,json,resource,datetime,subprocess,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
from transfer831 import canonical,digest

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,obj):(D/name).write_bytes(canonical(obj))
def git(*a,env=None):return subprocess.check_output(['git','-c','core.preloadIndex=false','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=ROOT,env=env)

def summary():
    names=('pilotA','pilotB','mainA','rebuildB');rr={n:json.loads((D/'generated'/f'{n}_receipt.json').read_bytes()) for n in names}
    locals_=[(D/'generated'/f'{n}_local.json').read_bytes() for n in names]
    assert len(set(locals_))==1,'LOCAL_CERTIFICATE_BYTES'
    lc=json.loads(locals_[0]);native=sum(x['key'][0]==83 for x in lc['cache']);assert native==249
    requests={n:dict(transfer_requests=r['transfer_requests'],cache_hits=r['cache_hits'],immediate=r['immediate'],
        local_calls=r['local_calls']) for n,r in rr.items()}
    effects={}
    for name in ('break_shared_carry','sum_initial_twice','multiply_marginals','include_unused_rankT','drop_endpoint','drop_crop','omit_multiplicity','alter_count'):
        rows=json.loads((D/'generated/controls'/name/'SEMANTIC.json').read_bytes())['rows']
        effects[name]={x['input']['id']:x['result']['count'] for x in rows}
    per_cat_projection=48*28+192*35+1024*24;assert per_cat_projection*4==130560
    save('WORK_ACCOUNTING.json',dict(utc=utc(),physical_query_charge=json.loads((D/'SCIENCE_FINAL.json').read_bytes())['inclusive_physical_queries'],
        definition='Global exact-count evaluations, oracle count lookups, uncached local calls, independent native checks and mutated report rows; sealed byte comparisons and witness arithmetic are not new count queries.',
        native_local_calls_per_catalogue=native,tiny_and_fixture_local_calls_per_catalogue=1057-native,
        local_cache_bytes=len(locals_[0]),local_certificate_bytes_equal=True,requests=requests,
        oracle_rank_tuples_without_initial_per_catalogue=16+64+256,oracle_initial_rank_tuple_emissions_per_catalogue=1264,
        crop_projection_events_per_catalogue=per_cat_projection,anchor_bucket_updates_per_catalogue=4*per_cat_projection,
        full_literal_permutations_scanned_per_catalogue=36,control_effects=effects,
        bound_padding_per_catalogue=100,original828_accounting_preserved=37887,
        witness_frame_checks_catalogues=126624,witness_frame_checks_comparisons=31656,
        nonworker_cpu_charged_via_allowance_s=120))

def artifact():
    # Check the actual staged changes and a separate staged view including original freeze.
    # Isolated index is task-local; the real user's index is never replaced.
    script=str(ROOT/'scripts/check_artifact_budget.py')
    command=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',str(ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'),script]
    env=os.environ.copy();env.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',
        GIT_CONFIG_KEY_1='gc.auto',GIT_CONFIG_VALUE_1='0',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',
        GIT_CONFIG_KEY_3='core.preloadIndex',GIT_CONFIG_VALUE_3='false')
    actual=subprocess.check_output(command,cwd=ROOT,env=env).decode()
    idx=D/'generated/artifact_full_index';env['GIT_INDEX_FILE']=str(idx)
    audit=D/'generated/artifact_audit.git'
    assert not audit.exists()
    git('init','--bare','--quiet',str(audit))
    env.update(GIT_DIR=str(audit),GIT_WORK_TREE=str(ROOT),GIT_OBJECT_DIRECTORY=str(ROOT/'.git/objects'))
    # An unborn HEAD makes every owned file an addition, including the original
    # freeze; an empty index alone would still compare against the real HEAD.
    git('read-tree','--empty',env=env)
    git('add','--',str(D.relative_to(ROOT)),'notes/UNKNOWN_CARRY_FRAME_COMPLETION_20261101.md','notes/pending/step831_IDEAS_ROWS.md',env=env)
    full=subprocess.check_output(command,cwd=ROOT,env=env).decode()
    (D/'ARTIFACT_BUDGET.txt').write_text('ACTUAL STAGED\n'+actual+'\nALL831 OWNED (isolated unborn HEAD/index)\n'+full)
    idx.unlink();shutil.rmtree(audit)
    print(actual+full)

mode=sys.argv[1]
with (D/'CHECKPOINTS.jsonl').open('ab') as out:out.write(canonical(dict(utc=utc(),stage='before_delivery_'+mode)))
if mode=='summary':summary()
elif mode=='artifact':artifact()
else:raise ValueError(mode)
with (D/'CHECKPOINTS.jsonl').open('ab') as out:out.write(canonical(dict(utc=utc(),stage='delivery_'+mode+'_complete')))
r=resource.getrusage(resource.RUSAGE_SELF);c=resource.getrusage(resource.RUSAGE_CHILDREN)
with (D/'ADMIN_CPU.jsonl').open('ab') as out:out.write(canonical(dict(utc=utc(),mode=mode,self_cpu_s=r.ru_utime+r.ru_stime,child_cpu_s=c.ru_utime+c.ru_stime,covered_by120s_allowance=True)))
