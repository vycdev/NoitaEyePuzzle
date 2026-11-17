"""Two single-thread workers, timed native children, sealed synthetic outputs."""
from b2_1358_common import *
import resource, types
def solver_functions():
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    ns=dict(globals());ns.update(np=np,linear_sum_assignment=linear_sum_assignment)
    real=subprocess
    class ObservedProcess:
        def __init__(self,*args,**kw):
            clock('native_helper_before',True)
            self.before=resource.getrusage(resource.RUSAGE_CHILDREN);self.start=time.monotonic()
            self.p=real.Popen(*args,**kw);self.done=False
            event('HELPERS',dict(event='launch',pid=self.p.pid,argv=list(map(str,args[0]))))
        def __getattr__(self,name):return getattr(self.p,name)
        def wait(self,*args,**kw):
            rc=self.p.wait(*args,**kw)
            if not self.done:
                after=resource.getrusage(resource.RUSAGE_CHILDREN)
                event('HELPERS',dict(event='reap',pid=self.p.pid,returncode=rc,seconds=time.monotonic()-self.start,cpu_seconds=(after.ru_utime-self.before.ru_utime)+(after.ru_stime-self.before.ru_stime)));self.done=True
            return rc
    def observed_run(*args,**kw):
        clock('round_helper_before',True);start=time.monotonic()
        event('HELPERS',dict(event='run_start',argv=list(map(str,args[0])),timeout=kw.get('timeout')))
        try:return real.run(*args,**kw)
        finally:event('HELPERS',dict(event='run_reaped',argv=list(map(str,args[0])),seconds=time.monotonic()-start))
    ns['subprocess']=types.SimpleNamespace(Popen=ObservedProcess,run=observed_run)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    return ns['solve']
def assert_freeze():
    f=read(R/'RUN_FREEZE.json')
    for v in f['source_pins']+[f['search_binary'],f['recombine_binary'],f['banks_binary']]:assert pin(ROOT/v['path'])==v,('FROZEN_PIN',v['path'])
    return f
def pipeline():
    priority();tag,arm=sys.argv[2:4];f=assert_freeze()
    p=read(G/f'inputs/{tag}.json');bank=G/f'banks/{tag}_d1.bank' if arm=='one' else G/f'banks/{tag}_d2_deg.bank'
    seed=read(R/'BANK_FREEZE.json')['seeds']['dev_recombine'].get(tag,135800900)
    if tag in TAGS:assert pin(bank)==f['banks'][tag][arm]
    started=time.monotonic();stem=G/f'outputs/{tag}_{arm}'
    cap=f['ascent_seconds'];native_input(p,Path(str(stem)+'.in'))
    with Path(str(stem)+'.log').open('w') as fd:
        run([G/'recombine',str(stem)+'.in',G/f'lm_{p["language"]}.bin',G/f'inputs/{tag}.pool',stem,cap,seed,str(stem)+'.receipt.json',bank],tag+'_'+arm+'_ascent',timeout=cap+20,stdout=fd,stderr=fd)
    candidates=[];solve=solver_functions()
    for i in range(2):
        op=Path(str(stem)+f'_top{i}.json');o=parse(str(stem)+f'_top{i}.native');o['certificate']=certificate(p,o['key'],o['plaintext']);write(op,o);candidates.append(op)
        event('COMPONENT_SEALS',dict(tag=tag,arm=arm,component=f'top{i}',output=pin(op)))
    for i in range(2):
        warm=Path(str(stem)+f'_top{i}.json');op=Path(str(stem)+f'_polish{i}.json')
        os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
        solve(G/f'inputs/{tag}.json',op,300,seed+i+1,warm)
        candidates.append(op);event('COMPONENT_SEALS',dict(tag=tag,arm=arm,component=f'polish{i}',output=pin(op)))
    best=select(p,candidates);o=read(best);o.update(selected_from=str(best.relative_to(ROOT)),pipeline_seconds=time.monotonic()-started,nominal_worker_seconds=cap+600)
    final=Path(str(stem)+'.json');write(final,o)
    dump(f'SEALED_{tag}_{arm}',dict(tag=tag,arm=arm,sealed_utc=utc(),output=pin(final),components=[pin(x) for x in candidates],receipt=pin(str(stem)+'.receipt.json'),bank=pin(bank),pipeline_seconds=o['pipeline_seconds'],nominal_worker_seconds=cap+600))
