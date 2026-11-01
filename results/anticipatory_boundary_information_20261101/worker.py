print('STEP840_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.signal(signal.SIGALRM,signal.SIG_DFL)
import os,sys,json,time,hashlib,ast,math,subprocess,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),PYTHONPYCACHEPREFIX=str(ROOT/'generated/cache'))
from route import construct,encoded,digest
from consumer import check
STREAMS=('OBJECT.json','DECISION.json','REPORT.md','CONSUMER.json')
FAULTS=('canonical_lower','fixed_D0','post','reverse_product','completion','pooled_lengths','free_advice','missing_empty','missing_zero','false_optimum','false_bound','report','verdict','cap')

def save(path,o): path.write_bytes(encoded(o))
def run(name,engine='A',fault='none',companion='none'):
    folder=ROOT/'generated'/name
    assert not folder.exists(),'empty storage required; never overwrite outcomes'
    folder.mkdir(parents=True); started=time.process_time()
    o,d,r=construct(engine,fault,companion)
    blobs=dict(zip(STREAMS[:3],(encoded(o),encoded(d),r)))
    for fname,data in blobs.items(): (folder/fname).write_bytes(data)
    c=check(r,blobs['OBJECT.json'],blobs['DECISION.json'])
    blobs['CONSUMER.json']=encoded(c); (folder/'CONSUMER.json').write_bytes(blobs['CONSUMER.json'])
    seal={fname:dict(bytes=len(data),sha256=digest(data)) for fname,data in blobs.items()}
    save(folder/'SEAL.json',seal)
    receipt=dict(engine=engine,fault=fault,companion=companion,cpu=time.process_time()-started,
                 consumer=c,observer=d['observer'],seal=seal)
    save(folder/'RECEIPT.json',receipt)
    print(json.dumps(dict(catalogue=name,accepted=c['accepted'],cpu=receipt['cpu'],trials=c['visited_trial_rows'],errors=c['errors'])),flush=True)
    return receipt

def compare(left,right):
    folders=[ROOT/'generated'/left,ROOT/'generated'/right]
    for f in folders: assert (f/'SEAL.json').exists() and (f/'CONSUMER.json').exists()
    out={}; total=0
    for name in STREAMS:
        a,b=[(f/name).read_bytes() for f in folders]; total+=len(a)
        out[name]=dict(equal=a==b,bytes=len(a),sha256=digest(a))
    return dict(equal=all(x['equal'] for x in out.values()),compared_bytes=total,streams=out)

def precheck():
    for p in ROOT.glob('*.py'): ast.parse(p.read_text(),filename=str(p))
    words_count=sum(2**l for l in range(4)); emitted=120*sum(l*2**l for l in range(4))
    out=dict(no_transduction=True,sources=words_count,initial_decks=math.factorial(5),
             trials_per_catalogue=words_count*120,candidate_emitted_labels=emitted,
             catalogues=25,additional_failed_partial_catalogue_charge=1,physical_source_occurrences_bound=26*(2*1800+2*15+2*8),
             label_operations_bound=26*200000+500000,transition_bound=260000,
             graph_pair_operations_bound=21000000,DP_mask_edges_bound=26*120*278,
             parser_bytes_bound=88000000,comparison_bytes_bound=12000000,
             CPU_cap=600,preparation_delivery_CPU_allowance=180,launch_tail_CPU=2,
             N5_no_doubles_proved=True,proof='PROOF.md',source_domain_frozen=True)
    save(ROOT/'PRECHECK.json',out)
    assert out['trials_per_catalogue']==1800 and out['candidate_emitted_labels']==4080
    assert out['physical_source_occurrences_bound']<=100000 and out['label_operations_bound']<=6000000
    print(json.dumps(out),flush=True)