def pool_child():
    priority();j=int(sys.argv[2]);assert_freeze()
    cap=[1200,1200,1200,600,600,600][j]
    os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
    op=G/f'outputs/null_pool{j}.json';assert not op.exists()
    solver_functions()(G/'inputs/null.json',op,cap,135810000+j)
    event('NULL_POOL_SEALS',dict(restart=j,cap=cap,seed=135810000+j,output=pin(op)))
def jobs(specs,label,absolute_ceiling):
    clock(label+'_before',True);queue=specs[:];live=[]
    try:
        while queue or live:
            while queue and len(live)<2:
                s=queue.pop(0);clock(label+'_child_before',True,tag=s['tag'])
                assert clock(label+'_ceiling_check')+s['cap']+30<absolute_ceiling,'STAGE_CUMULATIVE_CEILING'
                fd=(G/f'outputs/{s["tag"]}.worker.log').open('w');started=time.monotonic()
                p=subprocess.Popen([PY,'-B',str(ROOT/'scripts/b2_1358_run.py'),*s['args']],stdout=fd,stderr=fd,start_new_session=True)
                event('WORKERS',dict(event='launch',stage=label,tag=s['tag'],pid=p.pid,cap=s['cap'],args=s['args']))
                live.append(dict(p=p,s=s,fd=fd,start=started))
            for x in live[:]:
                p=x['p'];s=x['s']
                if time.monotonic()-x['start']>s['cap']+30 and p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
                if p.poll() is None:continue
                p.wait();x['fd'].close();live.remove(x)
                event('WORKERS',dict(event='reap',stage=label,tag=s['tag'],pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-x['start']))
                assert p.returncode==0,(s,p.returncode)
            if live:time.sleep(2)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            event('WORKERS',dict(event='reap',stage=label,tag=x['s']['tag'],pid=x['p'].pid,returncode=x['p'].returncode,terminated=True));x['fd'].close()
    clock(label+'_sealed')
def readability():
    import numpy as np
    old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(ROOT/old['rule_source']['path'])==old['rule_source']
    for v in old['training']:
        src=ROOT/'generated/rp1348/books'/Path(v['path']).name;assert pin(src)['sha256']==v['sha256'];shutil.copyfile(src,G/'books'/src.name)
    ns=dict(globals());ns.update(np=np,ABC='abcdefghijklmnopqrstuvwxyz ',_MODEL=None)
    defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    ns['model']();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    o=read(G/'outputs/null_two.json');p=read(G/'inputs/null.json')
    f=ns['features'](o['plaintext']);g=ns['independent_features'](o['plaintext'])
    assert all(abs(f[k]-g[k])<1e-7 for k in f)
    return dict(certified=certificate(p,o['key'],o['plaintext']),readable=f['accepted_v3'],features=f,independent_features=g,output=pin(G/'outputs/null_two.json'),frozen_rule=old['rule_source'],table=pin(G/'lm27.npy'))
def sealed_grade(tag):
    rows={}
    for arm in ('one','two'):
        seal=read(R/f'SEALED_{tag}_{arm}.json')
        for v in [seal['output'],*seal['components'],seal['receipt'],seal['bank']]:assert pin(ROOT/v['path'])==v
        op=ROOT/seal['output']['path'];v=grade(tag,op)
        v.update(components={Path(x['path']).stem:grade(tag,ROOT/x['path']) for x in seal['components']},pipeline_seconds=seal['pipeline_seconds'],nominal_worker_seconds=seal['nominal_worker_seconds'],ascent=read(ROOT/seal['receipt']['path']))
        pr=projection(read(paths(tag)[0]),read(op)['key'])
        assert pr['text']==read(op)['plaintext'] and abs(pr['objective']-read(op)['objective'])<1e-7
        rows[arm]=v
    return dict(tag=tag,**rows)