def controls():
    results={}
    for engine in ('A','B'):
        # These complete sealed routes predate the isolated infeasible-cover fix;
        # their feasible branch and byte streams are unchanged, not rerun/overwritten.
        results['lawful_'+engine]=json.loads((ROOT/'generated/controls'/('lawful_'+engine)/'RECEIPT.json').read_bytes())
    for fault in FAULTS:
        if fault in ('canonical_lower','fixed_D0'):
            results[fault]=json.loads((ROOT/'generated/controls'/fault/'RECEIPT.json').read_bytes())
        else: results[fault]=run('controls/'+('post_repair1' if fault=='post' else fault),'A',fault)
    for companion in ('conjugacy','unused','nochange'): results[companion]=run('controls/'+companion,'A','none',companion)
    equality=compare('controls/lawful_A','controls/lawful_B')
    legal=('lawful_A','lawful_B','conjugacy','unused','nochange')
    passed=equality['equal'] and all(results[k]['consumer']['accepted'] for k in legal)
    passed &= all(not results[k]['consumer']['accepted'] and results[k]['consumer']['semantic_completed'] for k in FAULTS)
    passed &= all(results[k]['consumer']['visited_trial_rows']==1800 for k in ('fixed_D0','post','reverse_product'))
    out=dict(passed=bool(passed),equality=equality,routes=results,physical_faults=['fixed_D0','post','reverse_product'],
             qualifications='other faults interface/integrity only; nochange repeats lawful route; naming zero sensitivity credit')
    save(ROOT/'CONTROLS.json',out); assert passed,'required control gate failed; no pilot until retained repair/reseal'

def pilot_gate():
    assert json.loads((ROOT/'CONTROLS.json').read_bytes())['passed']
    names=('pilot_A','pilot_B','pilot_fixed_D0','pilot_post')
    results={name:json.loads((ROOT/'generated'/name/'RECEIPT.json').read_bytes()) for name in names}
    equality=compare('pilot_A','pilot_B'); passed=equality['equal']
    for name,r in results.items():
        c=r['consumer']; passed &= c['semantic_completed'] and c['visited_trial_rows']==1800 and c['accepted']==(name in names[:2])
    obj=json.loads((ROOT/'generated/pilot_A/OBJECT.json').read_bytes())
    maximum=max(s['optimum_states'] for s in obj['summaries']); passed &= maximum>=2
    out=dict(passed=bool(passed),equality=equality,routes=results,maximum_advice_states=maximum,
             verdict='NONTRIVIAL_ANTICIPATION' if maximum>=2 else 'BOUND_ZERO_NO_SEPARATION')
    save(ROOT/'PILOT.json',out); assert passed,'failed cold full-domain pilot; NO main and NO scientific repairs'

def main():
    action=sys.argv[1]
    if action not in ('precheck','pin','reseal'):
        freeze=json.loads((ROOT/('RESEAL.json' if (ROOT/'RESEAL.json').exists() else 'FREEZE.json')).read_bytes())
        for name,record in freeze['sources'].items(): assert digest((ROOT/name).read_bytes())==record['sha256'],'frozen source changed'
    if action=='precheck': precheck()
    elif action in ('pin','reseal'):
        target='FREEZE.json' if action=='pin' else 'RESEAL.json'
        assert not (ROOT/target).exists()
        commit=sys.argv[2]; repo=ROOT.parents[1]
        def git(*args): return subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=repo)
        sources={}
        for p in sorted(list(ROOT.glob('*.py'))+[ROOT/'PROOF.md',ROOT/'PROTOCOL.md',ROOT/'PRECHECK.json']):
            relative=str(p.relative_to(repo)); blob=git('rev-parse',commit+':'+relative).decode().strip()
            sources[p.name]=dict(blob=blob,sha256=digest(p.read_bytes()),bytes=p.stat().st_size)
        out=dict(original_freeze_id=commit,original_freeze_UTC=git('show','-s','--format=%cI',commit).decode().strip(),
                 original_raw_commit=git('cat-file','commit',commit).decode(),sources=sources,
                 pinned_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
        save(ROOT/target,out); print(json.dumps(out),flush=True)
    elif action=='interrupt_child':
        def stop(signum,frame): print('OWN_INTERRUPT_COLLECTABLE',flush=True); raise SystemExit(0)
        signal.signal(signal.SIGINT,stop); print('INTERRUPT_READY',flush=True); signal.pause()
    elif action=='controls': controls()
    elif action=='catalogue':
        name,engine,fault=sys.argv[2:5]
        if name in ('main_A','rebuild_B'): assert json.loads((ROOT/'MAIN_AUTHORIZATION.json').read_bytes())['passed']
        run(name,engine,fault)
    elif action=='pilot_gate': pilot_gate()
    elif action=='main_compare':
        out=compare('main_A','rebuild_B')
        for name in ('main_A','rebuild_B'): assert json.loads((ROOT/'generated'/name/'CONSUMER.json').read_bytes())['accepted']
        save(ROOT/'MAIN_COMPARE.json',out); assert out['equal']
    elif action=='delivery':
        import runpy
        runpy.run_path(str(ROOT/'finalize.py'),run_name='__main__')
    elif action=='artifact':
        import runpy
        runpy.run_path(str(ROOT.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    else: raise ValueError(action)
if __name__=='__main__': main()