def stage2():
    priority();clock('stage2_before',True);f=assert_freeze();cap=f['additional_worker_seconds_per_arm']
    assert read(R/'STAGE1.json')['status']=='PASS'
    assert not (R/'PILOT_FREEZE.json').exists(),'NO_PILOT_RESTART'
    p=read(G/'inputs/EN_a.json');rng=random.Random(135800901)
    for ct,crib in zip(p['ciphertext'],p['crib']):
        k=next((i for i,x in enumerate(crib) if x is None),len(crib));suffix=ct[k:];rng.shuffle(suffix);ct[k:]=suffix
    write(G/'inputs/null.json',p);native_input(p,G/'inputs/null.in')
    dump('PILOT_FREEZE',dict(frozen_utc=utc(),null=pin(G/'inputs/null.json'),rule=pin(R/'BANK_FREEZE.json'),run=pin(R/'RUN_FREEZE.json'),null_pool_caps=[1200,1200,1200,600,600,600],pilot_arms=['EN_a_one','EN_a_two','null_two'],ceiling_seconds_from_task_start=6000,carried_forward_unused_stages=True))
    specs=[dict(tag='EN_a_'+arm,args=['pipeline','EN_a',arm],cap=cap) for arm in ('one','two')]
    jobs(specs,'pilot_dev',6000)
    # Six genuinely null-derived restarts, rather than a transplanted plant bank.
    specs=[dict(tag=f'null_pool{j}',args=['pool_child',str(j)],cap=c) for j,c in enumerate([1200,1200,1200,600,600,600])]
    jobs(specs,'pilot_null_pool',6000)
    keys=[read(G/f'outputs/null_pool{j}.json')['key'] for j in range(6)]
    (G/'inputs/null.pool').write_text(' '.join(map(str,[6]+[v for k in keys for row in k['T'] for v in row]))+'\n')
    # Frozen input-only bank rule, no answer file for the shuffled control.
    from b2_1358_stages import build_bank
    nullbank=build_bank('null',2,1)
    dump('NULL_BANK_SEAL',dict(null_input=pin(G/'inputs/null.json'),pool=pin(G/'inputs/null.pool'),bank=nullbank,sealed_utc=utc()))
    jobs([dict(tag='null_two',args=['pipeline','null','two'],cap=cap)],'pilot_null_recombine',6000)
    checkpoint('Stage 2 all pilot outputs sealed before grades')
    row=sealed_grade('EN_a');null=readability()
    gain=row['two']['correct']-row['one']['correct']
    go=(row['two']['certified'] or gain>=150) and (not null['certified'] or not null['readable'])
    dump('STAGE2',dict(status='GO' if go else 'STOP',plant=row,null=null,correct_character_advantage=gain,larger_bank_pass_ratio=read(R/'STAGE1.json')['scaling']['two']['seconds']/read(R/'STAGE1.json')['scaling']['one']['seconds'],all_outputs_sealed_before_grade=True))
    clock('stage2_after');checkpoint('Stage 2 pilot '+('GO' if go else 'STOP'))
def stage3():
    priority();clock('stage3_before',True);assert read(R/'STAGE2.json')['status']=='GO';f=assert_freeze();cap=f['additional_worker_seconds_per_arm']
    specs=[dict(tag=tag+'_'+arm,args=['pipeline',tag,arm],cap=cap) for tag in TAGS[1:] for arm in ('one','two')]
    jobs(specs,'main',10800)
    checkpoint('Stage 3 all six main outputs sealed before grades')
    rows=[read(R/'STAGE2.json')['plant']]+[sealed_grade(tag) for tag in TAGS[1:]]
    wins={arm:sum(r[arm]['certified'] for r in rows) for arm in ('one','two')}
    go=wins['two']>=2 and wins['one']<wins['two']
    dump('STAGE3',dict(status='GO' if go else 'STOP',rows=rows,certified=wins,all_outputs_sealed_before_grade=True))
    clock('stage3_after');checkpoint('Stage 3 dev '+('GO' if go else 'STOP'))
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],type=type(e).__name__,message=str(e)));raise
